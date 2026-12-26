#!/usr/bin/env python3
"""Rewrite STATUS.md from the actual files, so you never have to remember where you stopped.
    python tools/status.py
"""
import csv, json, re, subprocess, time
from collections import Counter
from pathlib import Path


def git(*a):
    try:
        r = subprocess.run(["git", *a], capture_output=True, text=True, timeout=20)
        return (r.stdout + r.stderr).strip()
    except Exception as e:
        return f"(git error: {e})"


def table(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


L = [f"# STATUS (auto-generated {time.strftime('%Y-%m-%d %H:%M')})", ""]
L += ["## Git", f"- branch: {git('rev-parse', '--abbrev-ref', 'HEAD')}",
      f"- last commit: {git('log', '-1', '--date=short', '--pretty=%h %ad %s')}",
      f"- tags: {git('tag') or 'NONE (no pre-registration tag yet)'}",
      f"- uncommitted files: {len([l for l in git('status', '--short').splitlines() if l.strip()])}", ""]

L.append("## Items")
for p in sorted(Path("data").rglob("*pairs*.csv")):
    try:
        R = table(p)
        cols = list(R[0].keys()) if R else []
        st = dict(Counter(r.get("status", "?") for r in R))
        rev = [c for c in cols if re.search(r"review|rater|natural|audit|minutes", c.lower())]
        L.append(f"- {p}: {len(R)} rows; status {st}; human-review columns: {rev or 'NONE'}")
    except Exception as e:
        L.append(f"- {p}: unreadable ({e})")
tl = Path("logs/time_log.csv")
n_tl = max(0, len(table(tl))) if tl.exists() else 0
L += [f"- authoring time log rows: {n_tl}", ""]

L.append("## Runs")
runs = list(Path("results").rglob("run_meta_*.json"))
if not runs:
    L.append("- no runs yet")
for m in sorted(runs):
    meta = json.loads(m.read_text(encoding="utf-8"))
    tag = m.stem.replace("run_meta_", "")
    rows = m.parent / f"rows_{tag}.jsonl"
    n = 0
    if rows.exists():
        n = sum(1 for l in open(rows, "rb") if l.strip())
    tot = meta.get("total_rows", 0)
    L.append(f"- {m.parent}/{tag}: {n}/{tot} rows ({100 * n / max(tot, 1):.1f}%) forms={meta['config']['forms']}")
L.append("")

L.append("## Gates (auto-checked)")
gates = [
    ("pre-registration tag in git", "prereg" in git("tag").lower() or "registered" in git("tag").lower()),
    ("supervisor named (file docs/supervisor.md)", Path("docs/supervisor.md").exists()),
    ("native raters confirmed (data/validation/raters.csv)", Path("data/validation/raters.csv").exists()),
    ("label audit file (data/validation/label_audit.csv)", Path("data/validation/label_audit.csv").exists()),
    ("authoring time log has rows", n_tl > 0),
    ("English screen survivors (data/screen/survivors.txt)", Path("data/screen/survivors.txt").exists()),
]
for name, ok in gates:
    L.append(f"- [{'x' if ok else ' '}] {name}")
Path("STATUS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
