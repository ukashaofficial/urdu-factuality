#!/usr/bin/env python3
"""Safety self-test with the mock scorer (no GPU, temp folder only).  python tools/selftest.py"""
import csv, subprocess, sys, tempfile
from pathlib import Path

K = Path(__file__).resolve().parent.parent
T = Path(tempfile.mkdtemp())
COLS = ["pair_id"] + [f"{f}_{t}" for f in ("en", "ur", "ru", "rmix") for t in ("true", "false")]
with open(T / "items.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(COLS)
    for i in range(10):
        w.writerow([f"p{i}"] + ["x"] * 8)
(T / "crlf.csv").write_bytes((T / "items.csv").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
(T / "lf.csv").write_bytes((T / "items.csv").read_bytes().replace(b"\r\n", b"\n"))
(T / "bad.txt").write_text("cand_1\n")


def py(script, *args):
    return subprocess.run([sys.executable, "-B", str(K / script), *args], cwd=T, capture_output=True, text=True).returncode


def run(tag, out, items="lf.csv", scorer="mock", *extra):
    return py("tools/resume_runner.py", "--items", items, "--templates", str(K / "config/templates.example.json"),
              "--model-id", tag, "--tag", tag, "--out", out, "--scorer", scorer, *extra)


def screen(*extra):
    return py("analysis/english_screen.py", "--rows", "o", "--out", "s", "--models", "m1", "m2", *extra)


checks = [
    ("mock run works", run("m1", "o") == 0),
    ("screen refuses with one model", screen("--allow-mock") != 0),
    ("second model runs", run("m2", "o") == 0),
    ("screen refuses mock rows", screen() != 0),
    ("screen works when both complete", screen("--allow-mock") == 0),
    ("real scorer refuses mock folder", run("m1", "o", "lf.csv", "hf") != 0),
    ("--force cannot override scorer", run("m1", "o", "lf.csv", "hf", "--force") != 0),
    ("unknown survivor IDs rejected", run("m1", "o2", "lf.csv", "mock", "--only-pairs", "bad.txt") != 0),
    ("CRLF and LF resume the same run", run("m1", "o", "crlf.csv") == 0),
    ("tables refuse mock rows", py("analysis/make_tables.py", "--rows", "o", "--out", "t") != 0),
]
for name, ok in checks:
    print("PASS" if ok else "FAIL", name)
sys.exit(0 if all(ok for _, ok in checks) else 1)
