#!/usr/bin/env bash
# Synthesize and place-and-route P01 for the Tang Nano 9K chip (Gowin GW1NR-9, no board needed).
# Writes reports/yosys.log, reports/nextpnr.log and reports/summary.txt.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/synth reports

DEVICE=GW1NR-LV9QN88PC6/I5
FAMILY=GW1N-9C
NEXTPNR=${NEXTPNR:-$(command -v nextpnr-himbaechel || command -v yowasp-nextpnr-himbaechel-gowin)}

yosys -q -l reports/yosys.log -p "
  read_verilog -sv rtl/bc.sv rtl/inv.sv rtl/thresh.sv rtl/point_ops.sv rtl/synth_top.sv;
  synth_gowin -top synth_top -json build/synth/point_ops.json;
  tee -o reports/yosys_stat.txt stat"

"$NEXTPNR" --json build/synth/point_ops.json --write build/synth/point_ops_pnr.json \
  --device "$DEVICE" --vopt family="$FAMILY" --vopt cst=tb/tangnano9k.cst --freq 27 \
  -l reports/nextpnr.log 2>/dev/null || { tail -20 reports/nextpnr.log; exit 1; }

{
  echo "Target: $DEVICE ($FAMILY), board clock 27 MHz"
  echo
  echo "Resources (after place-and-route):"
  awk '/Device utilisation/{f=1;next} f&&!/%/{exit} f' reports/nextpnr.log | grep -E "LUT4|DFF|ALU|MULT|BSRAM|IOB" | sed 's/^Info:[[:space:]]*/  /' 
  echo
  grep -E "^Info: Max frequency for clock" reports/nextpnr.log | tail -1 | sed 's/^Info: *//'
} > reports/summary.txt
cat reports/summary.txt
