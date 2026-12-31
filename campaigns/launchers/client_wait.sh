#!/usr/bin/env bash
# Same client, but a call starts only once the model endpoint answers (network outage of 20 Dec 2026, 09:0x-09:58).
# Waits without limit and logs it; a cut during a call is not covered. Same wrapper for every arm.
H=MODEL-HOST; L=/mnt/trials/tmp/lite-chain/outages.log; w=0
until timeout 8 bash -c "</dev/tcp/$H/443" 2>/dev/null; do [ $w = 0 ] && echo "$(date '+%F %T') wait" >> "$L"; w=1; sleep 20; done
[ $w = 1 ] && echo "$(date '+%F %T') back" >> "$L"
exec $HOME/.local/bin/MODEL-CLIENT "$@"
