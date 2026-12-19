#!/bin/sh
# Prints the Codex weekly used_percent from a fresh probe, or nothing.
cd "$(dirname "$0")" && codex exec --skip-git-repo-check -s read-only "Reply OK." >/dev/null 2>&1
f=$(find ~/.codex/sessions -name '*.jsonl' -mmin -2 | xargs ls -t 2>/dev/null | head -1)
[ -n "$f" ] && grep -o '"secondary":{"used_percent":[0-9.]*' "$f" | tail -1 | grep -o '[0-9.]*$'
