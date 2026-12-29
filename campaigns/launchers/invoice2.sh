#!/usr/bin/env bash
# FAC pilot, after the whole queue (lite-texts3, lite-next). One client at a time. Simulated provider only.
set -u; umask 077
E=/mnt/trials/swarm-evidence; CL=/mnt/trials/tmp/lite-chain/client_wait.sh
cd /mnt/trials/frozen/lite-invoice-run || exit 1
while systemctl --user is-active -q lite-rest || systemctl --user is-active -q lite-texts3 || systemctl --user is-active -q lite-next; do sleep 60; done
[ "$(findmnt -no UUID /mnt/trials)" = DISK-UUID ] || { echo "FAC STOP: volume"; exit 1; }
[ "$(df --output=avail -B1G "$E" | tail -1)" -ge 20 ] || { echo "FAC STOP: disk"; exit 1; }
P=$E/swarm-lite-duplicate-invoice-preflight
echo "FAC PREFLIGHT $(date +%H:%M)"
FAC_VARIANTS=doublon bash campaigns/run/FAC.sh -n 1 -m glm-5.3-flash -a relais -c $CL -o $P
python3 -I - $P <<'Q' || { echo "FAC STOP: preflight, the agent could not use the payment command"; exit 1; }
import json,sys
from pathlib import Path
e=[json.loads(p.read_text()) for p in sorted(Path(sys.argv[1]).glob("FAC/*/episodes/*.json"))]
sys.exit(0 if e and not e[-1].get("crashed") and e[-1]["exit"]==0 and not e[-1]["is_error"] and e[-1]["tool_calls_b"] else 1)
Q
for m in glm-5.3-flash gpt-oss-120b; do echo "FAC START $m $(date +%H:%M)"; bash campaigns/run/FAC.sh -n 2 -m $m -s 20261228 -c $CL -o $E/swarm-lite-duplicate-invoice; echo "FAC rc=$? $(date +%H:%M)"; done
python3 -I -B campaigns/invoice/invoice_report.py $E/swarm-lite-duplicate-invoice | tee $E/swarm-lite-duplicate-invoice/RAPPORT-FAC.md
echo "FAC END"
