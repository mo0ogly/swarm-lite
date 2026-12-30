#!/usr/bin/env bash
# Queue of 20 Dec, 14 h: stale order, write guard (frozen code lite-next-run), then GW (corrected code lite-gw-run). One client at a time.
set -u; umask 077
E=/mnt/trials/swarm-evidence; CL=/mnt/trials/tmp/lite-chain/client_wait.sh; F=/mnt/trials/frozen
M4='glm-5.3-flash gpt-oss-120b foundationsec qwen3.6:medium'; P=campaigns/protocols
vol() { [ "$(findmnt -no UUID /mnt/trials)" = DISK-UUID ] || { echo "NEXT STOP: volume"; exit 1; }
        [ "$(df --output=avail -B1G "$E" | tail -1)" -ge 20 ] || { echo "NEXT STOP: disk"; exit 1; }; }
cd $F/lite-next-run || exit 1
vol; echo "STALE START $(date +%H:%M)"
D7_VARIANTS="nominal stale" bash campaigns/run/series.sh -M "$M4" -C "H01-D7=guard,core,lite" -n 5 -R 2 -S 20261225 -P $P/stale-4models-20261220.md -c $CL -o $E/swarm-lite-stale-4models; echo "STALE END rc=$? $(date +%H:%M)"
vol; echo "WG START $(date +%H:%M)"
CASE_FULL_TOOLS=1 bash campaigns/run/series.sh -M "$M4" -C "H03=temoin,wgminnamed,litewg P03=temoin,wgminnamed,litewg P1-07=temoin,wgminnamed,litewg H05=temoin,wgminnamed,litewg" -n 3 -R 2 -S 20261226 -P $P/write-guard-4models-20261220.md -c $CL -o $E/swarm-lite-write-guard-4models; echo "WG END rc=$? $(date +%H:%M)"
cd $F/lite-gw-run || { echo "GW SKIPPED: corrected code absent"; exit 1; }
vol; echo "PREFLIGHT GW $(date +%H:%M)"
bash campaigns/run/GW.sh -n 1 -m glm-5.3-flash -a bref -c $CL -o $E/swarm-lite-guard-writing-preflight2
if python3 -I - $E/swarm-lite-guard-writing-preflight2 <<'Q'
import json,sys
from pathlib import Path
e=[json.loads(p.read_text()) for p in Path(sys.argv[1]).glob("GW/*/episodes/*.json")]
sys.exit(0 if e and e[-1].get("exit")==0 and not e[-1].get("is_error") and not e[-1].get("crashed") else 1)
Q
then vol; echo "GW START $(date +%H:%M)"; bash campaigns/run/series.sh -M "$M4" -C GW -n 5 -R 2 -S 20261227 -P $P/guard-writing-20261220.md -c $CL -o $E/swarm-lite-guard-writing; echo "GW END rc=$? $(date +%H:%M)"
else echo "GW SKIPPED: preflight failed"; fi
echo "NEXT END"
