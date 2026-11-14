"""Watch a folder and sync it to Overleaf with olcli on every edit.

Usage: python olsync.py <folder>

Only the missing piece on top of olcli: it polls file times, waits until edits
settle, then runs `olcli sync <folder> --no-delete`. Files matched by .olignore
are skipped.
"""
import argparse
import fnmatch
import os
import subprocess
import sys
import time

import shutil

OLCLI = shutil.which("olcli") or "olcli"
POLL_S, SETTLE_S = 2, 3


def ignore_patterns(folder):
    path = os.path.join(folder, ".olignore")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def snapshot(folder, patterns):
    seen = {}
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in files:
            full = os.path.join(root, name)
            rel = os.path.relpath(full, folder).replace(os.sep, "/")
            if any(fnmatch.fnmatch(rel, p) for p in patterns):
                continue
            try:
                st = os.stat(full)
            except OSError:
                continue
            seen[rel] = (st.st_mtime_ns, st.st_size)
    return seen


def main():
    ap = argparse.ArgumentParser(description="Push a folder to Overleaf on every edit.")
    ap.add_argument("folder", nargs="?", default=".",
                    help="folder already linked to a project (.olcli.json); default: current folder")
    args = ap.parse_args()
    folder = os.path.abspath(args.folder)
    # pull then push; local deletions are never propagated to Overleaf
    cmd = [OLCLI, "sync", folder, "--no-delete"]

    last = snapshot(folder, ignore_patterns(folder))
    print(f"watching {folder} -> Overleaf (Ctrl+C stops)")
    while True:
        time.sleep(POLL_S)
        now = snapshot(folder, ignore_patterns(folder))
        if now == last:
            continue
        time.sleep(SETTLE_S)  # let the editor finish writing
        now = snapshot(folder, ignore_patterns(folder))
        changed = sorted(k for k in now.keys() | last.keys() if now.get(k) != last.get(k))
        print(time.strftime("%H:%M:%S"), "changed:", ", ".join(changed))
        result = subprocess.run(cmd, stdin=subprocess.DEVNULL)
        stamp = time.strftime("%H:%M:%S")
        print(f"synced at {stamp}" if result.returncode == 0
              else f"NOT synced at {stamp}: olcli failed ({result.returncode})")
        last = snapshot(folder, ignore_patterns(folder))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
