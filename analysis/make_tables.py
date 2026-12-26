#!/usr/bin/env python3
"""Turn rows_*.jsonl into the tables of the paper. Works on partial data too (uses complete pairs only).

  python analysis/make_tables.py --rows results/main_v1 --out results/main_v1/tables
  python analysis/make_tables.py --rows results/pilot_v1 --out results/pilot_v1/tables --power

Definitions (edit ONLY if your registered protocol says otherwise)
  pair score (model, pair, form) = mean over (template, order) cells of [true twin correct AND false twin correct]
  contrast D_p = pair score(form1) - pair score(form2); effect = mean_p D_p
  CI  = cluster bootstrap over pairs;  p = sign-flip permutation test over pairs (exact if <= 20 non-zero pairs)
  Holm correction over the primary family: (model) x (M = RMIX-RU, S = RU-UR)
"""
import argparse, json, csv
from collections import defaultdict
from pathlib import Path
import numpy as np

CONTRASTS = {"M (RMIX-RU)": ("RMIX", "RU"), "S (RU-UR)": ("RU", "UR")}
SECONDARY = {"UR-EN": ("UR", "EN"), "RU-EN": ("RU", "EN"), "RMIX-EN": ("RMIX", "EN")}
RNG = np.random.default_rng(12345)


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


def pair_scores(rows):
    """-> {model: {form: {pair: score}}}, plus margin version and prediction stats"""
    cells = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        cells[(r["model"], r["form"], r["pair_id"])].setdefault((r["template"], r["order"]), {})[r["twin"]] = r
    S, MG = defaultdict(lambda: defaultdict(dict)), defaultdict(lambda: defaultdict(dict))
    for (m, f, p), cs in cells.items():
        ok = [c for c in cs.values() if len(c) == 2]
        if not ok:
            continue
        S[m][f][p] = float(np.mean([c["true"]["correct"] and c["false"]["correct"] for c in ok]))
        MG[m][f][p] = float(np.mean([(c["true"]["margin"] + c["false"]["margin"]) / 2 for c in ok]))
    return S, MG


def boot_ci(d, B=10000):
    n = len(d)
    idx = RNG.integers(0, n, size=(B, n))
    m = d[idx].mean(axis=1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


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


def holm(ps):
    order = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * ps[i]); adj[i] = min(1.0, run)
    return adj


def contrast(S, m, f1, f2):
    common = sorted(set(S[m].get(f1, {})) & set(S[m].get(f2, {})))
    if len(common) < 5:
        return None
    d = np.array([S[m][f1][p] - S[m][f2][p] for p in common])
    lo, hi = boot_ci(d)
    return dict(n_pairs=len(common), effect=float(d.mean()), ci_lo=lo, ci_hi=hi, p=signflip_p(d), sd=float(d.std(ddof=1)), d=d)


def power_sim(d, deltas=(0.03, 0.05, 0.08, 0.10), sims=200, perms=1000):
    """Design-time power from the observed spread of pair differences (centre them, add a true effect)."""
    d0 = d - d.mean(); n = len(d0); out = {}
    for dl in deltas:
        hit = 0
        for _ in range(sims):
            x = RNG.choice(d0, size=n, replace=True) + dl
            s = RNG.choice([-1, 1], size=(perms, n))
            p = (np.sum(np.abs(s @ x) >= abs(x.sum())) + 1) / (perms + 1)
            hit += p < 0.05
        out[dl] = hit / sims
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--power", action="store_true", help="design-time power from observed spread (use on the pilot)")
    ap.add_argument("--allow-mock", action="store_true", help="testing only")
    a = ap.parse_args()
    rows = load(a.rows)
    if not rows:
        raise SystemExit("no rows found")
    if not a.allow_mock and any(r.get("scorer") in (None, "mock") for r in rows):
        raise SystemExit("MOCK or unlabelled rows found: not real results. Refusing to make tables.")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    S, MG = pair_scores(rows)
    models = sorted(S); forms = [f for f in ("EN", "UR", "RU", "RMIX") if any(f in S[m] for m in models)]

    # 1) descriptive pair accuracy
    with open(out / "pair_accuracy.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["model", "form", "n_pairs", "pair_accuracy", "ci_lo", "ci_hi", "mean_margin"])
        for m in models:
            for f in forms:
                v = np.array(list(S[m].get(f, {}).values()))
                if len(v) < 2:
                    continue
                lo, hi = boot_ci(v, 5000)
                w.writerow([m, f, len(v), f"{v.mean():.3f}", f"{lo:.3f}", f"{hi:.3f}", f"{np.mean(list(MG[m][f].values())):.2f}"])

    # 2) validity checks: constant answers and letter mass
    chk = defaultdict(lambda: [0, 0, 0.0, 0])
    for r in rows:
        k = (r["model"], r["form"]); chk[k][0] += r["pred_label"] == "True"; chk[k][1] += 1
        if r.get("p_letters") is not None:
            chk[k][2] += r["p_letters"]; chk[k][3] += 1
    with open(out / "validity_checks.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["model", "form", "rows", "share_pred_True", "mean_p_letters", "FLAG"])
        for (m, f), (t, n, pl, npl) in sorted(chk.items()):
            sh = t / n; mp = pl / npl if npl else float("nan")
            flag = "CONSTANT-ANSWER" if (sh > 0.9 or sh < 0.1) else ("LOW-LETTER-MASS" if mp < 0.5 else "")
            w.writerow([m, f, n, f"{sh:.2f}", f"{mp:.2f}", flag])

    # 3) contrasts
    res = []
    for fam, cons in (("primary", CONTRASTS), ("secondary", SECONDARY)):
        for m in models:
            for name, (f1, f2) in cons.items():
                c = contrast(S, m, f1, f2)
                if c:
                    res.append(dict(family=fam, model=m, contrast=name, **{k: v for k, v in c.items() if k != "d"}, _d=c["d"]))
    prim = [r for r in res if r["family"] == "primary"]
    if prim:
        adj = holm(np.array([r["p"] for r in prim]))
        for r, ap_ in zip(prim, adj):
            r["p_holm"] = float(ap_)
    with open(out / "contrasts.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["family", "model", "contrast", "n_pairs", "effect_pp", "ci_lo_pp", "ci_hi_pp", "p", "p_holm", "sd_pairdiff"])
        for r in res:
            w.writerow([r["family"], r["model"], r["contrast"], r["n_pairs"], f"{100 * r['effect']:.1f}", f"{100 * r['ci_lo']:.1f}",
                        f"{100 * r['ci_hi']:.1f}", f"{r['p']:.4f}", f"{r.get('p_holm', float('nan')):.4f}", f"{r['sd']:.3f}"])

    # 4) LaTeX table of the primary family
    tex = ["\\begin{tabular}{llrrrr}", "\\toprule", "Model & Contrast & $n$ pairs & Effect (pp) & 95\\% CI & $p_{\\mathrm{Holm}}$ \\\\", "\\midrule"]
    for r in prim:
        tex.append(f"{r['model']} & {r['contrast']} & {r['n_pairs']} & {100 * r['effect']:.1f} & [{100 * r['ci_lo']:.1f}, {100 * r['ci_hi']:.1f}] & {r['p_holm']:.3f} \\\\")
    tex += ["\\bottomrule", "\\end{tabular}"]
    (out / "table_primary.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")

    # 5) optional power from observed spread
    if a.power and prim:
        with open(out / "power.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh); w.writerow(["model", "contrast", "n_pairs", "true_effect_pp", "power"])
            for r in prim:
                for dl, pw in power_sim(r["_d"]).items():
                    w.writerow([r["model"], r["contrast"], r["n_pairs"], int(100 * dl), f"{pw:.2f}"])

    print("tables written to", out)
    print(open(out / "contrasts.csv", encoding="utf-8").read())
    print(open(out / "validity_checks.csv", encoding="utf-8").read())


if __name__ == "__main__":
    main()
