![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg)

# SKY130 SRAM 32x8 (OpenRAM, custom StrongARM sense amp) for Tiny Tapeout

- [Read the documentation for project](docs/info.md)
- [Custom StrongARM sense amp: design and verification](docs/custom_sense_amp.md)

## What is Tiny Tapeout?

Tiny Tapeout is an educational project that aims to make it easier and cheaper than ever to get your digital designs manufactured on a real chip.

To learn more and get started, visit https://tinytapeout.com.

## Analog projects

For specifications and instructions, see the [analog specs page](https://tinytapeout.com/specs/analog/).

## Enable GitHub actions to build the results page

- [Enabling GitHub Pages](https://tinytapeout.com/faq/#my-github-action-is-failing-on-the-pages-part)

## Resources

- [FAQ](https://tinytapeout.com/faq/)
- [Digital design lessons](https://tinytapeout.com/digital_design/)
- [Learn how semiconductors work](https://tinytapeout.com/siliwiz/)
- [Join the community](https://tinytapeout.com/discord)

## What next?

- [Submit your design to the next shuttle](https://app.tinytapeout.com/).
- Edit [this README](README.md) and explain your design, how it works, and how to test it.
- Share your project on your social network of choice:
  - LinkedIn [#tinytapeout](https://www.linkedin.com/search/results/content/?keywords=%23tinytapeout) [@TinyTapeout](https://www.linkedin.com/company/100708654/)
  - Mastodon [#tinytapeout](https://chaos.social/tags/tinytapeout) [@matthewvenn](https://chaos.social/@matthewvenn)
  - X (formerly Twitter) [#tinytapeout](https://twitter.com/hashtag/tinytapeout) [@tinytapeout](https://twitter.com/tinytapeout)
  - Bluesky [@tinytapeout.com](https://bsky.app/profile/tinytapeout.com)

## How this layout was made

`gds/`, `lef/` and `verilog/` hold the finished tile. `build/` holds everything used to make it:

- `build/macro/`: the OpenRAM 32x8 SRAM (config `tt_sram_8x32_wpr1.py`, OpenRAM with `openram_dnwell_nwell5a.patch`),
  then `tools/fix_implants.py` (implant gap fill for the KLayout FEOL rules); macro LVS re-checked after the fix.
  The macro is built with the custom StrongARM sense amp (SR output latch) from `sense_amp_strongarm/` installed
  in place of OpenRAM's stock sense amp; it is 147.895 x 189.9 um (147.895 x 180.99 um with the stock sense amp).
  See `docs/custom_sense_amp.md`.
- `build/config.yaml`: LibreLane 3.0.14 run that places the SRAM in the 1x2 tile and routes it to the TT pins.
- `build/pdn/pdn_cfg.tcl`: power grid = two full-height met4 stripes (VGND, VPWR) that drop via3 onto the SRAM power ring
  (top ring segments at the height of the taller custom-sense-amp macro).
- `sense_amp_strongarm/`: the custom sense amp cell (GDS, Magic layout, netlists, extracted netlist) and its
  layout generator and check scripts.
- `build/openram_cells/`: fixed OpenRAM dummy cell `sky130_custom_dummy` (17 Nov 2026). The stock cell has two
  floating transistor gates and sits on every bitline through the replica wordline; one li1 rectangle ties those
  gates to ground. See `build/openram_cells/README.md`.

## Team

This is a joint project.

- **Karthik Raj Palleboyina** started the project and chose OpenRAM. He built the verified 16x8 OpenRAM baseline that this design
  grew from (repository [Alphyte161528/SRAM_Design](https://github.com/Alphyte161528/SRAM_Design), Nov 2026):
  - the toolchain setup (Nix, pinned OpenRAM, SKY130 PDK) and the OpenRAM generation flow, with a patch that lets
    OpenRAM finish without characterization;
  - layout (PEX) extraction with Magic;
  - the ngspice testbench (march, write-toggle and wordline-glitch tests at 7 corners) used for all the
    verification of this 32x8 macro;
  - the rules that made those simulations trustworthy: judge function on the extracted layout only (the schematic
    netlist has a false wordline race), and use a 0.1 ns time step (1 ns gave false failures at the sf corner).
  - his PEX extraction flow and ngspice testbench were also used for the post-layout verification of the macro
    with the custom StrongARM sense amp.
- **Rudr Bisht** took the 16x8 baseline to a submittable Tiny Tapeout chip:
  - sizing for the tile: an OpenRAM size sweep (32x8, 64x8, 128x8) against the Tiny Tapeout tile limits; chose 32x8
    (256 bits, 147.9 x 181.0 um with the stock sense amp), which fits a 1x2 digital tile;
  - layout fixes to pass the SKY130 rules: an OpenRAM deep-nwell patch for nwell.5a, and implant-spacing fixes for the
    KLayout FEOL rules (fill script plus manual implant bridges), with macro LVS re-checked (406 devices, match);
  - Tiny Tapeout integration: top module and pin map (address, write enable, chip select, data in/out), LibreLane
    3.0.14 hardening with DRC, LVS and antenna at 0, and a custom power grid of two full-height met4 stripes
    dropping via3 onto the SRAM power ring;
  - prechecks and test: all 15 local Tiny Tapeout prechecks and the official GitHub precheck pass; gate-level test
    through the TT pins passes 64/64;
  - bug diagnosis and fix: traced the ff -40 C and sf 25 C failures to the OpenRAM dummy cell, whose missing contacts
    left two transistor gates floating on every bitline; one li1 strap ties them to ground, and the fixed macro is
    DRC-clean, LVS-matched and passes all 7 corners;
  - PVT sign-off: 7 process corners x 3 supplies (1.60 / 1.80 / 1.95 V) with the output load from Aaryan's STA;
    63/63 runs pass (alias, write-toggle and a 512/512-bit march), worst-case bitline split 1.345 V;
  - sense-amp characterization: benchmarked the stock OpenRAM sense amp across corners and Monte Carlo mismatch
    (it leans towards reading 0 and needs a 100-150 mV split);
  - custom StrongARM sense amp with an SR output latch, used in the chip in place of OpenRAM's stock sense amp:
    schematic, corner and Monte Carlo bench, input-pair and latch sizing, script-generated layout at the bitcell
    pitch (DRC 0, LVS match), macro and tile rebuilt (TT precheck passes), and post-layout sign-off: 63/63 PVT
    runs, 3/3 R+C corners, output-hold and glitch checks, .lib and STA (`docs/custom_sense_amp.md`).
- **Aaryan Sharma** made the build reproducible and signed off the timing:
  - a one-command CI flow (`make tile`) that regenerates the macro from the OpenRAM config, rebuilds the tile with
    LibreLane, and compares it with the committed GDS;
  - an ngspice-characterized Liberty (.lib) model of the macro at TT / SS / FF;
  - sign-off STA with OpenSTA on the real macro timing (not black-boxed): timing met at all 9 corners, worst setup
    slack +6.9 ns (see `docs/timing_signoff.md`).

## Guidance

This project was done at the Department of Electrical and Electronics Engineering, BITS Pilani, Pilani Campus,
under the guidance of **[Dr. Govind Prasad](https://www.bits-pilani.ac.in/?p=3069061)**. His research covers analog
and digital VLSI design, radiation-hardened memory circuits (SRAM, DRAM and MRAM) for space, in-memory computing,
and IC tape-out and silicon testing.

## Credits

- SRAM generated with [OpenRAM](https://github.com/VLSIDA/OpenRAM) (BSD-3-Clause), SKY130 cells from the
  SkyWater PDK and `sky130_fd_bd_sram` (Apache-2.0).
- OpenRAM baseline flow, PEX extraction and verification testbench (also used for the custom sense amp): Karthik Raj Palleboyina
  ([Alphyte161528/SRAM_Design](https://github.com/Alphyte161528/SRAM_Design)).
- Tile integration, power grid, layout fixes, dummy-cell fix, custom StrongARM sense amp and PVT verification for
  Tiny Tapeout: Rudr Bisht.
- Reproducible CI build, macro .lib characterization and timing sign-off: Aaryan Sharma.
