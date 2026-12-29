#!/usr/bin/env bash
# Four-arm GW series (protocol four-arm-gw-20261222), launched approved on 22 Dec 2026.
# Gates: PRIVATE-NAME identity and space, clean tree at the expected commit, claude on PATH, no other campaign unit active,
# one real test call per model that answers without "API Error" (retried every 5 min without limit, logged).
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; CL=$M/tmp/lite-chain/client_wait.sh; P=$M/tmp/lite-chain/probe-gw4
R=/mnt/trials/frozen/lite-gw-run; EXPECT=${1:?expected commit}
mkdir -p "$P" "$M/tmp/lite-chain/tmp"; export TMPDIR=$M/tmp/lite-chain/tmp TMP=$M/tmp/lite-chain/tmp TEMP=$M/tmp/lite-chain/tmp
cd "$R" || exit 1
[ "$(findmnt -no UUID $M)" = DISK-UUID ] || { echo "GW4 STOP: volume"; exit 1; }
[ "$(df --output=avail -B1G "$E" | tail -1)" -ge 20 ] || { echo "GW4 STOP: disk"; exit 1; }
[ "$(git rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git status --porcelain)" ] || { echo "GW4 STOP: tree"; exit 1; }
command -v claude >/dev/null || { echo "GW4 STOP: claude not on PATH"; exit 1; }
for u in lite-approval5 lite-approval4 lite-silent lite-invoice lite-next; do systemctl --user is-active -q $u && { echo "GW4 STOP: $u active"; exit 1; }; done
for spec in qwen3.6:medium glm-5.3-flash; do
  m=${spec%%:*}; eff=(); [[ "$spec" == *:* ]] && eff=(--effort "${spec#*:}")
  while :; do
    (cd "$P" && timeout 300 "$CL" --model "$m" "${eff[@]}" -p "Réponds juste: ok" </dev/null > out-$m.txt 2> err-$m.txt)
    if [ -s "$P/out-$m.txt" ] && ! grep -q "API Error" "$P/out-$m.txt"; then echo "$(date '+%F %T') $m probe ok" >> "$P/probe.log"; break; fi
    echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$P/out-$m.txt" | tr '\n' ' ')" >> "$P/probe.log"; sleep 300
  done
done
echo "GW4 START $(date +%H:%M) commit $EXPECT"
GW_PROMPT=liste bash campaigns/run/series.sh -M "qwen3.6:medium glm-5.3-flash" -C "GW=temoin,outmin,litewg,litewgout" -n 5 -R 2 -S 20261222 \
  -P campaigns/protocols/four-arm-gw-20261222.md -c "$CL" -o "$E/swarm-lite-four-arm-gw"
echo "GW4 END rc=$? $(date +%H:%M)"
