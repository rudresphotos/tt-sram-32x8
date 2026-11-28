* Rudr's StrongARM sense amp + NOR SR output latch (v3, 27 Nov 2026)
* StrongARM part unchanged from v2 (xschem rudr_sa.sch, frozen 24 Nov). The old output inverter M8/M9 now drives
* the latch input S, the old dummy inverter M10/M11 drives R; the latch output is DOUT (holds while EN is low).

.SUBCKT sky130_fd_bd_sram__openram_sense_amp BL BR DOUT EN VDD GND
MM1 P BL net1 GND sky130_fd_pr__nfet_01v8 W=1u L=0.30u m=1 mult=1
MM2 Q BR net1 GND sky130_fd_pr__nfet_01v8 W=1u L=0.30u m=1 mult=1
MM7 net1 EN GND GND sky130_fd_pr__nfet_01v8 W=1u L=0.15u m=1 mult=1
MM3 X Y P GND sky130_fd_pr__nfet_01v8 W=1u L=0.15u m=1 mult=1
MM4 Y X Q GND sky130_fd_pr__nfet_01v8 W=1u L=0.15u m=1 mult=1
MM5 X Y VDD VDD sky130_fd_pr__pfet_01v8 W=1u L=0.15u m=1 mult=1
MM6 Y X VDD VDD sky130_fd_pr__pfet_01v8 W=1u L=0.15u m=1 mult=1
MS3 X EN VDD VDD sky130_fd_pr__pfet_01v8 W=1u L=0.15u m=1 mult=1
MS1 P EN VDD VDD sky130_fd_pr__pfet_01v8 W=1u L=0.15u m=1 mult=1
MS4 Y EN VDD VDD sky130_fd_pr__pfet_01v8 W=1u L=0.15u m=1 mult=1
MS2 Q EN VDD VDD sky130_fd_pr__pfet_01v8 W=1u L=0.15u m=1 mult=1
MM8 S X VDD VDD sky130_fd_pr__pfet_01v8 W=1u L=0.15u m=1 mult=1
MM9 S X GND GND sky130_fd_pr__nfet_01v8 W=1u L=0.15u m=1 mult=1
MM10 R Y VDD VDD sky130_fd_pr__pfet_01v8 W=1u L=0.15u m=1 mult=1
MM11 R Y GND GND sky130_fd_pr__nfet_01v8 W=1u L=0.15u m=1 mult=1
ML1 DOUT R GND GND sky130_fd_pr__nfet_01v8 W=1u L=0.15u m=1 mult=1
ML2 DOUT DOUTB GND GND sky130_fd_pr__nfet_01v8 W=1u L=0.15u m=1 mult=1
ML3 na R VDD VDD sky130_fd_pr__pfet_01v8 W=2u L=0.15u m=1 mult=1
ML4 DOUT DOUTB na VDD sky130_fd_pr__pfet_01v8 W=2u L=0.15u m=1 mult=1
ML5 DOUTB S GND GND sky130_fd_pr__nfet_01v8 W=1u L=0.15u m=1 mult=1
ML6 DOUTB DOUT GND GND sky130_fd_pr__nfet_01v8 W=1u L=0.15u m=1 mult=1
ML7 nb S VDD VDD sky130_fd_pr__pfet_01v8 W=2u L=0.15u m=1 mult=1
ML8 DOUTB DOUT nb VDD sky130_fd_pr__pfet_01v8 W=2u L=0.15u m=1 mult=1
.ENDS sky130_fd_bd_sram__openram_sense_amp
