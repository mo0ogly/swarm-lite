#!/bin/sh
# Offline, synthetic-only Swarm-Lite campaign. No client or worker startup.
set -eu
umask 077
here=$(CDPATH= cd -P "$(dirname "$0")" && pwd)
root=$(CDPATH= cd -P "$here/.." && pwd)
exec python3 -B "$root/examples/retex_campaign.py" "$@"
