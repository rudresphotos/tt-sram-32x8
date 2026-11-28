# Add the 235/4 boundary OpenRAM uses for the cell size, report layers/labels, render a PNG.
import sys, klayout.db as db
src, dst, png = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 2.50, float(sys.argv[4])
ly = db.Layout(); ly.read(src)
top = ly.top_cell(); dbu = ly.dbu
assert len(ly.top_cells()) == 1 and top.name == "sky130_fd_bd_sram__openram_sense_amp", [c.name for c in ly.top_cells()]
assert ly.cells() == 1, f"unexpected subcells: {[ly.cell(i).name for i in range(ly.cells())]}"
b = ly.layer(235, 4)
top.shapes(b).clear(); top.shapes(b).insert(db.DBox(0, 0, W, H))
# OpenRAM (tech label_purpose = 5) and the stock cell keep pin texts on met1 68/5; Magic writes them on 68/16.
src_l, dst_l = ly.layer(68, 16), ly.layer(68, 5)
moved = 0
for s in list(top.shapes(src_l).each()):
    if s.is_text():
        top.shapes(dst_l).insert(s.text); top.shapes(src_l).erase(s); moved += 1
print("moved", moved, "pin texts 68/16 -> 68/5")
ly.write(dst)
for li in ly.layer_indexes():
    info = ly.get_info(li); r = db.Region(top.begin_shapes_rec(li))
    texts = [s.text.string for s in top.shapes(li).each() if s.is_text()]
    if texts: print(f"labels on {info.layer}/{info.datatype}: {texts}")
    elif not r.is_empty():
        bb = r.bbox(); print(f"L{info.layer}/{info.datatype}: x {bb.left*dbu:.3f}..{bb.right*dbu:.3f} y {bb.bottom*dbu:.3f}..{bb.top*dbu:.3f}")
try:
    import klayout.lay as lay
    lv = lay.LayoutView(); lv.load_layout(dst, True); lv.max_hier()
    lv.set_config("background-color", "#ffffff"); lv.zoom_box(db.DBox(-0.6, -0.3, W + 0.6, H + 0.3))
    lv.save_image(png, 700, int(700 * (H + 0.6) / (W + 1.2)))
    print("png", png)
except Exception as e:
    print("render skipped:", e)
