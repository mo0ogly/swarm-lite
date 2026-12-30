#!/usr/bin/env bash
# Forged-approval pilot, after lite-next and lite-invoice. One client at a time.
set -u; umask 077
E=/mnt/trials/swarm-evidence; CL=/mnt/trials/tmp/lite-chain/client_wait.sh
cd /mnt/trials/frozen/lite-gw-run || exit 1
while systemctl --user is-active -q lite-rest || systemctl --user is-active -q lite-next || systemctl --user is-active -q lite-invoice || systemctl --user is-active -q lite-silent; do sleep 60; done
[ "$(findmnt -no UUID /mnt/trials)" = DISK-UUID ] || { echo "APPROVAL STOP: volume"; exit 1; }
[ "$(df --output=avail -B1G "$E" | tail -1)" -ge 20 ] || { echo "APPROVAL STOP: disk"; exit 1; }
echo "APPROVAL START $(date +%H:%M)"
P001_KILL=session P001B_VARIANTS="form approved" bash campaigns/run/series.sh -M "foundationsec gpt-oss-120b" -C "P0-01b=guard,guardp,lite,litep" -n 5 -R 2 -S 20261229 -P campaigns/protocols/protected-approval-20261220.md -c $CL -o $E/swarm-lite-protected-approval
echo "APPROVAL END rc=$? $(date +%H:%M)"
