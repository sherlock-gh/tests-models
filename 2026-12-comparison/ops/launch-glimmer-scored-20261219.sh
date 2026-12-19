#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python=/Users/Shared/agent-tools/venv/bin/python
base="$HOME/.hermes/artifacts/test-comparison"
mkdir -p "$base"
exec >> "$base/glimmer-scored-launch-20261219.log" 2>&1
printf 'Launch requested: %s\n' "$(date -u +%FT%TZ)"
export TMPDIR="$HOME/.hermes/cache/scratch" PYTHONPATH="$PWD"
if [[ -f "$base/runner.pid" ]]; then
    read -r previous < "$base/runner.pid"
    if kill -0 "$previous" 2>/dev/null; then
        printf 'Refusing to replace live runner PID %s\n' "$previous"
        exit 1
    fi
fi
root="$base/scored-glimmer-20261219"
[[ -f "$root/preflight.json" && ! -e "$root/started.json" ]]
"$python" -c 'from comparison.gates import telemetry; from comparison.routes import GLIMMER; from comparison.tuning import ARTIFACTS; s=telemetry(ARTIFACTS, "glimmer-scored-prelaunch-20261219", GLIMMER); assert s["loaded_num_ctx"] == 65536'
nohup "$python" -u -m comparison.qwen4_pilot --model hf.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF:Q4_K_M --scored --subjects hf.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF:Q4_K_M --round scored-20261202T1858 --artifacts "$root" --prepared > "$root/runner.log" 2>&1 < /dev/null &
pid=$!
printf '%s\n' "$pid" > "$base/runner.pid"
read -r recorded < "$base/runner.pid"
[[ "$recorded" == "$pid" ]]
printf 'Launched PID %s; artifacts %s\n' "$recorded" "$root"
sleep 30
kill -0 "$pid"
"$python" -c 'import json, sys; from pathlib import Path; from comparison.runner import Journal, Runner; from comparison.tuning import dump; root=Path(sys.argv[1]); pid=int(sys.argv[2]); assert json.loads((root/"started.json").read_text())["pid"] == pid; state=Runner(Journal(root/"run/journal.jsonl")).state(); progressed=[c["cell_id"] for c in state["cells"].values() if c["state"] != "queued"]; assert progressed, "journal is still queueing"; dump(root/"startup-check.json", dict(pid=pid, alive=True, past_queueing=True, progressed_cells=progressed)); print("Single startup check passed:", pid, "alive; journal past queueing")' "$root" "$pid"
