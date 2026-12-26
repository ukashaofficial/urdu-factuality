# RUNBOOK: resumable runs + auto git save

Rule of thumb: **re-running the same command always continues from where it stopped.** Nothing is lost except
at most the last few rows. Results are pushed to GitHub every 5 minutes, so even a dead Colab runtime or a
dead laptop does not lose work.

## 0. One-time: put the kit into the repo (PC, PowerShell)

```powershell
cd C:\Users\Ukash\Documents\urdu-factuality\urdu-factuality
git checkout main
git pull
# copy the folders tools\, analysis\, config\ and RUNBOOK.md from the zip into this folder, then:
copy config\templates.example.json config\templates.json   # then REPLACE the 3 prompts with your frozen v13 templates
mkdir logs, results, data\screen -ErrorAction SilentlyContinue
python tools\status.py
git add tools analysis config RUNBOOK.md STATUS.md
git commit -m "Add resumable runner, git sync, analysis scripts"
git push origin main
```

Stop the laptop from sleeping during a long run (PowerShell, once):

```powershell
powercfg /change standby-timeout-ac 0
powercfg /change monitor-timeout-ac 0
powercfg /setacvalueindex SCHEME_CURRENT SUB_BUTTONS LIDACTION 0
powercfg /setactive SCHEME_CURRENT
```
(The runner also asks Windows not to sleep while it runs. Keep the charger plugged in.)

## 1. ORDER OF WORK (do not skip)

1. Human gates first: supervisor named, 2 native raters, authoring time log. (see STATUS.md gates)
2. **English-only screen** (this runbook, section 2). Needs no Urdu text, no registration.
3. Simplify protocol, **register, git tag** (`git tag prereg-v1; git push origin prereg-v1`).
4. Only then: Urdu pilot on the surviving, human-verified pairs (section 3).

## 2. English screen (candidate pairs: data\screen\candidates.csv with columns pair_id,en_true,en_false)

```powershell
python tools\resume_runner.py --items data\screen\candidates.csv --templates config\templates.json `
  --model-id Qwen/Qwen3.5-9B --tag qwen35_9b --out results\english_screen --forms EN --scorer hf
python tools\resume_runner.py --items data\screen\candidates.csv --templates config\templates.json `
  --model-id google/gemma-4-12B-it --tag gemma4_12b --out results\english_screen --forms EN --scorer hf
python analysis\english_screen.py --rows results\english_screen --out data\screen --min-cells 5 --models qwen35_9b gemma4_12b
python tools\status.py
python tools\git_sync.py --once
```
Interrupted? Run the same two runner commands again. Changed a template or the CSV? The runner refuses
(config hash) and tells you to use a new `--out` folder; that is protecting your registered protocol.

## 3. Pilot / main run (AFTER registration), only the screened pairs

First fill ur_/ru_/rmix_ columns for the survivors in the SAME candidates.csv (same pair_id).

```powershell
python tools\resume_runner.py --items data\screen\candidates.csv --templates config\templates.json `
  --model-id Qwen/Qwen3.5-9B --tag qwen35_9b --out results\pilot_v1 --only-pairs data\screen\survivors.txt --scorer hf
python tools\resume_runner.py --items data\screen\candidates.csv --templates config\templates.json `
  --model-id google/gemma-4-12B-it --tag gemma4_12b --out results\pilot_v1 --only-pairs data\screen\survivors.txt --scorer hf
python analysis\make_tables.py --rows results\pilot_v1 --out results\pilot_v1\tables --power
```
`make_tables.py` works on partial data too. `--power` prints design-time power from the observed spread.

## 4. Colab (GPU). One cell, safe to re-run after ANY reset

First: Colab left sidebar > Secrets > add `GH_TOKEN` (GitHub fine-grained token, **this repo only**,
Contents: read+write, short expiry). Never paste the token into a cell or send it to anyone.

```python
import os, base64, subprocess
from google.colab import userdata
os.environ["GH_TOKEN"] = userdata.get("GH_TOKEN")
REPO = "https://github.com/ukashaofficial/urdu-factuality.git"
HDR = "http.extraheader=AUTHORIZATION: basic " + base64.b64encode(("x-access-token:" + os.environ["GH_TOKEN"]).encode()).decode()
def g(*a, cwd="/content/uf"):
    r = subprocess.run(["git", "-c", HDR, *a], cwd=cwd, capture_output=True, text=True)
    print((r.stdout + r.stderr).replace(os.environ["GH_TOKEN"], "***")[-400:]); return r.returncode

if not os.path.isdir("/content/uf/.git"):
    g("clone", REPO, "/content/uf", cwd="/content")
g("fetch", "origin")
if g("checkout", "-B", "auto-results", "origin/auto-results") != 0:   # first time: branch does not exist yet
    g("checkout", "-B", "auto-results")
g("-c", "user.name=colab", "-c", "user.email=colab@users.noreply.github.com", "merge", "origin/main", "--no-edit")  # pick up newer main
os.chdir("/content/uf")
subprocess.run("pip -q install bitsandbytes accelerate transformers", shell=True)
os.makedirs("logs", exist_ok=True)
```

Then start the background jobs (second cell). They keep running if you close the tab for a while; if the
runtime dies, just run both cells again and everything resumes from GitHub.

```python
%%bash
cd /content/uf
nohup python tools/git_sync.py --every 300 --branch auto-results > logs/sync.log 2>&1 &
nohup bash -c "python tools/resume_runner.py --items data/screen/candidates.csv --templates config/templates.json --model-id Qwen/Qwen3.5-9B --tag qwen35_9b --out results/pilot_v1 --only-pairs data/screen/survivors.txt --scorer hf && python tools/resume_runner.py --items data/screen/candidates.csv --templates config/templates.json --model-id google/gemma-4-12B-it --tag gemma4_12b --out results/pilot_v1 --only-pairs data/screen/survivors.txt --scorer hf" > logs/run.log 2>&1 &
sleep 5; tail -n 3 logs/run.log
```
Watch progress: `!tail -n 5 /content/uf/logs/run.log` and `!python /content/uf/tools/status.py`.
(For the English screen on Colab swap the paths/`--forms EN`/`--out results/english_screen` as in section 2.)

## 5. Get Colab results back on the PC

```powershell
git fetch origin
git checkout origin/auto-results -- results
python analysis\make_tables.py --rows results\pilot_v1 --out results\pilot_v1\tables
```

## What is NOT verified
* `tools/hf_scorer.py` was tested only logic-wise (mock scorer, no GPU). Your own validated scoring code
  (colab_next.py) wins: wrap it in a class `Scorer(model_id)` with `.score(prompt, meta)` and `.close()`,
  and pass `--scorer path\to\your_scorer.py`.
* Prompt templates in `config/templates.example.json` are placeholders, not your frozen v13 templates.
