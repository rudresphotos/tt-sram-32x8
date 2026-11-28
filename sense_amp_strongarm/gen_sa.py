#!/usr/bin/env python3
"""
Generate the Magic layout of Rudr's StrongARM sense amp (15 devices, schematic frozen 24 Nov 2026)
as a drop-in replacement for OpenRAM's sky130_fd_bd_sram__openram_sense_amp.

Every number is in um; Magic internal units are 5 nm (magscale 1 2), so all coordinates are multiples of
0.005 um.

Interface kept identical to the stock cell (KLayout on the stock GDS, 27 Nov):
  width 2.50 um (column pitch, neighbours mirrored), BL met1 x 0.98-1.15 and BR met1 x 1.36-1.50 full height,
  DOUT met1 pin x 0.52-0.75 y 0-0.75 (bottom), EN / VDD / GND met1 pins (OpenRAM puts a via stack + met3 rail
  on each pin centre), boundary layer 235/4 added afterwards (OpenRAM sizes the cell from it).
Floorplan (top -> bottom), Rudr's 24 Nov floorplan with his 2.03 um widest row:
  R1 M7 tail | R2 M1/M2 input pair (L 0.30) | R3 M3/M4 | nwell: R4 M5/M6 | R5 S1/S2 | R6 S3/S4 | R7 M8/M10 | R8 M9/M11
"""
import sys

# v3 (27 Nov): NOR SR latch on the output, so DOUT holds the read value while EN is low (v2 returned to 0).
# The v2 StrongARM + inverters (everything from R8 up) are unchanged and moved up by DY; the latch is in the
# new bottom part (section LATCH). WP = width of the latch PMOS (2 in series per NOR).
WP = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
WCELL = 2.50
OFF = 0.0            # y offset applied by R()/label(): DY while drawing the v2 part, 0 for the latch

shapes = {}          # magic type -> list of (x1,y1,x2,y2) in um
labels = []          # (type, x1,y1,x2,y2, text, port)

def R(t, x1, y1, x2, y2):
    if x2 < x1: x1, x2 = x2, x1
    if y2 < y1: y1, y2 = y2, y1
    y1, y2 = round(y1 + OFF, 4), round(y2 + OFF, 4)
    shapes.setdefault(t, []).append((x1, y1, x2, y2))

def U(v):
    u = round(v * 200)
    assert abs(u - v * 200) < 1e-6, f"off-grid coordinate {v}"
    return u

# ---------------------------------------------------------------- primitives
def diff_contact(xc, yb, kind, mcon=False, w=1.0):
    """0.17-wide diffusion contact strip on a W=w device whose diffusion starts at yb (inset 0.06 in y)."""
    t = "ndiffc" if kind == "n" else "pdiffc"
    R(t, xc - 0.085, yb + 0.06, xc + 0.085, yb + w - 0.06)
    R("locali", xc - 0.085, yb - 0.02, xc + 0.085, yb + w + 0.02)      # li 0.08 beyond licon in y
    if mcon:
        R("viali", xc - 0.085, yb + 0.06, xc + 0.085, yb + w - 0.06)
        R("metal1", xc - 0.115, yb + 0.00, xc + 0.115, yb + w)         # 0.03 in x, 0.06 in y

def polycont(xc, yc, li_dir="y"):
    """Poly contact 0.17 square at (xc,yc): poly pad 0.05 in x / 0.08 in y, li 0.08 beyond in li_dir."""
    R("polycont", xc - 0.085, yc - 0.085, xc + 0.085, yc + 0.085)
    R("poly", xc - 0.135, yc - 0.165, xc + 0.135, yc + 0.165)
    if li_dir == "y":
        R("locali", xc - 0.085, yc - 0.165, xc + 0.085, yc + 0.165)
    else:
        R("locali", xc - 0.165, yc - 0.085, xc + 0.165, yc + 0.085)

def mcon_pad(xc, yc, m1=True):
    R("viali", xc - 0.085, yc - 0.085, xc + 0.085, yc + 0.085)
    if m1:
        R("metal1", xc - 0.13, yc - 0.16, xc + 0.13, yc + 0.16)         # 0.26 x 0.32 (also a via1 landing)

def via1(xc, yc):
    R("via1", xc - 0.13, yc - 0.13, xc + 0.13, yc + 0.13)              # Magic via1 = cut + 0.055 surround
    R("metal1", xc - 0.13, yc - 0.16, xc + 0.13, yc + 0.16)
    R("metal2", xc - 0.13, yc - 0.16, xc + 0.13, yc + 0.16)

def label(t, x, y, text, port, w=0.0, h=0.0):
    y = y + OFF
    labels.append((t, x - w / 2, y - h / 2, x + w / 2, y + h / 2, text, port))

# x positions (um) of a W=1, L=0.15 pair: left diff 0.385-1.115, right diff 1.385-2.115 (gap 0.27)
XO_L, GL, XI_L = 0.53, (0.675, 0.825), 0.97
XI_R, GR, XO_R = 1.53, (1.675, 1.825), 1.97

def pair_row(yb, kind, mcon_outer=(False, False), w=1.0):
    t = "ndiff" if kind == "n" else "pdiff"
    R(t, 0.385, yb, 1.115, yb + w)
    R(t, 1.385, yb, 2.115, yb + w)
    diff_contact(XO_L, yb, kind, mcon_outer[0], w)
    diff_contact(XI_L, yb, kind, False, w)
    diff_contact(XI_R, yb, kind, False, w)
    diff_contact(XO_R, yb, kind, mcon_outer[1], w)

def inner_strap(yb, w=1.0):
    R("locali", 0.885, yb - 0.02, 1.615, yb + w + 0.02)

def gate(x1, x2, ylo, yhi):
    R("poly", x1, ylo, x2, yhi)

# ================================================================ LATCH (v3, drawn at OFF = 0)
# Inputs: S = M8/M9 output (old DOUT, left met1 lane), R = M10/M11 output (old BDOUT, right lane); both 0 in reset.
# Left NOR:  QL = NOR(S, QR)    Right NOR: QR = NOR(R, QL)    DOUT = QR  (read 1: X low -> S = 1 -> QL 0 -> QR 1)
# Rows, bottom -> top:
#   N2  [QL | QR | GND]  [GND | QL | QR]   nmos, gate columns shared with P2
#   P2  [mL | QR | QL ]  [QR  | QL | mR]   pmos W=WP, inner contacts are the outputs (no strap)
#   P1  [mL | S  | VDD]  [VDD | R  | mR]   pmos W=WP, gate columns shared with N1
#   N1  [QL | S  | GND]  [GND | R  | QR]   nmos
# QL / QR run between N1 and N2 on li lanes at the cell edges (x 0.085-0.255 / 2.245-2.415); DOUT = QR goes to the
# stock DOUT pin (bottom left) on met2. The latch nwell has its own N-tap and VDD pin; N2 has its own GND pin.
GL_, GR_ = GL, GR
YN2 = 1.55
QJ = 2.95                                  # QR -> left (GL) column contact, in the P2-N2 gap
YP2 = 3.30
QK = round(YP2 + WP + 0.505, 3)            # QL -> right (GR) column contact, in the P1-P2 gap
YP1 = round(YP2 + WP + 1.01, 3)
YT = round(YP1 + WP + 0.48, 3)             # latch N-tap / VDD pin (tap 0.27 from P1)
NWT = round(YT + 0.205 + 0.18, 3)          # latch nwell top
YN1 = round(NWT + 0.34, 3)
YG = round(YN1 + 1.48, 3)                  # GND (P-tap + pin) between N1 and R8 (tap 0.27 from N1)
YS = round(YG + 0.43, 3)                   # S / R contacts on the N1/P1 columns (li 0.17 above the GND pad)
Y8N = round(YS + 0.51, 3)                  # new y of the v2 R8 row
DY = round(Y8N - 2.60, 3)
H = round(17.60 + DY, 3)

# N2
pair_row(YN2, "n"); inner_strap(YN2)
# P2 (no inner strap: QL / QR)
pair_row(YP2, "p", w=WP)
# P1
pair_row(YP1, "p", w=WP); inner_strap(YP1, WP)
# N1
pair_row(YN1, "n"); inner_strap(YN1)

# gate columns. P2/N2: left = QR, right = QL. P1/N1: left = S, right = R.
gate(*GL_, YN2 - 0.13, YP2 + WP + 0.13)                       # QR column
R("poly", 0.675, QJ - 0.085, 1.195, QJ + 0.085)               # jog right to its contact
polycont(1.33, QJ, li_dir="y")
gate(*GR_, YN2 - 0.13, QK + 0.085)                             # QL column, up into the P1-P2 gap
R("poly", 1.135, QK - 0.085, 1.825, QK + 0.085)               # jog left to its contact
polycont(1.0, QK, li_dir="y")
gate(*GL_, YP1 - 0.13, YS + 0.085)                             # S column (P1 + N1)
polycont(0.75, YS, li_dir="x")
gate(*GR_, YP1 - 0.13, YS + 0.085)                             # R column
polycont(1.75, YS, li_dir="x")

# P2-N2 gap: QL link (N2 outer left <-> P2 inner left), QR link (N2 outer right <-> P2 inner right + QR contact)
R("locali", 0.445, YN2 + 1.0, 0.615, 2.91); R("locali", 0.445, 2.74, 1.055, 2.91); R("locali", 0.885, 2.74, 1.055, YP2)
R("locali", 1.885, YN2 + 1.0, 2.055, 2.91); R("locali", 1.445, 2.74, 2.055, 2.91); R("locali", 1.445, 2.74, 1.615, YP2)
R("locali", 1.245, QJ - 0.165, 1.615, QJ + 0.165)             # QR contact -> QR link (no li notch)
# P1-P2 gap: mL / mR links, QL contact down onto P2 inner left
R("locali", 0.445, YP2 + WP, 0.615, YP1); R("locali", 1.885, YP2 + WP, 2.055, YP1)
R("locali", 0.885, YP2 + WP, 1.085, QK + 0.165)
# edge lanes QL (left) / QR (right) from N2 to N1, with stubs onto the outer contacts
for yb in (YN2, YN1):
    R("locali", 0.085, yb + 0.30, 0.615, yb + 0.70)
    R("locali", 1.885, yb + 0.30, 2.415, yb + 0.70)
R("locali", 0.085, YN2 + 0.30, 0.255, YN1 + 0.70)
R("locali", 2.245, YN2 + 0.30, 2.415, YN1 + 0.70)

# latch nwell + N-tap on the P1 strap, VDD li to the VDD pin pad on the left
R("nwell", -0.50, 2.89, 3.00, NWT)
R("locali", 1.165, YP1 + WP, 1.335, YT + 0.165)
R("nsubdiff", 1.125, YT - 0.205, 1.375, YT + 0.205)
R("nsubdiffcont", 1.165, YT - 0.085, 1.335, YT + 0.085)
R("locali", 0.445, YT - 0.085, 1.335, YT + 0.085)
R("locali", 0.445, YT - 0.165, 0.615, YT + 0.165)
mcon_pad(XO_L, YT)

# GND between N1 and R8: spine N1 strap -> P-tap -> R8 strap, li to the GND pin pad on the right
R("locali", 1.165, YN1 + 1.0, 1.335, Y8N)
R("psubdiff", 1.125, YG - 0.205, 1.375, YG + 0.205)
R("psubdiffcont", 1.165, YG - 0.085, 1.335, YG + 0.085)
R("locali", 1.165, YG - 0.085, 2.055, YG + 0.085)
R("locali", 1.885, YG - 0.165, 2.055, YG + 0.165)
mcon_pad(XO_R, YG)
# S / R from the R8 outer contacts down to the N1/P1 column contacts
R("locali", 0.445, YS - 0.085, 0.615, Y8N)
R("locali", 1.885, YS - 0.085, 2.055, Y8N)

# bottom: N2 strap -> P-tap + GND pin (right); DOUT = QR: N2 outer right -> mcon/via1 -> met2 -> stock DOUT pin
YGB, YDV = 0.45, 1.15
R("locali", 1.165, YGB - 0.165, 1.335, YN2)
R("psubdiff", 1.125, YGB - 0.205, 1.375, YGB + 0.205)
R("psubdiffcont", 1.165, YGB - 0.085, 1.335, YGB + 0.085)
# no GND pin here: OpenRAM would put a met3 GND rail on it, right over the DOUT pin (first v3 macro build:
# dout0[2] merged into that rail, escape router failed). N2's GND goes up a met1 strap at the right cell edge
# (x 2.24-2.38) to the GND pin at YG instead.
R("locali", 1.165, YGB - 0.085, 2.395, YGB + 0.085)
R("locali", 2.225, YGB - 0.165, 2.395, YGB + 0.165)
R("viali", 2.225, YGB - 0.085, 2.395, YGB + 0.085)
R("metal1", 2.195, YGB - 0.16, 2.425, YGB + 0.16)
R("metal1", 2.24, YGB, 2.38, YG)
R("metal1", 2.0, YG - 0.16, 2.38, YG + 0.16)
R("locali", 1.885, YDV - 0.165, 2.055, YN2)
mcon_pad(XO_R, YDV); via1(XO_R, YDV)
R("metal2", 0.635, YDV - 0.07, XO_R, YDV + 0.07)
via1(0.635, YDV)
R("metal1", 0.52, 0.0, 0.75, 0.75)                                 # DOUT pin (stock position)
R("metal1", 0.52, 0.75, 0.75, YDV)

# ================================================================ v2 StrongARM + inverters, moved up by DY
OFF = DY
# ---------------------------------------------------------------- rows (y of diffusion bottom)
Y8, Y7, Y6, Y5, Y4, Y3, Y2, Y1 = 2.60, 4.15, 6.00, 8.20, 10.21, 11.76, 13.95, 15.82

# R8 M9 [DOUT | X | GND]  M11 [GND | Y | BDOUT]      (nmos)
pair_row(Y8, "n", (True, True)); inner_strap(Y8)
# R7 M8 [DOUT | X | VDD]  M10 [VDD | Y | BDOUT]      (pmos)
pair_row(Y7, "p", (True, True)); inner_strap(Y7)
# X / Y gate columns through R8 and R7, contacts above R7 (G67)
PC67 = 5.47 
gate(*GL, Y8 - 0.13, PC67); polycont(0.75, PC67, li_dir="x")
gate(*GR, Y8 - 0.13, PC67); polycont(1.75, PC67, li_dir="x")
# R6 S3 [X | EN | VDD]  S4 [VDD | EN | Y]   (pmos)
pair_row(Y6, "p"); inner_strap(Y6)
# R5 S1 [P | EN | VDD]  S2 [VDD | EN | Q]   (pmos), P/Q outer contacts on the met1 lanes
pair_row(Y5, "p", (True, True)); inner_strap(Y5)
# EN gate columns through R6 and R5, bridged in G56, contact on the right (stacked to the EN met2)
gate(*GL, Y6 - 0.13, Y5 + 1.13)
gate(*GR, Y6 - 0.13, Y5 + 1.13)
EN56 = 7.32 
R("poly", 0.675, EN56 - 0.085, 1.825, EN56 + 0.085)               # bridge between the two EN columns
polycont(1.75, EN56, li_dir="x")                                    # contact on the right EN column
R("locali", 1.585, EN56 - 0.085, 2.055, EN56 + 0.085)
mcon_pad(XO_R, EN56); via1(XO_R, EN56)
# R4 M5 [X | Y | VDD]  M6 [VDD | X | Y]     (pmos)
pair_row(Y4, "p"); inner_strap(Y4)
# R3 M3 [P | Y | X]    M4 [Y | X | Q]       (nmos), P/Q outer contacts on the met1 lanes
pair_row(Y3, "n", (True, True))
# cross-coupled gate columns through R4 and R3: left = Y, right = X
JY = 9.705                      # Y poly jumper level in G45
gate(*GL, JY - 0.085, Y3 + 1.13)
R("poly", 0.675, JY - 0.085, 1.735, JY + 0.085)
polycont(1.60, JY, li_dir="y")
PC23 = 13.035                   # X contact on the right column, in G23
gate(*GR, Y4 - 0.13, PC23)
polycont(1.75, PC23, li_dir="x")

# R2 M1 [P | BL | net1]  M2 [net1 | BR | Q]  (nmos, L = 0.30), widest row 0.235 .. 2.265 = 2.03 um
R("ndiff", 0.235, Y2, 1.115, Y2 + 1.0)
R("ndiff", 1.385, Y2, 2.265, Y2 + 1.0)
diff_contact(0.38, Y2, "n", mcon=True)
diff_contact(XI_L, Y2, "n"); diff_contact(XI_R, Y2, "n")
diff_contact(2.12, Y2, "n", mcon=True)
inner_strap(Y2)
# M1 gate (BL): column 0.525-0.825 up into G12, arm right to a contact under the BL track
BLC = 15.305
gate(0.525, 0.825, Y2 - 0.13, BLC + 0.085)
R("poly", 0.525, BLC - 0.165, 1.20, BLC + 0.085)
polycont(1.065, BLC, li_dir="y")
R("viali", 0.98, BLC - 0.085, 1.15, BLC + 0.085)
R("metal1", 0.95, BLC - 0.145, 1.18, BLC + 0.145)
# M2 gate (BR): column 1.675-1.975 down into G23, arm left to a contact under the BR track
BRC = 13.575
gate(1.675, 1.975, BRC - 0.085, Y2 + 1.13)
R("poly", 1.295, BRC - 0.085, 1.975, BRC + 0.165)
polycont(1.43, BRC, li_dir="y")
R("viali", 1.345, BRC - 0.085, 1.515, BRC + 0.085)
R("metal1", 1.315, BRC - 0.145, 1.545, BRC + 0.145)

# R1 M7 [GND | EN | net1]  (nmos), drain on the net1 spine x 1.32-1.49
R("ndiff", 0.82, Y1, 1.55, Y1 + 1.0)
diff_contact(0.965, Y1, "n"); diff_contact(1.405, Y1, "n")
ENC = 17.095
gate(1.11, 1.26, Y1 - 0.13, ENC + 0.085)
polycont(1.185, ENC, li_dir="x")

# ---------------------------------------------------------------- local interconnect routing
# net1 spine: R2 strap -> M7 drain
R("locali", 1.32, Y2 + 1.02, 1.49, Y1 - 0.02)
# VDD spine: R7 strap .. R4 strap, ntap on it in G56, VDD li to the VDD pin on the left channel
R("locali", 1.165, Y7 + 1.0, 1.335, Y4)
NTAP = 7.69
R("nsubdiff", 1.125, NTAP - 0.205, 1.375, NTAP + 0.205)
R("nsubdiffcont", 1.165, NTAP - 0.085, 1.335, NTAP + 0.085)
R("locali", 0.445, EN56 - 0.085, 1.335, EN56 + 0.085)
mcon_pad(XO_L, EN56)                                               # VDD pin pad (met1)
# X: G34 jog (R3 inner-left <-> R4 outer-left), far-left li lane down to G67, R6 S3 drain, M8/M9 gates
XJ = 11.485
R("locali", 0.085, XJ - 0.085, 1.055, XJ + 0.085)
R("locali", 0.885, XJ, 1.055, Y3)
R("locali", 0.445, Y4 + 1.0, 0.615, XJ)
R("locali", 0.085, PC67 - 0.085, 0.255, XJ + 0.085)                # far-left lane
R("locali", 0.255, Y6 + 0.35, 0.445, Y6 + 0.65)                     # lane -> S3 drain
R("locali", 0.085, PC67 - 0.085, 0.915, PC67 + 0.085)              # lane -> M8/M9 gate contact
# X -> M4/M6 gate (right column) in G23
R("locali", 0.885, Y3 + 1.0, 1.055, PC23)
R("locali", 0.885, PC23 - 0.085, 1.915, PC23 + 0.085)
# Y: mirror image
R("locali", 1.445, XJ - 0.085, 2.415, XJ + 0.085)
R("locali", 1.445, XJ, 1.615, Y3)
R("locali", 1.885, Y4 + 1.0, 2.055, XJ)
R("locali", 2.245, PC67 - 0.085, 2.415, XJ + 0.085)                # far-right lane
R("locali", 2.055, Y6 + 0.35, 2.245, Y6 + 0.65)                     # lane -> S4 drain
R("locali", 1.585, PC67 - 0.085, 2.415, PC67 + 0.085)              # lane -> M10/M11 gate contact
# Y -> M3/M5 gate (left column) through the poly jumper in G45
R("locali", 1.515, JY - 0.085, 2.415, JY + 0.085)
R("locali", 1.885, JY, 2.055, Y4)
# GND bottom (v2: P-tap + GND pin below R8) is now part of the latch section (YG)
# GND top: M7 source -> ptap + GND pin (top left)
GT = 16.32
R("locali", 0.30, GT - 0.085, 1.05, GT + 0.085)
R("psubdiff", 0.26, GT - 0.205, 0.51, GT + 0.205)
R("psubdiffcont", 0.30, GT - 0.085, 0.47, GT + 0.085)
R("locali", 0.30, GT - 0.165, 0.47, GT + 0.165)
mcon_pad(0.385, GT)
# EN: M7 gate contact -> EN pin (top right) -> via1 site below -> met2 down to G56
R("locali", 1.10, ENC - 0.085, 2.055, ENC + 0.085)
mcon_pad(XO_R, ENC)                                                # EN pin pad
ENV = 16.10
R("locali", 1.885, ENV - 0.085, 2.055, ENC)
mcon_pad(XO_R, ENV); via1(XO_R, ENV)
# EN met2 runs down the cell centre (x 1.185-1.325, 0.035 um from both the BL and BR tracks, over the VDD
# spine), not over the Q lane: the first version ran it on top of Q and the extracted cell was biased to read 1
# (EN->Q 0.29 fF, EN->Y 0.14 fF, EN->P/X < 0.14 fF; tt Monte Carlo 11/30 wrong at 50 mV).
R("metal2", 1.185, EN56, 1.325, ENV)
R("metal2", 1.185, ENV - 0.07, 1.97, ENV + 0.07)
R("metal2", 1.185, EN56 - 0.07, 1.97, EN56 + 0.07)

# ---------------------------------------------------------------- metal1
R("metal1", 0.98, -DY, 1.15, H - DY)                              # BL (full height, OFF = DY)
R("metal1", 1.36, -DY, 1.50, H - DY)                              # BR (full height)
R("metal1", 0.415, Y8, 0.645, Y7 + 1.0)                            # S lane R8 - R7 (v2: DOUT lane)
R("metal1", 1.855, Y8, 2.085, Y7 + 1.0)                            # R lane R8 - R7 (v2: BDOUT lane)
R("metal1", 0.415, Y5, 0.645, Y3 + 1.0)                            # P lane R5 - R3
R("metal1", 0.265, Y3 + 1.0, 0.645, Y2 + 1.0)                      # P lane R3 - R2
R("metal1", 1.855, Y5, 2.085, Y3 + 1.0)                            # Q lane R5 - R3
R("metal1", 1.855, Y3 + 1.0, 2.235, Y2 + 1.0)                      # Q lane R3 - R2

# ---------------------------------------------------------------- nwell (crosses both cell edges)
R("nwell", -0.50, 3.94, 3.00, 11.39)

# ---------------------------------------------------------------- pins (port order = stock subckt order)
label("metal1", 1.065, H - DY - 0.05, "BL", 1)
label("metal1", 1.43, H - DY - 0.05, "BR", 2)
label("metal1", 0.635, 0.285 - DY, "DOUT", 3)
label("metal1", XO_R, ENC, "EN", 4)
label("metal1", XO_L, EN56, "VDD", 5)
label("metal1", XO_L, YT - DY, "VDD", 5)                           # latch nwell
label("metal1", 0.385, GT, "GND", 6)
label("metal1", XO_R, YG - DY, "GND", 6)                           # N1 + R8
OFF = 0.0

# ---------------------------------------------------------------- write .mag
def write_mag(path, name):
    out = ["magic", "tech sky130A", "magscale 1 2", "timestamp 1795700000"]
    for t in shapes:
        out.append(f"<< {t} >>")
        for (x1, y1, x2, y2) in shapes[t]:
            out.append(f"rect {U(x1)} {U(y1)} {U(x2)} {U(y2)}")
    out.append("<< labels >>")
    for (t, x1, y1, x2, y2, text, port) in labels:
        out.append(f"rlabel {t} {U(x1)} {U(y1)} {U(x2)} {U(y2)} 0 {text}")
        out.append(f"port {port} nsew")
    out.append("<< properties >>")
    out.append(f"string FIXED_BBOX 0 0 {U(WCELL)} {U(H)}")
    out.append("<< end >>")
    open(path, "w").write("\n".join(out) + "\n")

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "sky130_fd_bd_sram__openram_sense_amp"
    write_mag(name + ".mag", name)
    print(f"wrote {name}.mag  ({sum(len(v) for v in shapes.values())} rects, H = {H} um, DY = {DY}, WP = {WP})")
