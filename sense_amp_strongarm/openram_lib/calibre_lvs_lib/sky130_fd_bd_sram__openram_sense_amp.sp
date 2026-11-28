* Rudr's StrongARM sense amp + NOR SR output latch (v3, 27 Nov 2026)
* StrongARM part unchanged from v2 (xschem rudr_sa.sch, frozen 24 Nov). The old output inverter M8/M9 now drives
* the latch input S, the old dummy inverter M10/M11 drives R; the latch output is DOUT (holds while EN is low).

.SUBCKT sky130_fd_bd_sram__openram_sense_amp BL BR DOUT EN VDD GND
MM1 P BL net1 GND nshort W=1 L=0.30 m=1 mult=1
MM2 Q BR net1 GND nshort W=1 L=0.30 m=1 mult=1
MM7 net1 EN GND GND nshort W=1 L=0.15 m=1 mult=1
MM3 X Y P GND nshort W=1 L=0.15 m=1 mult=1
MM4 Y X Q GND nshort W=1 L=0.15 m=1 mult=1
MM5 X Y VDD VDD pshort W=1 L=0.15 m=1 mult=1
MM6 Y X VDD VDD pshort W=1 L=0.15 m=1 mult=1
MS3 X EN VDD VDD pshort W=1 L=0.15 m=1 mult=1
MS1 P EN VDD VDD pshort W=1 L=0.15 m=1 mult=1
MS4 Y EN VDD VDD pshort W=1 L=0.15 m=1 mult=1
MS2 Q EN VDD VDD pshort W=1 L=0.15 m=1 mult=1
MM8 S X VDD VDD pshort W=1 L=0.15 m=1 mult=1
MM9 S X GND GND nshort W=1 L=0.15 m=1 mult=1
MM10 R Y VDD VDD pshort W=1 L=0.15 m=1 mult=1
MM11 R Y GND GND nshort W=1 L=0.15 m=1 mult=1
ML1 DOUT R GND GND nshort W=1 L=0.15 m=1 mult=1
ML2 DOUT DOUTB GND GND nshort W=1 L=0.15 m=1 mult=1
ML3 na R VDD VDD pshort W=2 L=0.15 m=1 mult=1
ML4 DOUT DOUTB na VDD pshort W=2 L=0.15 m=1 mult=1
ML5 DOUTB S GND GND nshort W=1 L=0.15 m=1 mult=1
ML6 DOUTB DOUT GND GND nshort W=1 L=0.15 m=1 mult=1
ML7 nb S VDD VDD pshort W=2 L=0.15 m=1 mult=1
ML8 DOUTB DOUT nb VDD pshort W=2 L=0.15 m=1 mult=1
.ENDS sky130_fd_bd_sram__openram_sense_amp
