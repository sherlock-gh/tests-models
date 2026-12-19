#!/bin/sh
# tc-event.sh <start|step|end> <step> <status> [note]  -> Work board events for test-comparison
R=$HOME/workspaces/tests/scaffolding/test-comparison
python3 -c 'import json,sys,time; e,s,st=sys.argv[1:4]; n=sys.argv[4] if len(sys.argv)>4 else ""
print(json.dumps({"ts":int(time.time()),"event":e,"step":s,"agent":"hermes","delegated_by":"owner -> sponsor (claude) -> hermes","purpose":"Model comparison (tests/test-comparison)","status":st,"note":n}))' "$@" >> "$R/events.jsonl"
