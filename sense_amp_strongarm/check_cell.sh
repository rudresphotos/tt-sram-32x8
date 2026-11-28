#!/bin/bash
# Build + check the custom SA cell: generate .mag, Magic DRC (full) with error boxes, extract, GDS, Netgen LVS.
set -e
# Machine setup (override with environment variables):
#   OPENRAM_DIR  OpenRAM checkout whose sky130A PDK (magicrc, netgen setup) is used, read only (default ~/OpenRAM)
#   NIXRUN       wrapper that runs magic/netgen inside OpenRAM's Nix environment (default ~/sram_work/nixrun)
#   TT_PDK_DIR   PDK tree searched if OPENRAM_DIR has no sky130A (default ~/tt_pdk)
D="$(cd "$(dirname "$0")" && pwd)"; cd "$D"
C=sky130_fd_bd_sram__openram_sense_amp
PDKD=${OPENRAM_DIR:-$HOME/OpenRAM}/sky130A
RC=$PDKD/libs.tech/magic/sky130A.magicrc
[ -f "$RC" ] || RC=$(find ${TT_PDK_DIR:-$HOME/tt_pdk} -name sky130A.magicrc | head -1)
mkdir -p work && cd work
python3 ../gen_sa.py $C > gen.log && cat gen.log
cat > drc.tcl <<TCL
load $C
select top cell
drc style drc(full)
drc check
drc catchup
set n [drc list count total]
puts "RESULT drc_count \$n"
foreach {why boxes} [drc listall why] {
  puts "RESULT rule [llength \$boxes] x \$why"
  foreach b [lrange \$boxes 0 5] { puts "RESULT   at [format {%.3f %.3f %.3f %.3f} [expr {[lindex \$b 0]*0.005}] [expr {[lindex \$b 1]*0.005}] [expr {[lindex \$b 2]*0.005}] [expr {[lindex \$b 3]*0.005}]]" }
}
extract do local
extract no capacitance
extract all
ext2spice lvs
ext2spice -o ${C}_lvs.spice
gds write ${C}_raw.gds
quit -noprompt
TCL
${NIXRUN:-$HOME/sram_work/nixrun} magic -dnull -noconsole -rcfile $RC drc.tcl > magic.log 2>&1 || true
grep -E "RESULT|rror" magic.log | grep -v "^Error while reading" | head -80
echo "--- extracted devices:"; grep -c "^X\|^M" ${C}_lvs.spice || true
SETUP=$PDKD/libs.tech/netgen/sky130A_setup.tcl
[ -f "$SETUP" ] || SETUP=$(find ${TT_PDK_DIR:-$HOME/tt_pdk} -name sky130A_setup.tcl | head -1)
${NIXRUN:-$HOME/sram_work/nixrun} netgen -batch lvs "${C}_lvs.spice $C" "../$C.sp $C" $SETUP lvs.out > netgen.log 2>&1 || true
grep -E "Circuits match|do not match|Netlists match|mismatch|Final result" lvs.out | head -10
