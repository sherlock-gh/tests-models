#!/bin/sh
# Drives the test without the owner: Hermes (Sol) turns, runner waits, sponsor reviews.
# Usage: supervise.sh <board-folder> <today's first Codex weekly %> <job prompt file>
#   Hermes turn ends -> rate-limited?     wait for the stated reset, rerun the same job (max 8)
#                    -> runner.pid alive? wait for the runner to exit, then sponsor review
#                    -> otherwise         sponsor review
#   Sponsor review (claude -p) -> next.md: next Hermes job | owner-question.txt: stop, ask owner
# Daily cap: pause Hermes at +CAP weekly points over the day's first reading, until midnight;
# the same job is rerun after. HOLD file (younger than 2 h) delays each Hermes start.
# Every external command and timing can be overridden for tests (suptest/run.sh).
O=$(cd "$(dirname "$0")" && pwd); B="$1"; base="$2"; job="$3"
R=${R:-$(dirname "$O")}
A=${A:-$HOME/.hermes/artifacts/test-comparison}
HERMES=${HERMES:-"$R/bin/hermes-builder -t terminal,file --ignore-rules"}
SPONSOR=${SPONSOR:-"claude -p --model claude-opus-5-5 --permission-mode acceptEdits --add-dir $O --allowedTools Bash(git:*) Bash(python3:*) Bash(cat:*) Bash(ls:*) Bash(tail:*) Read Write Edit Grep Glob"}
BUDGET=${BUDGET:-$O/budget.sh}; EVENT=${EVENT:-$O/tc-event.sh}; TODAY=${TODAY:-"date +%F"}
POLL=${POLL:-30}; CHECK=${CHECK:-1200}; RUNPOLL=${RUNPOLL:-300}; CAP=${CAP:-18}; PAGE=${PAGE:-1}
TOK=$HOME/.config/test-comparison/claude.token
[ -s $TOK ] && { CLAUDE_CODE_OAUTH_TOKEN=$(tr -d " \n" < $TOK); export CLAUDE_CODE_OAUTH_TOKEN; }
RP=$A/runner.pid; day=$($TODAY); tries=0; reviews=0; cut=0
mkdir -p $A/site $A/board
status() {
  python3 -c 'import json,sys,datetime;json.dump({"now":sys.argv[1],"next":sys.argv[2],"updated":datetime.datetime.now().astimezone().isoformat()},open(sys.argv[3],"w"))' "$1" "${NEXT:-}" $A/ops-status.json
  [ "$PAGE" = 1 ] && (cd $R && python3 -m comparison.page) 2>> $O/page.log
}
ev() { $EVENT "$1" test "$2" "$3"; echo "$(date '+%F %T') $*" >> $O/supervise.log; status "$3"; }
newday() { d=$($TODAY); [ "$d" = "$day" ] && return 1; day=$d; base=$($BUDGET); return 0; }
stop_hermes() { pkill -P $1 2>/dev/null; kill $1 2>/dev/null; }
overcap() { pct=$($BUDGET); [ -z "$pct" ] && return 1; [ -z "$base" ] && base=$pct
  echo "$(date '+%F %T') weekly=$pct base=$base" >> $O/supervise.log; [ "$(echo "$pct - $base >= $CAP" | bc)" = 1 ]; }
capwait() { ev step running "Daily Codex cap reached; Hermes resumes after midnight (a runner on Adlerbot keeps going)"; until newday; do sleep $POLL; done; }
held() { [ -e $O/HOLD ] && [ -n "$(find $O/HOLD -mmin -120 2>/dev/null)" ]; }

if [ "$PAGE" = 1 ]; then
  pgrep -f "http.server 18080" >/dev/null || nohup python3 -m http.server 18080 --bind 0.0.0.0 --directory $(dirname "$R")/docs >> $O/http.log 2>&1 &
  pgrep -f "tc-relay.sh" >/dev/null || nohup $O/tc-relay.sh $B >> $O/relay.log 2>&1 &
fi
# The relay's command line keeps the run "alive" on the Work board; stop it on exit so an
# end event (an owner question included) is seen and alerted.
trap 'pkill -f "tc-relay.sh"' EXIT
n=$(ls $O/usage-*.json 2>/dev/null | wc -l | tr -d ' ')
ev start running "Supervisor started; results http://192.168.50.100:18080/"
skip=0; [ "$job" = none ] && skip=1   # job "none": a runner is already going; wait for it first
while :; do
  if [ $skip = 1 ]; then skip=0; rc=0; tries=0; cut=0; paused=0
  else
  while held; do sleep $POLL; done
  newday; overcap && capwait
  if [ $cut = 1 ]; then cat $O/efficiency.md $O/cutoff.md $job > $O/current.md; else cat $O/efficiency.md $job > $O/current.md; fi
  n=$((n+1)); (cd $R && exec $HERMES --usage-file $O/usage-$n.json --in . -z "$(cat $O/current.md)" < /dev/null > $O/hermes.log 2>&1) &
  hp=$!; paused=0; waited=0
  ev step running "Hermes working: $(head -c 120 $job | tr '\n' ' ')"
  while kill -0 $hp 2>/dev/null; do
    sleep $POLL; waited=$((waited+POLL))
    newday && echo "$(date '+%F %T') new day base=$base" >> $O/supervise.log
    [ $waited -lt $CHECK ] && continue; waited=0
    if overcap; then paused=1; stop_hermes $hp; capwait; fi
  done
  wait $hp; rc=$?
  if [ $paused = 1 ]; then cut=1; continue; fi
  if [ $rc -ne 0 ] && cat $O/hermes.log $O/usage-$n.json 2>/dev/null | grep -q -E "429|rate-limit|quota exhausted|usage limit"; then
    tries=$((tries+1)); [ $tries -gt 8 ] && { ev end failed "Codex rate-limited 8 times in a row; stopped"; exit 1; }
    w=$(cat $O/hermes.log $O/usage-$n.json 2>/dev/null | grep -o -E "retry after [0-9]+s" | tail -1 | grep -o -E "[0-9]+"); w=${w:-3600}; w=$((w+${MARGIN:-120}))
    ev step running "Waiting for Codex's limit to reset; Hermes retries at $(date -v+${w}S '+%H:%M')"
    sleep $w; cut=1; continue
  fi
  tries=0; cut=0
  fi
  if [ -s $RP ] && kill -0 $(cat $RP) 2>/dev/null; then
    ev step running "Runner going on Adlerbot; no LLM tokens used until it ends"
    t0=$(date +%s)
    while kill -0 $(cat $RP) 2>/dev/null; do sleep $RUNPOLL; done
    rm -f $RP; [ $(( $(date +%s) - t0 )) -ge ${RUNMIN:-1800} ] && reviews=0
  fi
  reviews=$((reviews+1)); [ $reviews -gt 6 ] && { ev end failed "Six sponsor reviews without a 30-minute run; stopped for the owner"; exit 1; }
  ev step running "Sponsor reviewing (Hermes exit $rc)"
  sfail=0
  while :; do
    rm -f $O/next.md $O/owner-question.txt
    (cd $R && $SPONSOR < $O/sponsor-review.md > $O/sponsor.log 2>&1); src=$?
    [ $src -eq 0 ] || [ -s $O/next.md ] || [ -s $O/owner-question.txt ] && break
    sfail=$((sfail+1)); [ $sfail -gt 12 ] && break
    [ $sfail = 1 ] && ev step failed "Sponsor review can't run (Claude sign-in expired?). Run claude auth login on Sherlock; it retries hourly and continues by itself."
    sleep ${SRETRY:-3600}
  done
  if [ -s $O/next.md ]; then job=$O/job-$n.md; mv $O/next.md $job; continue; fi
  if [ -s $O/owner-question.txt ]; then ev end failed "Owner decision needed: $(cat $O/owner-question.txt)"; exit 0; fi
  if [ $src -ne 0 ]; then ev end failed "Sponsor review failed (exit $src; Claude sign-in?); see $O/sponsor.log"; exit 1; fi
  ev end done "All steps finished; results http://192.168.50.100:18080/"; exit 0
done
