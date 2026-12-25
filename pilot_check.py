# pilot_check.py - run in VS Code project folder: python pilot_check.py
# Checks data/pilot/pilot_pairs.csv (scripts, numbers, twins differ in one element)
# and prints a rough mixing index for every RMIX line:
#   English content words = tokens in RMIX that are not in the RU version (lowercase, punctuation stripped).
import csv, re, sys, pathlib

p = pathlib.Path("data/pilot/pilot_pairs.csv")
if not p.exists():
    sys.exit("not found: " + str(p))
rows = list(csv.DictReader(p.open(encoding="utf-8-sig")))
AR = re.compile(r"[؀-ۿ]"); LA = re.compile(r"[A-Za-z]")
STOP = {"ka","ke","ki","ko","se","mein","me","aur","hai","hain","tha","thi","the","ne","par","ek","koi","ye","yeh","wo","woh","bhi","hi","ko","liye","kar","kiya","gaya","gayi","hua","hui","hue","tha","thi","hain","tha"}
issues = []
out = []
for r in rows:
    for side in ("true","false"):
        for k in ("ur_"+side,):
            if not AR.search(r[k]) or LA.search(r[k]): issues.append((r["pair_id"], k, "UR has Latin or no Urdu"))
        for k in ("ru_"+side, "rmix_"+side):
            if AR.search(r[k]) or not LA.search(r[k]): issues.append((r["pair_id"], k, "RU/RMIX script"))
        for pre in ("ur_","ru_","rmix_"):
            if r[pre+side] == "": issues.append((r["pair_id"], pre+side, "empty"))
    if r["en_true"] == r["en_false"]: issues.append((r["pair_id"], "", "twins identical"))
    def toks(s): return re.findall(r"[A-Za-z']+", s.lower())
    ru_t, rm_t = toks(r["ru_true"]), toks(r["rmix_true"])
    ru_s, rm_s = set(ru_t), set(rm_t)
    eng = [w for w in rm_t if w not in ru_s]
    # count repeated English words
    from collections import Counter
    cnt = Counter(rm_t)
    eng_n = sum(cnt[w] for w in set(eng))
    idx = round(eng_n / max(1, len(rm_t)), 2)
    out.append((r["pair_id"], len(rm_t), eng_n, idx, " ".join(sorted(set(eng)))))
print("rows:", len(rows), "issues:", len(issues))
for i in issues: print("  ISSUE", i)
print("\npair_id  rmix_words  english_words  approx_english_share  english_words_found")
for o in out: print(f"{o[0]:9s} {o[1]:10d} {o[2]:13d} {o[3]:20.2f}  {o[4]}")
print("\nNote: this is a token-overlap heuristic, not the protocol mixing index.")
