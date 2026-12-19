#!/usr/bin/env bash
set -euo pipefail

if (( $# < 2 )); then
    printf 'Usage: %s RUN_ROOT COMMAND [ARG ...]\n' "$0" >&2
    exit 2
fi

root=$1
shift
pid_file="$HOME/.hermes/artifacts/test-comparison/runner.pid"
mkdir -p "$root" "$(dirname "$pid_file")"
nohup "$@" > "$root/runner.log" 2>&1 < /dev/null &
pid=$!
printf '%s\n' "$pid" > "$pid_file"
printf '%s\n' "$pid"
