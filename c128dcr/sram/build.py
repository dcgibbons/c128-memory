#!/usr/bin/env python3
"""Build the C128DCR SRAM module: route, check, write KiCad files and outputs.

    python3 build.py            # route (~5 min) + write everything
    python3 build.py --reuse    # reuse cached routing (route_cache.pkl)
    python3 build.py --offline  # skip the part-number check (no network)
    python3 build.py --no-kicad # skip KiCad (zone fill, ERC/DRC, fab/): exits non-zero

Outputs go to kicad/ (KiCad project), docs/ (previews, BOM) and, if KiCad is
installed, fab/ (Gerbers, drill, JLC files, schematic PDF, ERC/DRC reports).
Shared code lives in ../../common.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, "common")]

import buildlib as BL  # noqa: E402
import design as D  # noqa: E402
import sch_content  # noqa: E402
import sch_writer as SW  # noqa: E402
from footprints import oshw_logo  # noqa: E402

SW.use(sch_content)


def bom_note(refs, fp, hand, dnp=False):
    if fp.startswith("DIP18"):
        return ("machined round-pin male strip 2.54mm (2x 9-pin strips), 18 pins; "
                "dual-wipe DIP-18 sockets recommended on motherboard")
    if refs == ["U1"]:
        return ("JLC-assembled (extended-part fee); IS61C5128AS-25QLI is a drop-in "
                "hand-solder fallback. Substitutes need VIH <= 2.4 V at 5 V")
    if fp.startswith("JST_PH"):
        return "JLC-assembled (extended-part fee)"
    if fp.startswith("TestPoint"):
        return "bare pad, no part"
    if hand and fp.startswith(("SOP", "TSSOP", "SOIC", "SOT")):
        if getattr(D, "FULL_ASSEMBLY", False):
            return "JLC-assembled (extended-part fee)"
        return "hand-solder (not in JLC assembly files)"
    return ""


def main():
    reuse = "--reuse" in sys.argv
    paths = BL.Paths(HERE)
    parts, nets = D.get_design()
    parts_ok = BL.check_parts(parts, offline="--offline" in sys.argv)
    r, left = BL.route(paths, parts, nets, reuse)
    segs, vias = r.items()
    ok = BL.check(parts, segs, vias, left)

    texts = [("C128DCR 256K SRAM v1.1", -2.0, 24.2, 0.85, "F.SilkS", "left"),
             ("U38", 3.81, -2.3, 1.0, "F.SilkS", ""),
             ("U41", 3 * D.CHIP_PITCH + D.ROW / 2, -2.3, 1.0, "F.SilkS", ""),
             ("BANK_HI", 68.7, 7.0, 0.8, "F.SilkS", ""),
             # Blinkenlight labels rotated 90 deg along the right wing beside LED1-LED3
             ("PWR", 70.6, 11.4, 0.8, "F.SilkS", "", 90),
             ("WR", 70.6, 16.2, 0.8, "F.SilkS", "", 90),
             ("256K", 70.6, 21.0, 0.8, "F.SilkS", "", 90)]
    labels = {"CE_PRE": "CE", "DLY": "DLY", "WE_N": "WE", "A16": "A16", "A17": "A17", "GND": "GND",
              "+5V": "5V"}
    texts += [(labels[n], D.TP_X0 + k * D.TP_PITCH, D.TP_Y + 1.85, 0.8, "F.SilkS", "")
              for k, n in enumerate(D.TP_NETS)]
    B = "B.SilkS"
    texts += [("C128DCR 256K SRAM module v1.1", -1.5, -4.2, 1.0, B, "right mirror"),
              ("https://github.com/dcgibbons/c128-memory", -1.5, -2.6, 0.8, B, "right mirror")]
    PARTS_COLS = (47.0, 29.4, 20.5)
    parts_rows = [("U1 CY62148ELL-55SXIT", "U4 74AHCT08"),
                  ("U2,U3,U7 74AHCT573", "U5 74LVC1G17Q"),
                  ("U9 74AHCT1G32", "U10 74AHCT1G04"),
                  ("C1-4,6,8-10 100nF", "C5 10uF", "C7 33pF"),
                  ("R1 10k  R4 680", "R2,3,5 2.2k", "LED3 256K"),
                  ("LED1 PWR  LED2 WR", "J1 PH-2AWT")]
    texts += [(cell, PARTS_COLS[c], 6.4 + k * 1.6, 0.9, B, "left mirror")
              for k, row in enumerate(parts_rows) for c, cell in enumerate(row)]
    howto = ["Replaces U38-U41 (4x 41464 64Kx4 DRAM)",
             "Dual-wipe sockets at U38 + U41 recommended",
             "Square pads (pin 1) face front of C128",
             "J1: BANK_HI from MMU riser (open=128K)"]
    texts += [(line, 47.0, 19.6 + k * 1.45, 0.85, B, "left mirror")
              for k, line in enumerate(howto)]
    logo = os.environ.get("OSHW_LOGO", "oshw_logo2")
    logos = []
    blogo = oshw_logo(4.6, logo)
    bx, by = 30.3, -3.46
    polys = [("B.SilkS", [(bx - x, by + y) for x, y in pts]) for _, _, (pts, _) in blogo.graphics]
    BL.write_kicad(paths, parts, segs, vias, texts, logos, polys)
    BL.write_bom(paths, parts, bom_note)
    BL.write_previews(paths, parts, segs, vias, "C128DCR 256K SRAM v1.1 - top (red) + bottom (blue)")
    ok = BL.kicad_finish(paths, parts, skip="--no-kicad" in sys.argv) and ok and parts_ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
