#!/usr/bin/env python3
"""Open the most recent Claude Code assistant response in $EDITOR.

Usage: last-response.py [N]
  N - open the Nth-from-last assistant text response (default 1 = the latest).
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

PROJECTS = os.path.expanduser("~/.claude/projects")


def latest_transcript():
    files = glob.glob(os.path.join(PROJECTS, "*", "*.jsonl"))
    if not files:
        sys.exit("No transcripts found under ~/.claude/projects")
    return max(files, key=os.path.getmtime)


def text_of(message):
    content = message.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [b.get("text", "") for b in content if b.get("type") == "text"]
        return "\n".join(p for p in parts if p)
    return ""


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    responses = []
    with open(latest_transcript()) as fh:
        for line in fh:
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            if d.get("type") != "assistant":
                continue
            text = text_of(d.get("message", {}))
            if text.strip():
                responses.append(text)
    if len(responses) < n:
        sys.exit(f"Only {len(responses)} assistant response(s) available")

    fd, path = tempfile.mkstemp(prefix="claude-response-", suffix=".md")
    with os.fdopen(fd, "w") as out:
        out.write(responses[-n])

    editor = os.environ.get("VISUAL") or os.environ.get("EDITOR") or "vi"
    subprocess.call(editor.split() + [path])


if __name__ == "__main__":
    main()
