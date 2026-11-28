#!/bin/bash
# Install the custom StrongARM sense amp into an OpenRAM checkout, in place of the stock
# sky130_fd_bd_sram__openram_sense_amp (gds_lib, sp_lib, mag_lib and the three LVS netlists).
#
# usage: sense_amp_strongarm/install_into_openram.sh <OPENRAM_DIR>
#        then: OPENRAM_DIR=<same dir> flow/build_macro.sh <tag>
#
# Refuses ~/OpenRAM unless FORCE=1: the main flow uses ~/OpenRAM, and a later main-branch build would silently
# pick up the custom cell. Use a copy (e.g. cp -a ~/OpenRAM ~/openram_sandbox). The stock files are saved once
# to <OPENRAM_DIR>/stock_sense_amp_backup/ so `restore` can put them back.
set -euo pipefail
OR="$(cd "${1:?usage: $0 <OPENRAM_DIR> [restore]}" && pwd)"
MODE="${2:-install}"
D="$(cd "$(dirname "$0")" && pwd)"
C=sky130_fd_bd_sram__openram_sense_amp
T="$OR/technology/sky130"
[ -d "$T/gds_lib" ] || { echo "no $T/gds_lib (run the OpenRAM setup first)"; exit 1; }
if [ "$OR" = "$(cd ~/OpenRAM 2>/dev/null && pwd)" ] && [ "${FORCE:-0}" != 1 ]; then
  echo "refusing to change ~/OpenRAM (main flow). Use a copy, or FORCE=1."; exit 1
fi
B="$OR/stock_sense_amp_backup"
if [ ! -d "$B" ]; then
  for f in "$T"/*/"$C".*; do mkdir -p "$B/$(basename "$(dirname "$f")")"; cp -p "$f" "$B/$(basename "$(dirname "$f")")/"; done
  echo "stock cell saved to $B"
fi
if [ "$MODE" = restore ]; then
  for d in "$B"/*; do cp -p "$d"/* "$T/$(basename "$d")/"; done; echo "stock sense amp restored"; exit 0
fi
cp "$D/$C.gds" "$T/gds_lib/$C.gds"
cp "$D/$C.sp"  "$T/sp_lib/$C.sp"
cp "$D/$C.sp"  "$T/sp_lib/$C.lvs.klayout.sp"
cp "$D/$C.mag" "$T/mag_lib/$C.mag"
for d in lvs_lib klayout_lvs_lib calibre_lvs_lib; do cp "$D/openram_lib/$d/$C.sp" "$T/$d/$C.sp"; done
echo "custom sense amp installed in $T (gds md5 $(md5sum "$T/gds_lib/$C.gds" | cut -c1-12))"
