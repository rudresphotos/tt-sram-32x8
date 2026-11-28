# Custom StrongARM sense amp (v3, with SR output latch)

The tile's SRAM macro uses a custom StrongARM sense amp with an SR output latch in place of OpenRAM's stock
`sky130_fd_bd_sram__openram_sense_amp`. The cell keeps the stock cell's name and pin interface, so OpenRAM places it
like the stock cell; no module, macro or cell was renamed. Cell sources and scripts: `sense_amp_strongarm/`.

Every number below comes from an ngspice, Magic, Netgen, OpenRAM or OpenROAD run.

Custom sense amp: Rudr Bisht. The post-layout verification of the macro used Karthik Raj Palleboyina's PEX
extraction flow and ngspice testbench.

## Circuit

- **StrongARM:** input pair W=1 / L=0.30 um (gates BL, BR), tail NMOS on EN, NMOS and PMOS cross-coupled pairs, four
  reset PMOS (P, Q, X, Y precharged to VDD while EN is low), and an inverter on each of X and Y.
- **NOR SR latch on the output:** S = inv(X), R = inv(Y), DOUT = NOR(R, DOUTB), DOUTB = NOR(S, DOUT). Latch NMOS
  W=1, series PMOS W=2. During reset S = R = 0, so the latch holds.
- 23 devices (11 nfet, 12 pfet); all L=0.15 um except the input pair. Netlist:
  `sense_amp_strongarm/sky130_fd_bd_sram__openram_sense_amp.sp`.
- **Why the latch:** without it the output returned to 0 at every clock rise (EN falls about 0.81 ns after the
  clock rise, the amp resets, and DOUT fell 1.10 ns after the clock rise). OpenRAM's characterizer then rejected the macro (it checks
  the read value in the idle cycle after the read), and the tile pins (`uo_out` = `dout` directly) would show the data
  only during the clock-low half. With the latch, DOUT holds the last read value through idle and write cycles.

## Layout and size

- Cell 2.50 x 26.935 um (stock 2.50 x 12.78 um), same 2.50 um column pitch. BL/BR are full-height met1 at the stock
  x positions and DOUT is at the stock position; EN is at the top right (stock: top left), plus extra VDD/GND pins.
  The layout is script-generated (`gen_sa.py`).
- Macro `tt_sram_8x32_wpr1`: **147.895 x 189.9 um** (stock 147.895 x 180.99, +8.91 um). Same 30 pins and the same
  Verilog model; the pin positions moved, and the tile was placed and routed again on the new LEF. The TT pins and
  the tile Verilog are unchanged.
- **Fit:** the macro sits at (6.44, 8.16) in the 161.0 x 225.76 um 1x2 tile, so its top edge is at 198.06 um.
- `build/pdn/pdn_cfg.tcl`: the macro's top power-ring segments moved up with the taller macro (VPWR 188.16-189.9,
  VGND 184.68-186.42 um, macro-local). The two met4 stripe columns are still free of macro met4.

## Checks

| Level | Result |
|---|---|
| Cell | Magic DRC 0; Netgen LVS "Circuits match uniquely" (23 devices); PEX 23 devices, 89 caps |
| Macro | OpenRAM DRC 0, LVS match; independent Netgen LVS "Circuits match uniquely" |
| Tile (LibreLane 3.0.14) | Magic DRC 0, LVS 0, antenna 0, route DRC 0; gate-level test 64/64 reads |
| TT precheck (tt-support-tools 9d13ff3) | all checks pass, "Precheck passed" |

## Post-layout simulation (macro PEX, ngspice, 82.5 fF on every dout)

- **PVT, C-only PEX:** all 63 stock sign-off points (march, write-toggle, split_alias over tt/ss/ff/sf/fs,
  -40/25/100 C, 1.60/1.80/1.95 V): **63/63 pass, 0 bit failures** (stock 63/63). At the sample point the lowest 1 is
  VDD and the highest 0 is 0.000 V in every run.
- Smallest bitline split at sense enable, 21 split_alias runs: 1.258-1.561 V (stock 1.345-1.963 V). It is lower than
  with the stock amp because the stock amp also acted as a keeper on the high bitline; the StrongARM input is a gate.
- **Output hold** (6 corners: tt 1.8 V, ss 100 C 1.6 V, ss -40 C 1.6 V, ff -40 C 1.95 V, sf 1.6 V, fs 1.6 V): reads
  32/32, dout held through every idle cycle (56/56 bit-cycles) and write cycle (8/8).
- **R+C PEX:** 3/3 corners pass at 64/64: ss -40 C 1.6 V (smallest split 0.737 V), ss 100 C 1.6 V (0.596 V),
  ff -40 C 1.95 V (0.697 V). The stock macro fails the ss -40 C 1.6 V deck with 23 bit failures; that is an open,
  unexplained item of the stock macro, and the v3 pass does not explain it.
- **Glitch checks:** S and R are never both high (worst min(S,R) 0.104 V, cell PEX, 8 corners). No dout glitch at
  the reset edge (macro PEX, hold window starting at the clock edge, the 6 corners above).

## Timing model and STA

The .libs come from OpenRAM's characterizer on the macro's schematic netlist (ngspice), at TT / SS / FF:

| Corner | min period, stock -> v3 | clk -> dout, stock -> v3 |
|---|---|---|
| TT 1.8 V 25 C | 4.219 -> 4.844 ns (+15 %) | 1.273-2.078 -> 1.940-2.182 ns |
| SS 1.6 V 100 C | 7.812 -> 9.062 ns (+16 %) | 2.126-3.880 -> 3.745-4.087 ns |
| FF 1.95 V -40 C | 2.578 -> 3.125 ns (+21 %) | 0.752-1.283 -> 1.197-1.378 ns |

Setup/hold of the inputs are identical to stock. STA (9 corners): 0 setup and 0 hold violations, worst setup slack
+7.243 ns, worst hold +7.559 ns at the 40 ns clock. Details and the note on the setup slack (it is an extrapolation
effect, not a speed-up): `docs/timing_signoff.md`, section 0.

## Cell-level input threshold

From a held 1, with stiff bitline sources, a BL-low input of 10 mV still reads 1 at all 8 corners; every input of
100 mV and above reads correctly. So the threshold in that direction is between 10 and 100 mV (the stock amp's
bench minimum was 100-150 mV). The macro gives the amp at least 0.596 V (R+C) and 1.258 V (C-only), so this has no
effect on this chip.

## Open items

- Residual 5-10 mV built-in offset toward reading 1 (the EN contact sits on one side of the cell).
- The real 1 -> 0 flip threshold with capacitive bitlines and under mismatch is not measured (only known to be
  between 10 and 100 mV on the stiff-source bench). Cell Monte Carlo is 30 samples at tt and ff -40 C only, from a
  DC start (ff -40 C: 2/30 wrong at 50 mV); there is no macro-level Monte Carlo.
- No wordline-glitch runs; R+C at 3 corners only; the reset-edge (hold from the clock edge) check covers the 6 hold
  corners only.
- The .libs are from the schematic netlist; the latch is about 15 % slower on the extracted cell, so the .lib
  clk -> dout is probably a little optimistic (more than 7 ns of setup slack remains).
- Min period is 15-21 % longer than stock (latch delay); the tile runs at 40 ns.
- The post-layout testbench and the cell bench are not in this repository.
- Never fabricated.

## Files (`sense_amp_strongarm/`)

| File | What |
|---|---|
| `sky130_fd_bd_sram__openram_sense_amp.{gds,mag,sp}` | the cell as installed in OpenRAM (layout, Magic view, netlist) |
| `sky130_fd_bd_sram__openram_sense_amp_pex.spice` | extracted cell (C + coupling C) |
| `openram_lib/{lvs_lib,klayout_lvs_lib,calibre_lvs_lib}/` | OpenRAM's three LVS netlist formats of the same devices |
| `gen_sa.py` | writes the .mag (`python3 gen_sa.py <cell name> [WP]`, WP = latch PMOS width, default 2.0) |
| `check_cell.sh` | gen_sa.py + Magic DRC + extraction + Netgen LVS, in `work/` |
| `pex_cell.sh` | C + coupling C extraction of the cell |
| `array_test.sh` | Magic DRC of 4 cells side by side, every second one mirrored |
| `finish_gds.py` | adds the 235/4 boundary and moves the pin texts to 68/5 (KLayout Python) |
| `lvs_variants.py` | writes the `openram_lib/` netlists from the .sp |
| `install_into_openram.sh` | installs the cell into a copy of OpenRAM (refuses `~/OpenRAM` unless FORCE=1) |

Rebuild path: `install_into_openram.sh <OpenRAM copy>`, then `OPENRAM_DIR=<that copy> flow/build_macro.sh <tag>`,
then `SKIP_MACRO=1 flow/build.sh <tag>` for the tile.
