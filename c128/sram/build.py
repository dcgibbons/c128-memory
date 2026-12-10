#!/usr/bin/env python3
"""Build the C128/C128D flat SRAM module: route, check, write KiCad files and outputs.

    python3 build.py            # route + write everything
    python3 build.py --reuse    # reuse cached routing (route_cache.pkl)
    python3 build.py --offline  # skip the part-number check (no network)
    python3 build.py --no-kicad # skip KiCad (zone fill, ERC/DRC, fab/): exits non-zero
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
    if fp.startswith("DIP16_Plug_"):
        full_plug = D.FULL_MIDDLE_DIPS or fp in (
            "DIP16_Plug_U38", "DIP16_Plug_U45", "DIP16_Plug_U46", "DIP16_Plug_U53")
        if full_plug:
            return ("machined round-pin male strip 2.54mm (2x 8-pin strips), 16 pins; "
                    "dual-wipe DIP-16 socket on motherboard")
        return ("machined round-pin male strip 2.54mm (1x 8-pin strip, pins 9-16), 8 pins; "
                "dual-wipe DIP-16 socket on motherboard")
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

    cp = D.CHIP_PITCH
    texts = [("C128 256K SRAM v1.0", 84.0, 14.0, 0.85, "F.SilkS", "", 90),
             ("U46", D.ROW / 2, 20.6, 0.9, "F.SilkS", ""),
             ("U53", 7 * cp + D.ROW / 2, 20.6, 0.9, "F.SilkS", ""),
             ("U38", D.ROW / 2, 25.3, 0.9, "F.SilkS", ""),
             ("U45", 7 * cp + D.ROW / 2, 25.3, 0.9, "F.SilkS", ""),
             ("BANK_HI", 80.2, 9.8, 0.8, "F.SilkS", ""),
             ("1", 76.8, 8.2, 0.8, "F.SilkS", ""),
             ("PWR", 79.0, 13.8, 0.8, "F.SilkS", "", 90),
             ("WR", 79.0, 18.1, 0.8, "F.SilkS", "", 90),
             ("256K", 79.0, 22.4, 0.8, "F.SilkS", "", 90)]
    for k in range(1, 7):
        texts.append(("U%d" % (38 + k), k * cp + D.ROW / 2, 48.1, 0.8, "F.SilkS", ""))
    labels = {"CE_PRE": "CE", "DLY": "DLY", "WE_N": "WE", "A16": "A16", "A17": "A17", "GND": "GND",
              "+5V": "5V"}
    texts += [(labels[n], D.TP_X0 + k * D.TP_PITCH, D.TP_Y + 1.85, 0.8, "F.SilkS", "")
              for k, n in enumerate(D.TP_NETS)]

    B = "B.SilkS"
    texts += [("C128 / C128D 256K SRAM module v1.0", 85.0, 2.5, 1.0, B, "left mirror"),
              ("https://github.com/dcgibbons/c128-memory", 85.0, 4.3, 0.8, B, "left mirror")]
    PARTS_COLS = (85.0, 62.0, 44.0)
    parts_rows = [("U1 CY62148ELL-55SXIT", "U4 74AHCT08", "R1 10k  R4 680"),
                  ("U2,U3,U7 74AHCT573", "U5 74LVC1G17Q", "R2,3,5 2.2k"),
                  ("U9 74AHCT1G32", "U10 74AHCT1G04", "LED1-3 PWR/WR/256K"),
                  ("C1-4,6,8-10 100nF", "C5 10uF  C7 33pF", "J1 PH-2AWT")]
    texts += [(cell, PARTS_COLS[c], 7.8 + k * 1.6, 0.9, B, "left mirror")
              for k, row in enumerate(parts_rows) for c, cell in enumerate(row)]
    mid_note = ("full 16-pin plugs on U38-U46, U53 (20x 8-pin strips)"
                if D.FULL_MIDDLE_DIPS else
                "14x 8-pin strips: full 16p at U38,U45,U46,U53; pins 9-16 at U39-U44")
    howto = ["Replaces U38-U53 (16x 4164 64Kx1 DRAM, Assy 310379 / PCB 310381)",
             mid_note,
             "Dual-wipe DIP-16 sockets recommended; square pads (pin 1) face front",
             "Tilt C38-C45 <7mm & clear C51/C52 at J1; remove RF shield; J1 open=128K"]
    texts += [(line, 85.0, 17.5 + k * 1.5, 0.85, B, "left mirror")
              for k, line in enumerate(howto)]
    logo = os.environ.get("OSHW_LOGO", "oshw_logo2")
    logos = []
    blogo = oshw_logo(5.0, logo)
    bx, by = 14.5, 3.8
    polys = [("B.SilkS", [(bx - x, by + y) for x, y in pts]) for _, _, (pts, _) in blogo.graphics]
    BL.write_kicad(paths, parts, segs, vias, texts, logos, polys)
    BL.write_bom(paths, parts, bom_note)
    BL.write_previews(paths, parts, segs, vias, "C128 256K SRAM v1.0 - top (red) + bottom (blue)")
    ok = BL.kicad_finish(paths, parts, skip="--no-kicad" in sys.argv) and ok and parts_ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
