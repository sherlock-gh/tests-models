#!/bin/bash
# On Sherlock: after the placeholder fix, prove the check, then void Flash-Next's round3 test 1
# results so start.sh round3 runs its unit again (3 runs). A minute at most.
set -u
cd ~/workspaces/tests/tests-2026-11-models || exit 1
S=results/round3; R=$S/a; W=~/workspaces/tests/2026-11-models/round3-a
for l in a b; do p=$(cat $S/$l/runner.lock/pid 2>/dev/null) && kill -0 "$p" 2>/dev/null && { echo "lane $l runs: stop"; exit 1; }; done
[ -f $S/halt ] && { echo "halted: $(cat $S/halt)"; exit 1; }
perl -e 'alarm 600; exec @ARGV' ./validate.sh || { echo "VALIDATION FAILED: nothing voided"; exit 1; }
want() { python3 test1/check.py "$2" "$3" >/dev/null; rc=$?; [ $rc = "$1" ] && echo "ok     $2 $3: exit $rc" || { echo "WRONG  $2 $3: exit $rc, wanted $1"; exit 1; }; }
want 0 $W/test1-flash-r1/cleaning tasks
want 0 $W/test1-flash-r3/cleaning tasks
want 1 $W/test1-gemma31-r2/cleaning plan
V=$R/void-flash-20261113; mkdir -p $V
mv $R/why/test1-flash-* $V/ 2>/dev/null
awk -F'\t' '$1=="flash"' $R/test1.tsv > $V/test1.tsv
awk -F'\t' '$1!="flash"' $R/test1.tsv > $R/test1.tsv.new && mv $R/test1.tsv.new $R/test1.tsv
grep '"run": "test1-flash-' $R/runs.jsonl >> $R/runs-void.jsonl
grep -v '"run": "test1-flash-' $R/runs.jsonl > $R/runs.jsonl.new; mv $R/runs.jsonl.new $R/runs.jsonl
rm -rf $S/claims/flash-1
echo "voided: $(wc -l < $V/test1.tsv | tr -d ' ') flash runs, kept in $V; ready for start.sh round3"
