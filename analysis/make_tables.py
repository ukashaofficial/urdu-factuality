#!/usr/bin/env python3
"""Analysis for protocol sections v2 (6.5, 6.6, 6.8).

  python analysis/make_tables.py --rows results/pilot --out results/pilot/tables --pilot   # SDs and gates ONLY, no effects
  python analysis/make_tables.py --rows results/main  --out results/main/tables

Primary: accuracy per pair and cell = share of correct verdicts over both claims x 6 runs (tie = 0.5).
M = RMIX-RU (confirmatory: both models p<.05, same sign). S = RU-UR (secondary, TOST 8 pp if reachable).
"""
import argparse, csv, json
from collections import defaultdict
from pathlib import Path
import numpy as np

CON = {"M": ("RMIX", "RU"), "S": ("RU", "UR")}
RNG = np.random.default_rng(12345)
MS, MIN_PAIRS = 0.08, 215


def load(folder):
    rows = []
    for p in sorted(Path(folder).glob("rows_*.jsonl")):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except Exception:
                    pass
    return rows


def signflip_p(d, nmc=200000):
    d = d[d != 0]
    n = len(d)
    if n == 0:
        return 1.0
    obs = abs(d.sum())
    if n <= 20:
        signs = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1) * 2 - 1
        return float(np.mean(np.abs(signs @ d) >= obs - 1e-12))
    s = RNG.choice([-1, 1], size=(nmc, n))
    return float((np.sum(np.abs(s @ d) >= obs - 1e-12) + 1) / (nmc + 1))


def diff(r):
    g, x = (r["logit_A"], r["logit_B"]) if r["gold_letter"] == "A" else (r["logit_B"], r["logit_A"])
    return g - x


def acc(x):
    return 1.0 if x > 0 else 0.0 if x < 0 else 0.5


def pair_table(rows):
    """{(model, form, pair): dict(accuracy, discrimination, both, margin)}; complete pairs only."""
    cells = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        cells[(r["model"], r["form"], r["pair_id"])][(r["template"], r["order"])][r["twin"]] = r
    out = {}
    for k, cs in cells.items():
        runs = [c for c in cs.values() if len(c) == 2]
        if len(runs) != 6:
            continue
        t = [diff(c["true"]) for c in runs]; f = [diff(c["false"]) for c in runs]
        out[k] = dict(accuracy=np.mean([(acc(a) + acc(b)) / 2 for a, b in zip(t, f)]),
                      discrimination=np.mean([acc(a + b) for a, b in zip(t, f)]),
                      both=np.mean([acc(a) == 1 and acc(b) == 1 for a, b in zip(t, f)]),
                      margin=np.mean([(np.clip(a, -10, 10) + np.clip(b, -10, 10)) / 2 for a, b in zip(t, f)]))
    return out


def ci(d, level=95, B=10000):
    m = d[RNG.integers(0, len(d), size=(B, len(d)))].mean(axis=1)
    return [float(x) for x in np.percentile(m, [(100 - level) / 2, 100 - (100 - level) / 2])]


def write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(header); w.writerows(rows)
    print("\n== " + path.name); print(path.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--pilot", action="store_true", help="report only SD and gates, never the effect")
    ap.add_argument("--allow-mock", action="store_true", help="testing only")
    a = ap.parse_args()
    rows = load(a.rows)
    if not rows:
        raise SystemExit("no rows found")
    if not a.allow_mock and any(r.get("scorer") in (None, "mock") for r in rows):
        raise SystemExit("MOCK or unlabelled rows found: not real results. Refusing to make tables.")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    P = pair_table(rows)
    models = sorted({k[0] for k in P}); forms = [f for f in ("EN", "UR", "RU", "RMIX") if any(k[1] == f for k in P)]
    cell = {(m, f): {k[2]: v for k, v in P.items() if k[:2] == (m, f)} for m in models for f in forms}

    chk = defaultdict(list)
    for r in rows:
        chk[(r["model"], r["form"])].append(r)
    write(out / "validity_checks.csv", ["model", "form", "rows", "share_pred_True", "mean_p_letters", "flag"],
          [[m, f, len(v), f"{np.mean([x['pred_label'] == 'True' for x in v]):.2f}",
            f"{np.mean([x['p_letters'] or 0 for x in v]):.2f}",
            "CONSTANT-ANSWER" if not .1 <= np.mean([x["pred_label"] == "True" for x in v]) <= .9 else ""]
           for (m, f), v in sorted(chk.items())])

    gates, floor = [], {}
    for (m, f), d in cell.items():
        if not d:
            continue
        v = np.array([x["accuracy"] for x in d.values()]); lo, hi = ci(v)
        if f == "EN":
            flag = "PASS english gate" if v.mean() >= .65 else "FAIL english gate"
        else:
            floor[(m, f)] = v.mean() <= .60 or lo <= .50
            flag = "FLOOR-LIMITED" if floor[(m, f)] else ""
        gates.append([m, f, len(v), flag] + ([] if a.pilot else [f"{v.mean():.3f}", f"{lo:.3f}", f"{hi:.3f}"]))
    write(out / "cells.csv", ["model", "form", "n_pairs", "gate"] + ([] if a.pilot else ["accuracy", "ci_lo", "ci_hi"]), gates)

    res, sds = {}, []
    for m in models:
        for name, (f1, f2) in CON.items():
            common = sorted(set(cell.get((m, f1), {})) & set(cell.get((m, f2), {})))
            if len(common) < 5:
                continue
            d = np.array([cell[(m, f1)][p]["accuracy"] - cell[(m, f2)][p]["accuracy"] for p in common])
            sd, n = float(d.std(ddof=1)), len(d)
            sds.append([m, name, n, f"{sd:.3f}", f"{280.16 * sd / n ** .5:.1f}", f"{328.98 * sd / n ** .5:.1f}"])
            res[(m, name)] = (d, sd, n)
    write(out / "planning.csv", ["model", "contrast", "n_pairs", "sd_pairdiff", "mde80_pp", "tost90_margin_pp"], sds)
    if a.pilot:
        print("PILOT MODE: effects deliberately not computed (protocol 6.2)."); return

    table, verdict = [], {}
    for (m, name), (d, sd, n) in res.items():
        lo, hi = ci(d); p = signflip_p(d); note = ""
        if name == "M":
            verdict[m] = (p < .05, float(np.sign(d.mean())), n)
        else:
            if n >= MIN_PAIRS and 3.2898 * sd / n ** .5 <= MS:
                l90, h90 = ci(d, 90)
                note = "equivalent within 8 pp" if -MS < l90 and h90 < MS else "equivalence not shown"
            else:
                note = "TOST not run (sample cannot support 8 pp)"
        table.append([m, name, n, f"{100 * d.mean():.1f}", f"{100 * lo:.1f}", f"{100 * hi:.1f}", f"{p:.4f}", note])
    write(out / "contrasts.csv", ["model", "contrast", "n_pairs", "effect_pp", "ci_lo_pp", "ci_hi_pp", "p", "note"], table)

    problems = []
    if len(verdict) != 2:
        problems.append("two models required")
    if any(v[2] < MIN_PAIRS for v in verdict.values()):
        problems.append(f"fewer than {MIN_PAIRS} pairs: exploratory only")
    if any(floor.get((m, f)) for m in verdict for f in CON["M"]):
        problems.append("floor-limited cell")
    en = {m: cell.get((m, "EN"), {}) for m in verdict}
    if any(not v or np.mean([x["accuracy"] for x in v.values()]) < .65 for v in en.values()):
        problems.append("English gate missing or failed")
    if problems:
        text = "NOT CONFIRMATORY: " + "; ".join(problems)
    else:
        v = list(verdict.values())
        text = ("CONFIRMED: both models show a mixing effect in the same direction" if v[0][0] and v[1][0] and v[0][1] == v[1][1]
                else "NOT CONFIRMED: conjunction not met (this is not evidence of no effect)")
    (out / "decision.txt").write_text(text + "\n", encoding="utf-8"); print(text)
    write(out / "secondary.csv", ["model", "form", "pair_discrimination", "both_twins", "signed_margin_logodds"],
          [[m, f] + [f"{np.mean([x[k] for x in d.values()]):.3f}" for k in ("discrimination", "both", "margin")]
           for (m, f), d in cell.items() if d])


if __name__ == "__main__":
    main()
