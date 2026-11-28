# Parasitic (C + coupling C) extraction of the custom SA cell for the bench, ngspice units fixed like prep_netlist.sh
set -e
# Machine setup (override with environment variables):
#   OPENRAM_DIR  OpenRAM checkout whose sky130A PDK (magicrc, netgen setup) is used, read only (default ~/OpenRAM)
#   NIXRUN       wrapper that runs magic/netgen inside OpenRAM's Nix environment (default ~/sram_work/nixrun)
cd "$(dirname "$0")/work"
C=sky130_fd_bd_sram__openram_sense_amp
RC=${OPENRAM_DIR:-$HOME/OpenRAM}/sky130A/libs.tech/magic/sky130A.magicrc
cat > pex.tcl <<TCL
load $C
select top cell
extract do capacitance
extract do coupling
extract no resistance
extract all
ext2spice format ngspice
ext2spice cthresh 0
ext2spice scale off
ext2spice subcircuit top on
ext2spice -o ${C}_pex_raw.spice
quit -noprompt
TCL
${NIXRUN:-$HOME/sram_work/nixrun} magic -dnull -noconsole -rcfile $RC pex.tcl > pex.log 2>&1
sed -E -e 's/\b(w|l|W|L|pd|ps)=([0-9.eE+-]+)u\b/\1=\2/g' -e 's/\b(ad|as)=([0-9.eE+-]+)p\b/\1=\2/g' ${C}_pex_raw.spice > ../${C}_pex.spice
echo "devices: $(grep -c '^X' ../${C}_pex.spice)  caps: $(grep -c '^C' ../${C}_pex.spice)"
grep -i "^.subckt" ../${C}_pex.spice
grep "^X" ../${C}_pex.spice | head -3
