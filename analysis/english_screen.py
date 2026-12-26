#!/usr/bin/env python3
"""English-only screen. A pair survives if BOTH models get BOTH twins right in >= MIN_CELLS of the
template x order cells (default 5 of 6). Run only on EN rows. Register the rule BEFORE running it.

  python analysis/english_screen.py --rows results/english_screen --out data/screen --min-cells 5
"""
import argparse, json
from collections import defaultdict
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--rows", required=True, help="folder with rows_<model>.jsonl files (EN rows)")
ap.add_argument("--out", required=True)
ap.add_argument("--min-cells", type=int, default=5)
ap.add_argument("--models", nargs=2, required=True, help="the two model tags; both must be complete")
ap.add_argument("--n-cells", type=int, default=6, help="templates x orders")
ap.add_argument("--allow-mock", action="store_true", help="testing only")
a = ap.parse_args()

for m in a.models:
    mp = Path(a.rows) / f"run_meta_{m}.json"; rp = Path(a.rows) / f"rows_{m}.jsonl"
    if not (mp.exists() and rp.exists()):
        raise SystemExit(f"model {m} has not been run in {a.rows}")
    meta = json.loads(mp.read_text(encoding="utf-8"))
    if meta.get("scorer") == "mock" and not a.allow_mock:
        raise SystemExit(f"{m}: MOCK rows, not real results. Refusing.")
    keys = set()
    for line in open(rp, encoding="utf-8"):
        try:
            keys.add(json.loads(line)["key"])
        except Exception:
            pass
    if len(keys) != meta["total_rows"]:
        raise SystemExit(f"{m}: incomplete run {len(keys)}/{meta['total_rows']}. Re-run the runner first.")

cells = defaultdict(lambda: defaultdict(dict))        # model -> pair -> (tmpl,order) -> {twin: correct}
models = set()
for p in [Path(a.rows) / f"rows_{m}.jsonl" for m in a.models]:
    for line in open(p, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r["form"] != "EN":
            continue
        models.add(r["model"])
        cells[r["model"]][r["pair_id"]].setdefault((r["template"], r["order"]), {})[r["twin"]] = r["correct"]

pairs = sorted(set().union(*[set(cells[m]) for m in models])) if models else []
surv, detail = [], []
for pid in pairs:
    ok_all = True; row = [pid]
    for m in sorted(models):
        cs = cells[m].get(pid, {})
        both = [1 if (v.get("true") == 1 and v.get("false") == 1) else 0 for v in cs.values() if len(v) == 2]
        n_ok, n = sum(both), len(both)
        row += [n_ok, n]
        if n != a.n_cells:
            raise SystemExit(f"{m}/{pid}: {n} complete cells, expected {a.n_cells}")
        if n_ok < a.min_cells:
            ok_all = False
    detail.append(row)
    if ok_all:
        surv.append(pid)

out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
(out / "survivors.txt").write_text("\n".join(surv) + "\n", encoding="utf-8")
hdr = ["pair_id"] + [f"{m}_{x}" for m in sorted(models) for x in ("cells_ok", "cells_total")]
(out / "screen_detail.csv").write_text(",".join(hdr) + "\n" + "\n".join(",".join(map(str, r)) for r in detail) + "\n", encoding="utf-8")
print(f"models: {sorted(models)}")
print(f"candidates: {len(pairs)}  survivors: {len(surv)}  yield: {100 * len(surv) / max(len(pairs), 1):.1f}%  (rule: >= {a.min_cells} cells, both models)")
print(f"written: {out/'survivors.txt'}")
