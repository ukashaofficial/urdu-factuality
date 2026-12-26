#!/usr/bin/env python3
"""Resumable A/B-logit scoring runner.

One output row per (model, pair, twin, form, template, order), appended to a JSONL file.
Run the SAME command again after a crash, sleep or Colab reset: finished rows are skipped.

Safety rules built in
  * append-only + flush/fsync, a half-written last line is repaired on restart
  * config hash: refuses to resume if items/templates/model/forms changed (protects the registered protocol)
  * no generation, only next-token logits of the two answer letters
  * thinking_open rows abort the run (as in protocol v13)
"""
import argparse, csv, hashlib, importlib.util, json, os, platform, signal, sys, time
from pathlib import Path

FORMCOL = {"EN": "en", "UR": "ur", "RU": "ru", "RMIX": "rmix"}
ORDERS = {"TF": ("True", "False"), "FT": ("False", "True")}   # (option A, option B)
STOP = False


def _stop(*_):
    global STOP
    STOP = True
    print("\n[stop requested] finishing the current row, then exiting. Re-run the same command to resume.")


def keep_awake():
    """Windows: ask the OS not to sleep while this process runs (lid-close still needs the power plan, see RUNBOOK)."""
    if platform.system() == "Windows":
        try:
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
        except Exception:
            pass


def sha1(b):
    return hashlib.sha1(b).hexdigest()


def file_sha1(path):
    """Hash that is identical on Windows (CRLF) and Colab (LF)."""
    return sha1(Path(path).read_bytes().replace(b"\r\n", b"\n"))


def load_pairs(path, forms, only_pairs):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if only_pairs:
        keep = {x.strip() for x in Path(only_pairs).read_text(encoding="utf-8").split() if x.strip()}
        missing = sorted(keep - {r["pair_id"] for r in rows})
        if not keep or missing:
            raise SystemExit(f"--only-pairs is empty or has IDs not in {path}: {missing[:5]}. "
                             "Screen and run must use the SAME items file.")
        rows = [r for r in rows if r["pair_id"] in keep]
    if not rows:
        raise SystemExit(f"no pairs to run in {path}")
    out = []
    for r in rows:
        for twin in ("true", "false"):
            for form in forms:
                col = f"{FORMCOL[form]}_{twin}"
                text = (r.get(col) or "").strip()
                if not text:
                    raise SystemExit(f"empty cell {col} in {r['pair_id']}")
                out.append(dict(pair_id=r["pair_id"], twin=twin, form=form, text=text))
    return out


def make_plan(items, templates, orders):
    plan = []
    for it in sorted(items, key=lambda x: x["pair_id"]):          # pair-major: partial results stay balanced
        for t in templates:
            for o in orders:
                plan.append(dict(it, template=t["id"], order=o))
    plan.sort(key=lambda p: (p["pair_id"], p["template"], p["order"], p["form"], p["twin"]))
    return plan


def row_key(model_tag, p):
    return f'{model_tag}|{p["pair_id"]}|{p["twin"]}|{p["form"]}|{p["template"]}|{p["order"]}'


def read_done(path):
    """Return set of finished keys; repair a truncated last line."""
    done = set()
    if not path.exists():
        return done
    raw = path.read_bytes()
    if raw and not raw.endswith(b"\n"):
        with open(path, "ab") as f:
            f.write(b"\n")
    for line in raw.decode("utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            done.add(json.loads(line)["key"])
        except Exception:
            pass          # broken line: that row is simply recomputed
    return done


def load_scorer(spec, model_id, mock_delay):
    if spec == "mock":
        here = Path(__file__).parent
        sp = importlib.util.spec_from_file_location("mock_scorer", here / "mock_scorer.py")
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        return m.MockScorer(mock_delay)
    if spec == "hf":
        here = Path(__file__).parent
        sp = importlib.util.spec_from_file_location("hf_scorer", here / "hf_scorer.py")
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        return m.HFScorer(model_id)
    # custom: path/to/file.py  -> must define class Scorer(model_id) with .score(prompt, meta) and .close()
    sp = importlib.util.spec_from_file_location("custom_scorer", spec)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m.Scorer(model_id)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True, help="CSV with pair_id + {en,ur,ru,rmix}_{true,false} columns")
    ap.add_argument("--templates", required=True, help="JSON list of {id, user} with {claim},{A},{B}")
    ap.add_argument("--model-id", required=True)
    ap.add_argument("--tag", required=True, help="short model tag used in file names")
    ap.add_argument("--out", required=True, help="output folder, e.g. results/pilot_v1")
    ap.add_argument("--forms", nargs="+", default=["EN", "UR", "RU", "RMIX"], choices=list(FORMCOL))
    ap.add_argument("--orders", nargs="+", default=["TF", "FT"], choices=list(ORDERS))
    ap.add_argument("--only-pairs", default=None, help="text file with pair_ids to keep (e.g. English-screen survivors)")
    ap.add_argument("--scorer", default="hf", help="hf | mock | path/to/custom_scorer.py")
    ap.add_argument("--mock-delay", type=float, default=0.0)
    ap.add_argument("--max-rows", type=int, default=0, help="stop after N new rows (testing)")
    ap.add_argument("--force", action="store_true", help="ignore a config-hash mismatch (breaks registration, avoid)")
    a = ap.parse_args()

    signal.signal(signal.SIGINT, _stop)
    try:
        signal.signal(signal.SIGTERM, _stop)
    except Exception:
        pass
    keep_awake()

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    templates = json.loads(Path(a.templates).read_text(encoding="utf-8"))
    items = load_pairs(a.items, a.forms, a.only_pairs)
    plan = make_plan(items, templates, a.orders)

    cfg = dict(items_sha1=file_sha1(a.items), templates_sha1=file_sha1(a.templates),
               model_id=a.model_id, forms=a.forms, orders=a.orders,
               only_pairs=sorted(set(i["pair_id"] for i in items)))
    cfg_hash = sha1(json.dumps(cfg, sort_keys=True).encode())
    meta_path = out / f"run_meta_{a.tag}.json"
    scorer_id = a.scorer if a.scorer in ("hf", "mock") else "custom:" + Path(a.scorer).name
    if (out / f"rows_{a.tag}.jsonl").exists() and not meta_path.exists():
        raise SystemExit("rows file exists without run_meta: origin unknown. Use a new --out folder.")
    if meta_path.exists():
        old = json.loads(meta_path.read_text(encoding="utf-8"))
        if old.get("scorer") != scorer_id:          # never overridable
            raise SystemExit(f"this folder was run with scorer={old.get('scorer')}, not {scorer_id}. Use a new --out folder.")
        if old.get("config_hash") != cfg_hash and not a.force:
            raise SystemExit("CONFIG CHANGED since the first run of this folder. Use a new --out folder "
                             "(or --force if you really mean it). Protecting your registered protocol.")
    else:
        meta_path.write_text(json.dumps(dict(config_hash=cfg_hash, scorer=scorer_id, config=cfg, total_rows=len(plan),
                                             created=time.strftime("%Y-%m-%d %H:%M:%S")), indent=1), encoding="utf-8")

    rows_path = out / f"rows_{a.tag}.jsonl"
    done = read_done(rows_path)
    todo = [p for p in plan if row_key(a.tag, p) not in done]
    print(f"[{a.tag}] total {len(plan)}  done {len(done)}  to do {len(todo)}")
    if not todo:
        print("nothing to do, run is complete."); return

    scorer = load_scorer(a.scorer, a.model_id, a.mock_delay)
    tmpl = {t["id"]: t["user"] for t in templates}
    labels = {t["id"]: t.get("labels", {}) for t in templates}   # displayed option text
    t0 = time.time(); n_new = 0
    f = open(rows_path, "a", encoding="utf-8")
    try:
        for p in todo:
            if STOP or (a.max_rows and n_new >= a.max_rows):
                break
            A, B = ORDERS[p["order"]]
            lab = labels[p["template"]]
            prompt = tmpl[p["template"]].format(claim=p["text"], A=lab.get(A, A), B=lab.get(B, B))
            gold_label = "True" if p["twin"] == "true" else "False"
            gold_letter = "A" if gold_label == A else "B"
            s = scorer.score(prompt, dict(key=row_key(a.tag, p), form=p["form"], twin=p["twin"], gold_letter=gold_letter))
            if s.get("thinking_open"):
                raise SystemExit(f"thinking_open=True at {p['pair_id']}: fix the chat template, run aborted (rows so far are saved).")
            la, lb = float(s["logit_A"]), float(s["logit_B"])
            gold_l, other_l = (la, lb) if gold_letter == "A" else (lb, la)
            margin = max(-10.0, min(10.0, gold_l - other_l))
            pred_letter = "A" if la > lb else "B"
            row = dict(key=row_key(a.tag, p), scorer=scorer_id, model=a.tag, pair_id=p["pair_id"], twin=p["twin"], form=p["form"],
                       template=p["template"], order=p["order"], gold_letter=gold_letter,
                       logit_A=la, logit_B=lb, margin=margin, pred_letter=pred_letter,
                       pred_label=A if pred_letter == "A" else B, correct=int(pred_letter == gold_letter),
                       p_letters=s.get("p_letters"), thinking_open=bool(s.get("thinking_open")),
                       chat_template_sha1=s.get("chat_template_sha1"), ts=time.strftime("%Y-%m-%dT%H:%M:%S"))
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            n_new += 1
            f.flush(); os.fsync(f.fileno())
            if n_new % 50 == 0:
                el = time.time() - t0; rate = n_new / max(el, 1e-9)
                left = len(todo) - n_new
                print(f"[{a.tag}] {len(done) + n_new}/{len(plan)}  {rate:.2f} rows/s  ETA {left / max(rate, 1e-9) / 60:.1f} min", flush=True)
    finally:
        f.flush(); os.fsync(f.fileno()); f.close()
        try:
            scorer.close()
        except Exception:
            pass
    print(f"[{a.tag}] session finished: {n_new} new rows, total {len(done) + n_new}/{len(plan)}")


if __name__ == "__main__":
    main()
