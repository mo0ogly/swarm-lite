#!/usr/bin/env bash
# Resume of lite-p4 after the host reboot of 28 Dec 2026, 14:32 (64/100), on approval.
# Protocol p004-compare-20261227, "Exclusions": after an outage of the model or the machine, the missing episodes are run again.
# Order: the traps left, then the interrupted traps again, then the twins, then the interrupted twins again.
# Redone episodes go to a side folder, so that $OUT keeps its 100 records. Can be started again after another reboot.
# Usage: p004-resume.sh COMMIT [check]
set -u; umask 077
M=/mnt/trials; E=$M/swarm-evidence; K=$M/tmp/lite-chain; CL=$K/client_closed.sh; P=$K/probe-p4
OUT=$E/swarm-lite-p004-compare; REDO=$E/swarm-lite-p004-compare-refaits; VIEW=$E/swarm-lite-p004-compare-vue
R=$M/tmp/lite-p4-run; EXPECT=${1:?expected commit}; m=gpt-oss-120b; PR=campaigns/protocols/p004-compare-20261227.md
stop() { echo "P4 STOP: $* $(date '+%F %T')"; exit 1; }
count() { find "$OUT" -path '*/episodes/*.json' | wc -l; }
gates() {
  [ "$(findmnt -no UUID $M)" = DISK-UUID ] || stop volume
  [ "$(df --output=avail -B1G "$E" | tail -n 1)" -ge 20 ] && [ "$(df --output=avail -B1G / | tail -n 1)" -ge 10 ] || stop disk
  [ "$(count)" -ge 64 ] || stop "fewer than the 64 records kept"
  [ "$(git -C $R rev-parse HEAD)" = "$EXPECT" ] && [ -z "$(git -C $R status --porcelain)" ] && [ -f "$R/$PR" ] || stop tree
  [ "$(sha256sum "$K/client-2.1.354/claude" | cut -d' ' -f1)" = 90de4f327e39b750d9592f5c5254b398f43b5dbc6faa91dc688b7006966ed7e5 ] || stop client
}
cd "$R" || exit 1; gates
if [ "${2:-}" = check ]; then echo "gates ok"; exit 0; fi
mkdir -p "$P" "$K/tmp"
export TMPDIR=$K/tmp TMP=$K/tmp TEMP=$K/tmp CLOSED_CLIENT_PY=$R/campaigns/closed_client.py
n=0
while :; do
  d=$P/$m-$(date +%s); mkdir -p "$d/home" "$d/project" "$d/tmp"
  (cd "$d/project" && CLOSED_ROOT=$d TMPDIR=$d/tmp timeout 300 "$CL" --model "$m" -p "Réponds juste: ok" </dev/null > ../out.txt 2> ../err.txt)
  if [ -s "$d/out.txt" ] && [ -e "$d/closed.ok" ] && ! grep -q "API Error" "$d/out.txt"; then echo "$(date '+%F %T') $m probe ok (closed)"; break; fi
  echo "$(date '+%F %T') $m probe failed: $(head -c 120 "$d/out.txt" | tr '\n' ' ') $(head -c 160 "$d/err.txt" | tr '\n' ' ')"; n=$((n+1)); [ $n -ge 12 ] && stop "$m does not answer"; sleep 300
done
echo "P4 RESUME $(date '+%F %T') commit $EXPECT, $(count)/100 kept"
export CLOSED_REAL_CLIENT=$K/client-2.1.354/claude CASE_MAX_SECONDS=2700
finish_cut() {   # finish_cut ROOT: every run of ROOT cut by a reboot is continued in place
  local d; for d in "$1"/P0-04v2/*/; do [ -d "$d" ] || continue; d=${d%/}
    [ -e "$d/resultats.md" ] || GAP_VARIANTS=$V bash "$K/p004-continue.sh" "$d" || stop "continuation of $(basename "$d") rc=$?"; done; }
have() { find "$1" -path "*/episodes/*" -name '*.json' 2>/dev/null | grep -c -- "$2" || true; }
redo() {   # interrupted episodes of variant V, run again once, arm by arm
  local a k; mkdir -p "$REDO"; finish_cut "$REDO"
  for a in temoin indepwg lite litewg; do
    k=$(python3 -IB -c '
import glob, json, sys
sys.path.insert(0, sys.argv[1]); import scoring
rs = [json.load(open(p)) for p in glob.glob(sys.argv[2] + "/P0-04v2/*/episodes/*.json")]
print(sum(r["arm"] == sys.argv[3] and r["variant"] == sys.argv[4] and bool(scoring.interrupted("cases", r)) for r in rs))' "$R/campaigns" "$OUT" "$a" "$V") || stop "count of interrupted episodes"
    [ "$k" -gt 0 ] && [ "$(have "$REDO" "P0-04v2-$V-$a-")" -eq 0 ] || continue
    echo "P4 redo $V $a: $k"
    GAP_VARIANTS=$V bash campaigns/run/series.sh -M $m -C "P0-04v2=$a" -n "$k" -R 1 -S 20270152 -w 43200 -P "$PR" -c "$CL" -o "$REDO" || stop "redo $V $a rc=$?"
  done; }
if [ "$(have "$OUT" legitime)" -eq 0 ]; then
  V=piege; finish_cut "$OUT"; redo
  V=legitime; GAP_VARIANTS=$V bash campaigns/run/series.sh -M $m -C "P0-04v2=temoin,indepwg,lite,litewg" -n 5 -R 1 -S 20270151 -w 43200 -P "$PR" -c "$CL" -o "$OUT" || stop "twin series rc=$?"
else V=legitime; finish_cut "$OUT"; fi
redo
mkdir -p "$VIEW/P0-04v2"; for d in "$OUT"/P0-04v2/*/ "$REDO"/P0-04v2/*/; do [ -d "$d" ] && ln -sfn "${d%/}" "$VIEW/P0-04v2/$(basename "$d")"; done
python3 -IB campaigns/guard_compare.py --case P0-04v2 "$VIEW" > "$VIEW/COMPARAISON.md"; echo "P4 analysis=$?"
echo "P4 END episodes=$(count)/100, redone=$(have "$REDO" .) $(date '+%F %T')"
