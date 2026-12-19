#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python=/Users/Shared/agent-tools/venv/bin/python
base="$HOME/.hermes/artifacts/test-comparison"
mkdir -p "$base"
exec >> "$base/glimmer-pilot-launch-20261219.log" 2>&1
printf 'Launch requested: %s\n' "$(date -u +%FT%TZ)"
export TMPDIR="$HOME/.hermes/cache/scratch" PYTHONPATH="$PWD"
if [[ -f "$base/runner.pid" ]]; then
    read -r previous < "$base/runner.pid"
    if kill -0 "$previous" 2>/dev/null; then
        printf 'Refusing to replace live runner PID %s\n' "$previous"
        exit 1
    fi
fi
root="$base/pilot-glimmer-20261219"
[[ -f "$root/preflight.json" && ! -e "$root/started.json" ]]
"$python" -c 'from comparison.gates import telemetry; from comparison.routes import GLIMMER; from comparison.tuning import ARTIFACTS; s=telemetry(ARTIFACTS, "glimmer-pilot-prelaunch-20261219", GLIMMER); assert s["loaded_num_ctx"] == 65536'
nohup "$python" -u -m comparison.qwen4_pilot --model hf.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF:Q4_K_M --prepared > "$root/runner.log" 2>&1 < /dev/null &
pid=$!
printf '%s\n' "$pid" > "$base/runner.pid"
read -r recorded < "$base/runner.pid"
[[ "$recorded" == "$pid" ]]
printf 'Launched PID %s; artifacts %s; log %s\n' "$recorded" "$root" "$root/runner.log"
