# Write OpenRAM's three LVS-netlist variants of the custom SA from the simulation netlist (same devices).
import re, sys, os
src, outdir = sys.argv[1], sys.argv[2]
lines = [l.rstrip("\n") for l in open(src)]
head = [l for l in lines if l.startswith("*")]
sub = next(l for l in lines if l.upper().startswith(".SUBCKT"))
devs = [l.split() for l in lines if l.startswith(("XM", "XS", "XL"))]
def W(d): return re.search(r"W=([0-9.]+)", " ".join(d)).group(1)
def L(d): return re.search(r"L=([0-9.]+)", " ".join(d)).group(1)
fmt = {
  "lvs_lib":         lambda i, d: f"X{d[0][1:]} {' '.join(d[1:5])} {d[5]} W={W(d)}u L={L(d)}u m=1",
  "klayout_lvs_lib": lambda i, d: f"M{d[0][1:]} {' '.join(d[1:5])} {d[5]} W={W(d)}u L={L(d)}u m=1 mult=1",
  "calibre_lvs_lib": lambda i, d: f"M{d[0][1:]} {' '.join(d[1:5])} {'nshort' if 'nfet' in d[5] else 'pshort'} W={W(d)} L={L(d)} m=1 mult=1",
}
name = "sky130_fd_bd_sram__openram_sense_amp"
for d, f in fmt.items():
    os.makedirs(os.path.join(outdir, d), exist_ok=True)
    with open(os.path.join(outdir, d, name + ".sp"), "w") as o:
        o.write("\n".join(head) + "\n\n" + sub + "\n" + "\n".join(f(i, x) for i, x in enumerate(devs)) + "\n.ENDS " + name + "\n")
    print(d, len(devs), "devices")
