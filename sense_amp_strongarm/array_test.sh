# 4 copies side by side, every second one mirrored (as OpenRAM's sense_amp_array places them), Magic DRC.
set -e
# Machine setup (override with environment variables):
#   OPENRAM_DIR  OpenRAM checkout whose sky130A PDK (magicrc, netgen setup) is used, read only (default ~/OpenRAM)
#   NIXRUN       wrapper that runs magic/netgen inside OpenRAM's Nix environment (default ~/sram_work/nixrun)
cd "$(dirname "$0")/work"
C=sky130_fd_bd_sram__openram_sense_amp
RC=${OPENRAM_DIR:-$HOME/OpenRAM}/sky130A/libs.tech/magic/sky130A.magicrc
cat > sa_array_test.mag <<MAG
magic
tech sky130A
magscale 1 2
timestamp 1795700000
use $C a0
transform 1 0 0 0 1 0
box 0 0 500 5387
use $C a1
transform -1 0 1000 0 1 0
box 0 0 500 5387
use $C a2
transform 1 0 1000 0 1 0
box 0 0 500 5387
use $C a3
transform -1 0 2000 0 1 0
box 0 0 500 5387
<< end >>
MAG
cat > arr.tcl <<TCL
load sa_array_test
select top cell
expand
drc style drc(full)
drc check
drc catchup
puts "RESULT array_drc [drc list count total]"
foreach {why boxes} [drc listall why] { puts "RESULT rule [llength \$boxes] x \$why"; foreach b [lrange \$boxes 0 3] { puts "RESULT   at [expr {[lindex \$b 0]*0.005}] [expr {[lindex \$b 1]*0.005}] [expr {[lindex \$b 2]*0.005}] [expr {[lindex \$b 3]*0.005}]" } }
quit -noprompt
TCL
${NIXRUN:-$HOME/sram_work/nixrun} magic -dnull -noconsole -rcfile $RC arr.tcl 2>&1 | grep RESULT
