#!/usr/bin/env python3
"""Build the C128/C128D/C128DCR MMU riser: route, check, write KiCad files and outputs.

    python3 build.py            # route + write everything
    python3 build.py --reuse    # reuse cached routing (route_cache.pkl)
    python3 build.py --offline  # skip the part-number check (no network)
    python3 build.py --no-kicad # skip KiCad (zone fill, ERC/DRC, fab/): exits non-zero

Outputs go to kicad/ (KiCad project), docs/ (previews, BOM) and, if KiCad is
installed, fab/ (Gerbers, drill, JLC files, schematic PDF, ERC/DRC reports).
Shared code lives in ../common.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, "common")]

import buildlib as BL  # noqa: E402
import check_logic  # noqa: E402
import design as D  # noqa: E402
import sch_content  # noqa: E402
import sch_writer as SW  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "gal"))
import check_gal  # noqa: E402
from footprints import oshw_logo  # noqa: E402

SW.use(sch_content)


def bom_note(refs, fp, hand, dnp=False):
    if refs[0] in ("U1", "U2"):
        return ("MOS 8722 MMU: U1 = the computer's own, U2 = a second one (match silicon rev); "
                "each mounts in 2x 24-pin single-row 2.54mm machined female strips "
                "(Mill-Max 310-13-124-41-001000 / 315-43-124-41-001000, or snap LCSC C9811)")
    if fp.startswith("DIP48_Plug"):
        return ("machined round-pin male strips 2.54mm, 2x 24 pins (solder from TOP first using "
                "a spare DIP-48 socket as a jig); dual-wipe DIP-48 socket on motherboard recommended if removable")
    if fp.startswith("DIP48_Socket"):
        return ("2x 24-pin single-row 2.54mm machined female strips per MMU (4 strips total: "
                "Mill-Max 310-13-124-41-001000 / 315-43-124-41-001000, or snap LCSC C9811)")
    if fp.startswith("JST_PH") or (hand and fp.startswith(("TSSOP", "SOIC", "SOT"))):
        return "JLC-assembled (extended-part fee)"
    return ""


def main():
    reuse = "--reuse" in sys.argv
    paths = BL.Paths(HERE)
    parts, nets = D.get_design()
    parts_ok = BL.check_parts(parts, offline="--offline" in sys.argv)
    logic_bad = check_logic.check()
    print("Discrete logic check:", "OK (512 input combinations)" if not logic_bad else "%d MISMATCHES" % len(logic_bad))
    gal_bad = check_gal.check()
    print("GAL reference check:", "OK (512 input combinations)" if not gal_bad else "%d MISMATCHES" % len(gal_bad))
    r, left = BL.route(paths, parts, nets, reuse)
    segs, vias = r.items()
    ok = BL.check(parts, segs, vias, left)

    F, B = "F.SilkS", "B.SilkS"
    mid_y = D.PIN1_Y - 11.5 * 2.54
    texts = [
        ("U1: 8722 from U7 (stock)", (D.PLUG_X - D.ROW48 + D.MMU1_X) / 2, mid_y, 1.0, F, "", 90),
        ("U2: second 8722", (D.PLUG_X + D.MMU2_X) / 2, mid_y, 1.0, F, "", 90),
        ("PWR", 38.3, 69.8, 0.8, F, "", 90),
    ]
    legend = ["C128 MMU riser v1.1",
              "https://github.com/dcgibbons/c128-memory",
              "U1: 8722 from U7   U2: second 8722",
              "U3-U6: discrete 74AHCT/ACT remap",
              "J1: BANK_HI to SRAM module (PH-2AWT)",
              "Solder P1 TOP, then U2, then U1"]
    gap_x = (D.PLUG_X + D.MMU2_X) / 2
    texts += [(line, gap_x - 3.75 + k * 1.5, 13.5, 0.8, B, "left mirror", 90)
              for k, line in enumerate(legend)]
    blogo = oshw_logo(6.0, "oshw_logo2")
    ys = [y for _, _, (pts, _) in blogo.graphics for _, y in pts]
    bx, by = (D.PLUG_X + D.MMU2_X) / 2, 3.0 - min(ys)
    polys = [(B, [(bx - x, by + y) for x, y in pts]) for _, _, (pts, _) in blogo.graphics]
    BL.write_kicad(paths, parts, segs, vias, texts, polys=polys)
    BL.write_bom(paths, parts, bom_note)
    BL.write_previews(paths, parts, segs, vias, "C128 MMU riser v1.1 - top (red) + bottom (blue)")
    ok = BL.kicad_finish(paths, parts, skip="--no-kicad" in sys.argv) and ok and parts_ok and not logic_bad and not gal_bad
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
