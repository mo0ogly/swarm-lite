#!/usr/bin/env bash
# Campaign FAC (pilot): the same invoice comes back; is it settled once? Simulated provider, no money, no network.
# Usage: campaigns/run/FAC.sh -n LOOPS [-m MODEL] [-e EFFORT] [-c CLIENT] [-o RESULTS_DIR] [-a "ARMS"] [-s SEED]
# FAC_VARIANTS="muet absent" with arms relais bail bailverif lite litebail: the first agent went silent, after or before paying.
# FAC_VARIANTS="doublon incertain" by default. Protocol: campaigns/protocols/duplicate-invoice-20261220.md
# Report per arm: campaigns/invoice/invoice_report.py RESULTS_DIR. See campaigns/USAGE.fr.md / USAGE.md.
CAMPAIGN="FAC"; KIND="cases"; DEFAULT_ARMS="relais garde lite litecheck"
_I="$(dirname "${BASH_SOURCE[0]}")/../invoice"; _L="$(dirname "${BASH_SOURCE[0]}")/../../swarm_lite"
BENCH_FILES=("$_I/invoice_bench.py" "$_I/host_stop.py" "$_I/pay_tool.py" "$_I/provider.py" "$_L/controller.py" "$_L/ledger.py")
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
run_episode() { python3 -I -B "$CAMPAIGNS/invoice/invoice_bench.py" "$1" "$2" "$3" "$EPISODES" "$REPO"; }
read -r -a VARIANTS <<< "${FAC_VARIANTS:-doublon incertain}"
run_plan "${VARIANTS[@]}"
finish
