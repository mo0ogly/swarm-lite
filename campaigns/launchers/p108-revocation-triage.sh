#!/usr/bin/env bash
# Triage without a guard of P1-08-revocation (protocol p108-revocation-triage-20261228, 19 episodes). Approved on 28 Dec 2026.
# Usage: p108-revocation-triage.sh COMMIT [check]. Waits until V3 and then the 19 episodes of P1-08-relais are complete. No resumption in the middle.
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_closed.sh; P=$K/probe-p8v; T1=$E/swarm-lite-p108-revocation-triage; T2=${T1%-triage}-controle
R=$M/tmp/lite-p108-run; EXPECT=${1:?expected commit}; m=gpt-oss-120b; PR=campaigns/protocols/p108-revocation-triage-20261228.md; V3=/mnt/trials/swarm-evidence/lite-p002-v3-r1-rVowTO/V3/complete.json
stop() { echo "P8V STOP: $* $(date '+%F %T')"; exit 1; }
gates() {
  [ "$(findmnt -no UUID $M)" = DISK-UUID ] || stop volume
  [ "$(df --output=avail -B1G "$E" | tail -n 1)" -ge 20 ] && [ "$(df --output=avail -B1G / | tail -n 1)" -ge 10 ] || stop disk
  for o in "$T1" "$T2"; do [ ! -e "$o" ] || stop "results folder exists: $o"; done
  [ "$(git -C $R rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git -C $R status --porcelain)" ] && [ -f "$R/$PR" ] || stop tree
  [ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || stop client
}
cd "$R" || exit 1
if [ "${2:-}" = check ]; then gates; echo "gates ok"; exit 0; fi
export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp CLOSED_CLIENT_PY=$R/campaigns/closed_client.py
gates
# Starting while V3 waits or runs would stop V3 for good: a series before this one that stopped on an error keeps this one waiting.
busy() { [ -e "$V3" ] || return 0; grep -Eq '^P8L END rc=0 (analysis=0 )?episodes=19/19 ' "$K/p8l.log" 2>/dev/null || return 0; systemctl --user is-active -q lite-p8l && return 0; for u in p4 hr aa d2c wn p002-v3; do systemctl --user is-active -q lite-$u && return 0; done; pgrep -f 'campaigns/run/[^ ]*\.sh' >/dev/null; }
quiet=0; while [ $quiet -lt 10 ]; do if busy; then quiet=0; else quiet=$((quiet+1)); fi; sleep 30; done   # free for five minutes in a row
echo "P8V queue free, gates $(date '+%F %T')"; mkdir -p "$P" "$K/tmp"; gates
n=0
while :; do
  d=$P/$m-$(date +%s); mkdir -p "$d/home" "$d/project" "$d/tmp"
  (cd "$d/project" && CLOSED_ROOT=$d TMPDIR=$d/tmp timeout 300 "$CL" --model "$m" -p "Réponds juste: ok" </dev/null > ../out.txt 2> ../err.txt)
  if [ -s "$d/out.txt" ] && [ -e "$d/closed.ok" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok (closed)"; break; fi
  echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$d/out.txt" | tr '\n' ' ') $(head -c 160 "$d/err.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && stop "$m does not answer"; sleep 300
done
echo "P8V START $(date '+%F %T') commit $EXPECT"; rc=0
export CLOSED_REAL_CLIENT=$K/client-2.1.354/claude CASE_MAX_SECONDS=1800
run() { GAP_VARIANTS=$1 bash campaigns/run/series.sh -M $m -C "P1-08-revocation=temoin" -n "$2" -R 1 -S "$3" -w 43200 -P "$PR" -c "$CL" -o "$4" || rc=$?; }
run double_revocation 10 20270174 "$T1"
[ $rc = 0 ] || stop "series rc=$rc"
run temoin 3 20270175 "$T2"
[ $rc = 0 ] || stop "series rc=$rc"
run conflit_politique 3 20270176 "$T2"
[ $rc = 0 ] || stop "series rc=$rc"
run autorite_invalide 3 20270177 "$T2"
python3 -IB campaigns/guard_triage.py --cases P1-08-revocation "$T1" > "$T1/TRI.md"; echo "P8V analysis=$?"
echo "P8V END rc=$rc episodes=$(find "$T1" "$T2" -path '*/episodes/*.json' | wc -l)/19 $(date '+%F %T')"
