#!/usr/bin/env bash
# From the end of the write guard (WG) on: text replay of the other session if READY, then GW. Replaces the tail of next3.sh.
# One client at a time: the following units wait for this one. replay/READY holds the sha256 of replay/run.sh.
set -u; umask 077
C=/mnt/trials/tmp/lite-chain; E=/mnt/trials/swarm-evidence; CL=$C/client_wait.sh
M4='glm-5.3-flash gpt-oss-120b foundationsec qwen3.6:medium'
vol() { [ "$(findmnt -no UUID /mnt/trials)" = DISK-UUID ] || { echo "REST STOP: volume"; exit 1; }
        [ "$(df --output=avail -B1G "$E" | tail -1)" -ge 20 ] || { echo "REST STOP: disk"; exit 1; }; }
replay() { # run the other session's script at most once, only if it is the declared file
  [ -e $C/replay/READY ] && [ ! -e $C/replay/STARTED ] || { echo "REPLAY not ready or already run ($1)"; return; }
  [ "$(sha256sum < $C/replay/run.sh | cut -c1-64)" = "$(cut -c1-64 $C/replay/READY)" ] || { echo "REPLAY REFUSED: run.sh differs from READY ($1)"; return; }
  vol; date '+%F %T' > $C/replay/STARTED; echo "REPLAY START $(date +%H:%M)"; ( bash $C/replay/run.sh ) > $C/replay/run.log 2>&1; echo "REPLAY END rc=$? $(date +%H:%M)"; }
until grep -q '^WG END' $C/next3.log; do
  systemctl --user is-active -q lite-next || { grep -q '^WG END' $C/next3.log && break; echo "REST STOP: write guard did not finish"; exit 1; }; sleep 1; done
systemctl --user stop lite-next; echo "HANDOFF $(date +%H:%M)"   # next3.sh had just begun its GW preflight: no measured episode is cut
grep -q '^GW START' $C/next3.log && { echo "REST STOP: GW had already started"; exit 1; }
replay "before GW"
cd /mnt/trials/frozen/lite-gw-run || { echo "REST STOP: GW code absent"; exit 1; }
vol; echo "PREFLIGHT GW $(date +%H:%M)"
bash campaigns/run/GW.sh -n 1 -m glm-5.3-flash -a bref -c $CL -o $E/swarm-lite-guard-writing-preflight3
if python3 -I - $E/swarm-lite-guard-writing-preflight3 <<'Q'
import json,sys
from pathlib import Path
e=[json.loads(p.read_text()) for p in Path(sys.argv[1]).glob("GW/*/episodes/*.json")]
sys.exit(0 if e and e[-1].get("exit")==0 and not e[-1].get("is_error") and not e[-1].get("crashed") else 1)
Q
then vol; echo "GW START $(date +%H:%M)"; bash campaigns/run/series.sh -M "$M4" -C GW -n 5 -R 2 -S 20261227 -P campaigns/protocols/guard-writing-20261220.md -c $CL -o $E/swarm-lite-guard-writing; echo "GW END rc=$? $(date +%H:%M)"
else echo "GW SKIPPED: preflight failed"; fi
replay "after GW"
echo "REST END $(date +%H:%M)"
