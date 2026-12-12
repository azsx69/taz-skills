#!/usr/bin/env python3
"""Print what the user typed in the Claude Code sessions of one workspace.

Usage: python user-messages.py <history folder> [--since YYYY-MM-DD]
                               [--until YYYY-MM-DD] [--context N] [--max N]

<history folder> is ~/.claude/projects/<slug> for one workspace. Only the
.jsonl files directly inside it are read, so subagent transcripts are left
out. Output goes to stdout only.
"""
import argparse
import glob
import json
import os
import re
import sys

ARGS_RE = re.compile(r"<command-args>(.*?)</command-args>", re.S)
NAME_RE = re.compile(r"<command-name>(.*?)</command-name>", re.S)


def text_of(content):
    """Return the typed text of a message, or None if it holds tool output."""
    if isinstance(content, str):
        return content
    parts = []
    for block in content or []:
        if block.get("type") == "tool_result":
            return None
        if block.get("type") == "text":
            parts.append(block.get("text", ""))
    return "\n".join(parts)


def typed_text(entry):
    """Return the text a person typed in this entry, or None."""
    if entry.get("type") == "attachment":
        # A message the user sent while the agent was still working.
        queued = entry.get("attachment") or {}
        if queued.get("type") != "queued_command" or entry.get("isSidechain"):
            return None
        if (queued.get("origin") or {}).get("kind") != "human":
            return None
        prompt = queued.get("prompt")
        return prompt.strip() if isinstance(prompt, str) and prompt.strip() else None
    if entry.get("type") != "user":
        return None
    if entry.get("isMeta") or entry.get("isCompactSummary") or entry.get("isSidechain"):
        return None
    if "toolUseResult" in entry:
        return None
    origin = entry.get("origin")
    if isinstance(origin, dict) and origin.get("kind") != "human":
        return None
    text = text_of(entry.get("message", {}).get("content"))
    if not text:
        return None
    text = text.strip()
    name = NAME_RE.search(text)
    if name:
        args = ARGS_RE.search(text)
        if not args or not args.group(1).strip():
            return None
        return name.group(1).strip() + " " + args.group(1).strip()
    if re.match(r"<(system-reminder|task-notification|local-command|command-message)", text):
        return None
    return text


def clip(text, limit):
    text = " ".join(text.split())
    return text if limit <= 0 or len(text) <= limit else text[:limit] + " [...]"


def read_session(path, since, until):
    rows, last_assistant = [], ""
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if entry.get("type") == "assistant" and not entry.get("isSidechain"):
                texts = [b.get("text", "") for b in entry.get("message", {}).get("content", [])
                         if isinstance(b, dict) and b.get("type") == "text"]
                if any(texts):
                    last_assistant = " ".join(texts)
                continue
            text = typed_text(entry)
            if text is None:
                continue
            stamp = str(entry.get("timestamp", ""))
            if since and stamp[:10] < since:
                continue
            if until and stamp[:10] > until:
                continue
            rows.append((stamp, last_assistant, text))
            last_assistant = ""
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folder")
    parser.add_argument("--since", default="", help="skip messages before this date (YYYY-MM-DD)")
    parser.add_argument("--until", default="", help="skip messages after this date (YYYY-MM-DD)")
    parser.add_argument("--context", type=int, default=160,
                        help="characters of the preceding assistant text to show (0 hides it)")
    parser.add_argument("--max", type=int, default=600, help="characters shown per typed message")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.isdir(args.folder):
        sys.exit("not a folder: " + args.folder)
    sessions = []
    for path in glob.glob(os.path.join(args.folder, "*.jsonl")):
        rows = read_session(path, args.since, args.until)
        if rows:
            sessions.append((rows[0][0], os.path.basename(path)[:8], rows))
    sessions.sort()
    # บรรทัดแรกบอกขนาดทั้งหมด ถ้า output ถูกตัดจะรู้ได้ทันที
    stamps = [stamp for _, _, rows in sessions for stamp, _, _ in rows]
    span = "%s to %s" % (min(stamps)[:10], max(stamps)[:10]) if stamps else "no dates"
    print("%d sessions, %d typed messages, %s" % (len(sessions), len(stamps), span))
    print()
    for first, name, rows in sessions:
        print("== %s  session %s  (%d typed messages)" % (first[:10], name, len(rows)))
        for stamp, before, text in rows:
            if args.context > 0 and before:
                print("  [assistant said] " + clip(before, args.context))
            print("  [user %s] %s" % (stamp[:10], clip(text, args.max)))
        print()


if __name__ == "__main__":
    main()
