* Rudr's StrongARM sense amp + NOR SR output latch (v3, 27 Nov 2026)
* StrongARM part unchanged from v2 (xschem rudr_sa.sch, frozen 24 Nov). The old output inverter M8/M9 now drives
* the latch input S, the old dummy inverter M10/M11 drives R; the latch output is DOUT (holds while EN is low).
.SUBCKT sky130_fd_bd_sram__openram_sense_amp BL BR DOUT EN VDD GND
XM1 P BL net1 GND sky130_fd_pr__nfet_01v8 W=1 L=0.30
XM2 Q BR net1 GND sky130_fd_pr__nfet_01v8 W=1 L=0.30
XM7 net1 EN GND GND sky130_fd_pr__nfet_01v8 W=1 L=0.15
XM3 X Y P GND sky130_fd_pr__nfet_01v8 W=1 L=0.15
XM4 Y X Q GND sky130_fd_pr__nfet_01v8 W=1 L=0.15
XM5 X Y VDD VDD sky130_fd_pr__pfet_01v8 W=1 L=0.15
XM6 Y X VDD VDD sky130_fd_pr__pfet_01v8 W=1 L=0.15
XS3 X EN VDD VDD sky130_fd_pr__pfet_01v8 W=1 L=0.15
XS1 P EN VDD VDD sky130_fd_pr__pfet_01v8 W=1 L=0.15
XS4 Y EN VDD VDD sky130_fd_pr__pfet_01v8 W=1 L=0.15
XS2 Q EN VDD VDD sky130_fd_pr__pfet_01v8 W=1 L=0.15
XM8 S X VDD VDD sky130_fd_pr__pfet_01v8 W=1 L=0.15
XM9 S X GND GND sky130_fd_pr__nfet_01v8 W=1 L=0.15
XM10 R Y VDD VDD sky130_fd_pr__pfet_01v8 W=1 L=0.15
XM11 R Y GND GND sky130_fd_pr__nfet_01v8 W=1 L=0.15
XL1 DOUT R GND GND sky130_fd_pr__nfet_01v8 W=1 L=0.15
XL2 DOUT DOUTB GND GND sky130_fd_pr__nfet_01v8 W=1 L=0.15
XL3 na R VDD VDD sky130_fd_pr__pfet_01v8 W=2 L=0.15
XL4 DOUT DOUTB na VDD sky130_fd_pr__pfet_01v8 W=2 L=0.15
XL5 DOUTB S GND GND sky130_fd_pr__nfet_01v8 W=1 L=0.15
XL6 DOUTB DOUT GND GND sky130_fd_pr__nfet_01v8 W=1 L=0.15
XL7 nb S VDD VDD sky130_fd_pr__pfet_01v8 W=2 L=0.15
XL8 DOUTB DOUT nb VDD sky130_fd_pr__pfet_01v8 W=2 L=0.15
.ENDS sky130_fd_bd_sram__openram_sense_amp
