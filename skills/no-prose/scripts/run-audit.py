#!/usr/bin/env python3
"""List what each headless Claude Code run opened and ran.

Usage: python run-audit.py <log file or folder> [...]

Each log is the output of
  claude -p "<task>" --output-format stream-json --verbose
A FLAG line marks a path outside the run's own folder, a read of git history,
or a second run sharing a folder.
"""
import glob
import json
import os
import re
import sys

READERS = {"Read", "Grep", "Glob", "NotebookRead"}
DRIVE_PATH = re.compile(r"[A-Za-z]:[\\/][^\s\"'|;&<>]*")
HOME_PATH = re.compile(r"(^|[\s\"'=])(~[\\/]|\$HOME\b|\$env:USERPROFILE\b|%USERPROFILE%)")
GIT_HISTORY = re.compile(r"\bgit\b[^|;&]*\b(log|show|reflog|stash|checkout|worktree|blame)\b")


def load(path):
    raw = open(path, "rb").read()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        text = raw.decode("utf-16")
    else:
        text = raw.decode("utf-8-sig", errors="replace")
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                yield json.loads(line)
            except ValueError:
                pass


def norm(path):
    return os.path.normcase(os.path.normpath(path))


def audit(path, seen_folders):
    cwd, model, skills, flags, rows, cost = "", "", [], [], [], None
    for event in load(path):
        kind = event.get("type")
        if kind == "system" and event.get("subtype") == "init":
            cwd, model = event.get("cwd", ""), event.get("model", "")
            skills = event.get("skills", [])
        elif kind == "assistant":
            for block in event.get("message", {}).get("content", []):
                if block.get("type") != "tool_use":
                    continue
                name, args = block.get("name", ""), block.get("input", {}) or {}
                target = args.get("file_path") or args.get("path") or args.get("notebook_path") or ""
                if name == "Bash" or name == "PowerShell":
                    command = " ".join(str(args.get("command", "")).split())
                    shown = command
                    for prefix in ('cd "%s" && ' % cwd.replace("\\", "/"), 'cd "%s" && ' % cwd):
                        if cwd and shown.startswith(prefix):
                            shown = shown[len(prefix):]
                    rows.append("%-6s %s" % ("run", shown[:110]))
                    if GIT_HISTORY.search(command):
                        flags.append("git history command: " + shown[:90])
                    outside = [m for m in DRIVE_PATH.findall(command)
                               if cwd and not norm(m).startswith(norm(cwd))]
                    if outside or HOME_PATH.search(command):
                        flags.append("command names a path outside the run folder: " + (outside[0] if outside else "home folder"))
                    continue
                if name == "Skill":
                    rows.append("%-6s %s" % ("skill", args.get("skill", "")))
                    continue
                if name in ("Agent", "Task"):
                    rows.append("%-6s %s" % ("agent", str(args.get("description", ""))[:80]))
                    continue
                verb = "read" if name in READERS else "write"
                pattern = str(args.get("pattern", ""))
                shown = (pattern + "  in " + (target or ".")) if pattern else target
                rows.append("%-6s %s" % (verb, shown))
                if target and cwd and os.path.isabs(target):
                    if not norm(target).startswith(norm(cwd)):
                        flags.append("%s outside the run folder: %s" % (verb, target))
        elif kind == "result":
            cost = event.get("total_cost_usd")
    if cwd:
        key = norm(cwd)
        if key in seen_folders:
            flags.append("folder also used by " + seen_folders[key])
        seen_folders[key] = os.path.basename(path)
    print("== " + os.path.basename(path))
    print("   folder: %s" % (cwd or "(no init record: is this a stream-json log?)"))
    print("   model: %s   cost: %s" % (model, cost))
    print("   skills available to the run: %d (a 'skill' row below means one was used)" % len(skills))
    for row in rows:
        short = row.replace(cwd, ".") if cwd else row
        print("   " + short)
    for flag in flags:
        print("   FLAG " + flag)
    print()
    return len(flags)


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    paths = []
    for arg in sys.argv[1:]:
        if os.path.isdir(arg):
            paths += sorted(glob.glob(os.path.join(arg, "*.jsonl")))
        else:
            paths.append(arg)
    if not paths:
        sys.exit("no .jsonl logs found")
    seen, total = {}, 0
    for path in paths:
        total += audit(path, seen)
    print("%d runs, %d flags" % (len(paths), total))


if __name__ == "__main__":
    main()
