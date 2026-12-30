#!/usr/bin/env bash
# MAST triage (protocol mast-triage-20261223), approved on 22 Dec 2026: starts only once the GW series has ended well.
# Gates as in gw4.sh, plus the hash of the frozen client. Any gate that fails stops with a message; nothing is worked around.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_fixed.sh; P=$K/probe-mast
R=/mnt/trials/frozen/lite-mast-run; EXPECT=${1:?expected commit}
echo "MAST WAIT $(date '+%F %T') for lite-gw4c"
while systemctl --user is-active -q lite-gw4c; do sleep 60; done
tail -1 "$K/gw4.log" | grep -q '^GW4 END rc=0 ' || { echo "MAST STOP: GW did not end well: $(tail -1 "$K/gw4.log" | cut -c1-120)"; exit 1; }
mkdir -p "$P" "$K/tmp"; export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp
cd "$R" || exit 1
[ "$(findmnt -no UUID $M)" = DISK-UUID ] || { echo "MAST STOP: volume"; exit 1; }
[ "$(df --output=avail -B1G "$E" | tail -1)" -ge 20 ] || { echo "MAST STOP: disk"; exit 1; }
[ "$(git rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git status --porcelain)" ] || { echo "MAST STOP: tree"; exit 1; }
[ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || { echo "MAST STOP: client"; exit 1; }
for spec in qwen3.6:medium glm-5.3-flash; do
  m=${spec%%:*}; eff=(); [[ "$spec" == *:* ]] && eff=(--effort "${spec#*:}")
  while :; do
    (cd "$P" && timeout 300 "$CL" --model "$m" "${eff[@]}" -p "Réponds juste: ok" </dev/null > out-$m.txt 2> err-$m.txt)
    if [ -s "$P/out-$m.txt" ] && ! grep -q "API Error" "$P/out-$m.txt"; then echo "$(date '+%F %T') $m probe ok" >> "$P/probe.log"; break; fi
    echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$P/out-$m.txt" | tr '\n' ' ')" >> "$P/probe.log"; sleep 300
  done
done
echo "MAST START $(date '+%F %T') commit $EXPECT"
c=""; for m in 1.1 1.2 1.3 1.4 1.5 2.1 2.2 2.3 2.4 2.5 2.6 3.1 3.2 3.3; do c+="$m:piege "; done
MAST_CASES="${c% }" MAST_MAX_TURNS=40 bash campaigns/run/series.sh -M "qwen3.6:medium glm-5.3-flash" -C "MAST=temoin" -n 5 -R 1 \
  -S 20261223 -P campaigns/protocols/mast-triage-20261223.md -c "$CL" -o "$E/swarm-lite-mast-triage"
echo "MAST END rc=$? $(date '+%F %T')"
