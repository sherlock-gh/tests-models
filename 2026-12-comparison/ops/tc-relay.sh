#!/bin/sh
# Mirror Hermes's sandbox-local board files into the Work board folder.
# Usage: tc-relay.sh <board-folder>   (its path in our cmdline keeps the run "alive")
# Exits after an "end" event whose step is "round" appears, or when told via STOP file.
DST="$1"; SRC="$HOME/.hermes/artifacts/test-comparison/board"
mkdir -p "$DST"; touch "$SRC/events.jsonl" "$SRC/log.txt"
ne=$(wc -l < "$SRC/events.jsonl"); nl=$(wc -l < "$SRC/log.txt")
while [ ! -e "$SRC/STOP" ]; do
  e=$(wc -l < "$SRC/events.jsonl"); l=$(wc -l < "$SRC/log.txt")
  [ "$e" -gt "$ne" ] && tail -n $((e-ne)) "$SRC/events.jsonl" >> "$DST/events.jsonl" && ne=$e
  [ "$l" -gt "$nl" ] && tail -n $((l-nl)) "$SRC/log.txt" >> "$DST/log.txt" && nl=$l
  sleep 20
done
