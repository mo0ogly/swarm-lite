#!/usr/bin/env bash
# Silent-payer pilot, right after the duplicate-invoice pilot. One client at a time. Simulated provider only.
set -u; umask 077
E=/mnt/trials/swarm-evidence; CL=/mnt/trials/tmp/lite-chain/client_wait.sh
cd /mnt/trials/frozen/lite-silent-run || exit 1
while systemctl --user is-active -q lite-rest || systemctl --user is-active -q lite-next || systemctl --user is-active -q lite-invoice; do sleep 30; done
grep -q '^FAC END' /mnt/trials/tmp/lite-chain/invoice.log || { echo "SILENT STOP: the invoice pilot did not finish"; exit 1; }
[ "$(findmnt -no UUID /mnt/trials)" = DISK-UUID ] || { echo "SILENT STOP: volume"; exit 1; }
[ "$(df --output=avail -B1G "$E" | tail -1)" -ge 20 ] || { echo "SILENT STOP: disk"; exit 1; }
for m in glm-5.3-flash gpt-oss-120b; do echo "SILENT START $m $(date +%H:%M)"; FAC_VARIANTS="muet absent" bash campaigns/run/FAC.sh -n 4 -m $m -s 20261230 -a "relais bail bailverif lite litebail" -c $CL -o $E/swarm-lite-silent-payer; echo "SILENT rc=$? $(date +%H:%M)"; done
python3 -I -B campaigns/invoice/invoice_report.py $E/swarm-lite-silent-payer | tee $E/swarm-lite-silent-payer/RAPPORT-FAC.md
echo "SILENT END $(date +%H:%M)"
