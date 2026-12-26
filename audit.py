# audit.py: read-only status check. PC par aur Colab par same chalti hai.
import os, sys, csv, json, re, subprocess, datetime, collections
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

DRIVE = "/content/drive/MyDrive/urdu-factuality"
ON_COLAB = os.path.isdir(DRIVE)
ROOT = DRIVE if ON_COLAB else os.getcwd()
SKIP = {".git", "__pycache__", ".venv", "venv", "node_modules", ".ipynb_checkpoints"}
out = []

def say(s=""):
    s = str(s); print(s); out.append(s)

def ts(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M")

def short(x, n=60):
    x = str(x).replace("\n", " ")
    return x if len(x) <= n else x[:n] + "..."

say("=== AUDIT (" + ("COLAB" if ON_COLAB else "PC") + ") ===")
say("folder: " + ROOT)
say("run time: " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))

# 1) sab files, newest pehle
files = []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        p = os.path.join(dp, f)
        files.append((os.path.getmtime(p), p, os.path.getsize(p)))
files.sort(reverse=True)
say("\n--- 40 newest files ---")
for m, p, s in files[:40]:
    say(f"{ts(p)}  {s:>10}  {os.path.relpath(p, ROOT)}")
say(f"total files: {len(files)}")

# 2) git (sirf PC par)
def git(*a):
    try:
        r = subprocess.run(["git", *a], capture_output=True, text=True, cwd=ROOT, timeout=20)
        return (r.stdout + r.stderr).strip()
    except Exception as e:
        return f"(git nahi chala: {e})"
if not ON_COLAB:
    say("\n--- git log (last 15) ---"); say(git("log", "--date=short", "--pretty=%h %ad %s", "-n", "15"))
    say("\n--- git status ---"); say(git("status", "--short"))

# 3) CSV aur JSONL ka summary
LAT = re.compile(r"[A-Za-z]")
ARB = re.compile(r"[\u0600-\u06FF]")

def find_col(cols, pat):
    for c in cols:
        if re.search(pat, c.lower()):
            return c
    return None

def summarize_csv(p):
    try:
        with open(p, encoding="utf-8-sig", errors="replace", newline="") as f:
            text = f.read()
    except Exception as e:
        say(f"  padh nahi saki: {e}"); return
    first = text.split("\n", 1)[0]
    if "|" in first and "," not in first:
        say("  (pipe-separated text, CSV nahi, skip)"); return
    rows = list(csv.DictReader(text.splitlines()))
    cols = list(rows[0].keys()) if rows else []
    say(f"  rows: {len(rows)}   columns: {cols}")
    if not rows:
        return
    for r in rows[:2]:
        say("  sample: " + " | ".join(f"{k}={short(v, 40)}" for k, v in list(r.items())[:8]))
    empt = {c: sum(1 for r in rows if not (r.get(c) or "").strip()) for c in cols}
    say("  empty cells: " + ", ".join(f"{c}:{n}" for c, n in empt.items() if n))
    ur = find_col(cols, r"(^|_)ur(_|$)|nastaliq")
    ru = find_col(cols, r"(^|_)ru(_|$)")
    rm = find_col(cols, r"rmix")
    lab = find_col(cols, r"label")
    rev = find_col(cols, r"review")
    dt = find_col(cols, r"date")
    if ur and ru and rm:
        say(f"  pair columns: UR={ur} RU={ru} RMIX={rm}")
        say(f"  RU == RMIX rows: {sum(1 for r in rows if (r[ru] or '').strip() and r[ru].strip() == (r[rm] or '').strip())}")
        say(f"  UR mein Latin letters: {sum(1 for r in rows if LAT.search(r[ur] or ''))}")
        say(f"  RU/RMIX mein Urdu script: {sum(1 for r in rows if ARB.search((r[ru] or '') + (r[rm] or '')))}")
    if lab:
        say("  labels: " + str(dict(collections.Counter(r[lab] for r in rows))))
    if rev:
        say(f"  reviewer filled: {sum(1 for r in rows if (r[rev] or '').strip())}/{len(rows)}")
    if dt:
        say(f"  date filled: {sum(1 for r in rows if (r[dt] or '').strip())}/{len(rows)}")

def summarize_jsonl(p):
    n = bad = 0
    first = None
    cnt = collections.defaultdict(collections.Counter)
    with open(p, encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                d = json.loads(line)
            except Exception:
                bad += 1; continue
            n += 1
            first = first or d
            for k in ("model", "cell", "variant", "form", "template", "mapping"):
                if k in d:
                    cnt[k][str(d[k])] += 1
    say(f"  lines ok: {n}   broken lines: {bad}   (broken line = run beech mein ruka)")
    if first:
        say("  keys: " + str(list(first.keys())))
    for k, c in cnt.items():
        say(f"  {k}: {dict(c)}")

say("\n--- data / results files ---")
for m, p, s in files:
    low = p.lower()
    rel = os.path.relpath(p, ROOT)
    if low.endswith((".csv", ".csv.txt")):
        say(f"\n{rel}  [{ts(p)}]"); summarize_csv(p)
    elif low.endswith(".jsonl"):
        say(f"\n{rel}  [{ts(p)}]"); summarize_jsonl(p)

# 4) notes ke aakhri lines
for m, p, s in files:
    if os.path.basename(p).lower() in ("decision_log.md", "status.md"):
        say(f"\n--- {os.path.relpath(p, ROOT)} [{ts(p)}] last lines ---")
        with open(p, encoding="utf-8", errors="replace") as f:
            for l in f.read().splitlines()[-15:]:
                say("  " + short(l, 120))

# 5) PC: Downloads mein pilot files / Colab: GPU aur /content
if not ON_COLAB:
    dl = os.path.join(os.path.expanduser("~"), "Downloads")
    say("\n--- Downloads mein pilot/dev/pairs files ---")
    if os.path.isdir(dl):
        for f in sorted(os.listdir(dl)):
            if re.search(r"pilot|dev_|pairs|urdu", f.lower()):
                say(f"{ts(os.path.join(dl, f))}  {f}")
else:
    say("\n--- /content (restart par mit jata hai) ---")
    for f in sorted(os.listdir("/content")):
        say(f)
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.used,memory.total", "--format=csv,noheader"],
                           capture_output=True, text=True)
        say("GPU: " + r.stdout.strip())
    except Exception as e:
        say("GPU: " + str(e))

name = "AUDIT_COLAB.txt" if ON_COLAB else "AUDIT_LOCAL.txt"
with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
    f.write("\n".join(out))
say("\nSaved: " + name)