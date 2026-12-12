#!/bin/sh
# Keeps macOS awake while Claude Code is working on a turn.
# Usage: caffeinate.sh start|stop   (hook JSON arrives on stdin)
set -eu

command -v caffeinate >/dev/null || exit 0

session=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("session_id","default"))' 2>/dev/null || echo default)
pidfile="${TMPDIR:-/tmp}/claude-caffeinate-$session.pid"

if [ -f "$pidfile" ]; then
  kill "$(cat "$pidfile")" 2>/dev/null || true
  rm -f "$pidfile"
fi

if [ "${1:-}" = start ]; then
  caffeinate -dimsu >/dev/null 2>&1 &
  echo $! > "$pidfile"
fi
