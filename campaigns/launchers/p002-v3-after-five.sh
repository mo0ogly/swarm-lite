#!/usr/bin/env bash
# P0-02 V3, 60 episodes, after the five series in the queue. Approved on 28 Dec 2026.
# Usage: p002-v3-after-five.sh PLAN SHA256 [check]
# Waits until p4, hr, aa, d2c and wn are all DONE in the queue registry. A series that stopped on an error or was cut keeps V3 waiting:
# resuming that series during V3 would stop V3 for good. Then p002_v3_queue.py does its own checks, five quiet minutes and the 60 episodes.
set -u; umask 077
M=/mnt/trials; R=$M/tmp/lite-v3-assembly-r1; Q=$HOME/.local/share/lite-queue/lite_queue.py
PLAN=${1:?plan}; SHA=${2:?sha256}; export TMPDIR=$M/tmp TMP=$M/tmp TEMP=$M/tmp PYTHONDONTWRITEBYTECODE=1
left() { python3 -IB "$Q" status | awk 'BEGIN{split("p4 hr aa d2c wn",n," "); for(i in n) w[n[i]]=1} ($1 in w){ if($2=="done") delete w[$1]; else w[$1]=$2 } END{for(k in w) printf "%s:%s ",k,w[k]}'; }
cd "$R" || exit 1
python3 -B campaigns/p002_v3_queue.py check "$PLAN" "$SHA" || { echo "V3 STOP: plan check $(date '+%F %T')"; exit 1; }
[ "${3:-}" = check ] && { echo "still to finish: $(left)"; exit 0; }
last=none
while :; do
  now=$(left; echo "rc=${PIPESTATUS[0]}")
  [ "$now" = "rc=0" ] && break
  [ "$now" != "$last" ] && { echo "V3 waits for: $now $(date '+%F %T')"; last=$now; }
  sleep 60
done
echo "V3 five series done $(date '+%F %T')"
exec python3 -B campaigns/p002_v3_queue.py wait "$PLAN" "$SHA"
