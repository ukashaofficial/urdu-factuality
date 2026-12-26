#!/usr/bin/env python3
"""Commit + push results automatically.

  python tools/git_sync.py --once                       # one sync (PC)
  python tools/git_sync.py --every 300 --branch auto-results   # loop, push to a separate branch (Colab)

Auth
  * PC: uses your normal git login (Git Credential Manager). Nothing to configure.
  * Colab: put a fine-grained GitHub token (this repo only, Contents: read+write, short expiry) in
    Colab Secrets as GH_TOKEN and export it as an env var. It is passed with `git -c http.extraheader=...`
    for each command only; it is NOT written to .git/config and NOT printed.
"""
import argparse, base64, os, subprocess, sys, time
from pathlib import Path

DEFAULT_PATHS = ["results", "logs", "STATUS.md", "data", "protocol", "config", "tools", "analysis", "literature", "RUNBOOK.md"]


def run(cmd, token=None, check=False):
    pre = ["git"]
    if token:
        b = base64.b64encode(f"x-access-token:{token}".encode()).decode()
        pre += ["-c", f"http.extraheader=AUTHORIZATION: basic {b}"]
    r = subprocess.run(pre + cmd, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    if token:
        out = out.replace(token, "***")
    if check and r.returncode != 0:
        raise RuntimeError(out)
    return r.returncode, out


def sync_once(paths, branch, token, msg):
    code, top = run(["rev-parse", "--show-toplevel"])
    if code != 0:
        print("not inside a git repo"); return False
    os.chdir(top)
    existing = [p for p in paths if Path(p).exists()]
    if existing:
        run(["add", "-A", "--"] + existing)
    c, _ = run(["diff", "--cached", "--quiet"])
    if c != 0:
        run(["-c", "user.name=" + os.environ.get("GIT_AUTHOR_NAME", "auto-sync"),
             "-c", "user.email=" + os.environ.get("GIT_AUTHOR_EMAIL", "auto-sync@users.noreply.github.com"),
             "commit", "-m", msg])
        print("committed:", msg)
    cur = run(["rev-parse", "--abbrev-ref", "HEAD"])[1]
    target = branch or cur
    for attempt in range(3):
        has_remote_branch = run(["ls-remote", "--exit-code", "--heads", "origin", target], token)[0] == 0
        if has_remote_branch:
            run(["pull", "--rebase", "--autostash", "origin", target], token)
        code, out = run(["push", "origin", f"HEAD:refs/heads/{target}"], token)
        if code == 0:
            print(f"pushed to origin/{target}"); return True
        print(f"push attempt {attempt + 1} failed: {out[-300:]}")
        time.sleep(5)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--every", type=int, default=300, help="seconds between syncs in loop mode")
    ap.add_argument("--branch", default=None, help="push to this remote branch (default: current branch)")
    ap.add_argument("--paths", nargs="*", default=DEFAULT_PATHS)
    a = ap.parse_args()
    token = os.environ.get("GH_TOKEN") or None
    try:
        while True:
            try:
                rows = 0
                for p in Path("results").rglob("rows_*.jsonl"):
                    rows += sum(1 for _ in open(p, "rb"))
            except Exception:
                rows = -1
            sync_once(a.paths, a.branch, token, f"auto: sync {time.strftime('%Y-%m-%d %H:%M')} rows={rows}")
            if a.once:
                break
            time.sleep(a.every)
    except KeyboardInterrupt:
        print("final sync..."); sync_once(a.paths, a.branch, token, f"auto: final sync {time.strftime('%Y-%m-%d %H:%M')}")


if __name__ == "__main__":
    main()
