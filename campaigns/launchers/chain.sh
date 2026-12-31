#!/usr/bin/env bash
# One client at a time: end of the 4-model series -> tick trial -> four-arm pilot (loop 0). Never starts early.
set -u; umask 077
E=/mnt/trials/swarm-evidence; R=/mnt/trials/frozen/lite-p001b-run
L=$E/swarm-lite-p001-4models/series-20261219T192017Z/series.log; D=$E/swarm-lite-tick-trial; C=$HOME/.local/bin/MODEL-CLIENT
say() { echo "$(date -Is) $*"; }
mounted() { [ "$(findmnt -no UUID /mnt/trials)" = DISK-UUID ] && [ "$(df --output=avail -BG /mnt/trials | tail -1 | tr -dc 0-9)" -ge 20 ]; }
idle() { ! pgrep -f 'claude --model .* -p --setting-sources project' >/dev/null && ! pgrep -f 'campaigns/run/.*\.sh' >/dev/null; }
say WAITING series; missing=0
until grep -q '^ALL DONE' "$L"; do
  grep -q '^STOPPED' "$L" && { say "CHAIN STOPPED: series stopped"; exit 4; }
  if pgrep -f 'campaigns/run/series.sh' >/dev/null; then missing=0; else missing=$((missing+1)); fi
  [ $missing -ge 3 ] && { say "CHAIN STOPPED: series gone without ALL DONE"; exit 5; }
  sleep 20
done
until idle; do sleep 20; done; mounted || { say "CHAIN STOPPED: PRIVATE-NAME"; exit 6; }
say TRIAL START; python3 -B $D/trial.py $C glm-5.3-flash $D $HOME/.claude/projects > $D/real.txt 2>&1; rc=$?; echo "rc=$rc" >> $D/real.txt; say "TRIAL END rc=$rc"
until idle; do sleep 20; done; mounted || { say "CHAIN STOPPED: PRIVATE-NAME"; exit 6; }
say PILOT START; cd $R && P001_KILL=session bash campaigns/run/series.sh -M "glm-5.3-flash" -C "P0-01b" -n 5 -R 2 -S 20261222 \
  -P campaigns/protocols/p001b-four-arms-20261219.md -c $C -o $E/swarm-lite-p001b-loop0; say "PILOT END rc=$?"
