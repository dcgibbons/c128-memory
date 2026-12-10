"""C128DCR 256KB SRAM module -- single source of truth for the design.

Board coordinate system: mm, y down, origin = top-left pin of the U38
plug (which is DRAM pin 10).  The board is drawn as seen from above with
the C128DCR in its normal orientation (ROMs "up", front edge "down").
U38..U41 sit in a row left->right, all with pin 1 at the BOTTOM-RIGHT
(notch towards the front), on a common pitch of CHIP_PITCH -- as seen on
ytmytm's 128DCR photos (square pads / notches of his U38/U41 footprints).

CHIP_PITCH is caliper-measured off a real board: U38 pin 1 -> U41 pin 1
= 3 x CHIP_PITCH = 0.6875" x 3.
"""
import uuid
from board import Part, P
from footprints import (dip_plug, sop32_450, tssop, sot23_5, chip_named,
                        led, jst_ph2_smd_horizontal, testpoint)

CHIP_PITCH = 0.6875 * 25.4        # U38->U39->U40->U41 centre spacing (mm), caliper-measured
ROW = 7.62                         # 0.3" DIP row spacing

# Set True during a big structural churn (e.g. swapping a part's whole
# footprint, which moves everything around it) to skip the router's
# expensive DFM-polish passes -- the same-footprint neighbour-pad check and
# the wide multi-radius stub-via search -- while placement is still
# settling.  Real electrical safety (different-net clearance, hole-to-hole)
# is never part of this and stays enforced either way.  Flip back to False
# and do one full clean rebuild (0 DRC errors/warnings) before trusting the
# board again -- this only speeds up iteration, it does not replace the
# final verified build.
DRAFT_MODE = False

# Board outline (board coords).  Keep exact v1.0 31.32 mm front-to-back height
# (y = -6.0 .. 25.32) so the top clears U36/ROMs and the front clears the
# C128DCR chassis's front steel wall; extend right edge (+8.9 mm past U41)
# to 71.90 mm (74.90 x 31.32 mm total) for side-entry SMD J1 (PH-2AWT).
BOARD_X1 = 71.90
BOARD_Y1 = 25.0
BOARD = (-3.0, -6.0, BOARD_X1, 25.32)
# Area the router may use; also fixes its grid origin.
ROUTE_AREA = (-3.0, -5.0, BOARD_X1, BOARD_Y1)

# Design rules (mm)
CLEARANCE = 0.15
W_SIG = 0.2
W_PWR = 0.4
VIA_D = 0.6                        # 0.15mm annular ring
VIA_DRILL = 0.3
EDGE_CLR = 0.35

POWER_NETS = {"GND", "+5V"}
# 4-layer stackup: GND and +5V each get a dedicated inner-layer plane
# (In1.Cu, In2.Cu) instead of competing with signals for F.Cu/B.Cu trace
# space.
PLANE_POWER = True
# Let JLC assemble every SMD part (including U1 CY62148ELL-55SXIT and
# SMD J1 PH-2AWT) for turnkey assembly; only through-hole P1/P4
# machined pin strips are hand-soldered.
FULL_ASSEMBLY = True

# Test points (labelled on the silkscreen), in a row below the SRAM
TP_NETS = ["CE_PRE", "DLY", "WE_N", "A16", "A17", "GND", "+5V"]
TP_X0, TP_Y, TP_PITCH = 27.5, 21.3, 3.50

# Project identity (file names, KiCad library name, UUID namespaces)
PROJECT = "c128dcr-sram"
LIB = "c128sram"
LIB_DESCR = "C128DCR SRAM module"
SCH_NS = uuid.UUID("0d7a2f8c-3c55-4b0e-8a64-c128d5a0d002")
PCB_NS = uuid.UUID("6b1f3c2e-1d2a-4c8e-9b54-c128d5a0d001")
PCB_TITLE = ("C128DCR 256KB SRAM module", "1.1", "Replaces U38-U41 (4x 41464/41254 64Kx4 DRAM)")

# ---------------------------------------------------------------------------
# Parts
# ---------------------------------------------------------------------------
ALL18 = set(range(1, 19))
# v1.1: populate all 18 pins on both P1 and P4 so builders use standard
# intact 9-pin machined strips with zero partial cuts.
P4_PINS = ALL18


def build_parts():
    cp = CHIP_PITCH
    parts = []

    # --- plugs into the original DRAM sockets --------------------------------
    # Only U38 and U41 carry signals we need (U38: D0-D3 + bank-0 /CAS,
    # U41: D4-D7 + bank-1 /CAS).  U39/U40 are spanned but not plugged.
    parts.append(Part("P1", "U38 plug", dip_plug("DIP18_Plug_U38", ALL18),
                      ROW, 20.32, 180, "dip18", P({
                          1: "GND", 2: "D0", 3: "D1", 4: "DWE", 5: "RAS",
                          6: "MA6", 7: "MA5", 8: "MA4", 9: "+5V", 10: "MA7",
                          11: "MA3", 12: "MA2", 13: "MA1", 14: "MA0", 15: "D2",
                          16: "CAS0", 17: "D3", 18: "GND"}),
                      descr="to U38 socket (bank 0, D0-D3)"))
    parts.append(Part("P4", "U41 plug", dip_plug("DIP18_Plug_U41", P4_PINS),
                      3 * cp + ROW, 20.32, 180, "dip18", P({
                          1: "GND", 2: "D4", 3: "D5", 4: None, 5: None,
                          6: None, 7: None, 8: None, 9: "+5V", 10: None,
                          11: None, 12: None, 13: None, 14: None,
                          15: "D6", 16: "CAS1", 17: "D7", 18: "GND"}),
                      descr="to U41 socket (bank 1, D4-D7; full 18-pin plug)"))

    # --- SRAM -----------------------------------------------------------------
    # Rotated 90 deg: pin 1 at bottom-left, pins 1..16 along the bottom edge
    # (left->right), 17..32 along the top edge (right->left).
    # CY62148ELL-55SXIT (512Kx8, Infineon/Cypress, LCSC C511135): 4.5-5.5V,
    # VIH 2.2V min, 55ns access, 45ns tPWE, SOIC-32 450mil. Pin-for-pin and
    # footprint-identical to IS61C5128AS-25QLI (drop-in hand-solder fallback).
    # Pin 1 = A17 directly, pin 30 = A18 tied to +5V (upper 256KB used).
    sram = {1: "A17", 2: "A16", 16: "GND", 22: "CE_PRE", 24: "OE_N",
            29: "WE_N", 30: "+5V", 32: "+5V"}
    # A0..A15 and DQ0..DQ7 are assigned later (pin swapping, see assign()).
    parts.append(Part("U1", "CY62148ELL-55SXIT", sop32_450(), 37.0, 10.16, 90,
                      "sram", P(sram), mpn="CY62148ELL-55SXIT",
                      descr="512K x 8 SRAM (256K used), 55ns, TTL-level inputs, SOIC-32 450mil"))

    # --- address latches --------------------------------------------------------
    # U2 (row): rot 90 -> D row (pins 1..10) along the bottom, Q row on top.
    # U3 (col): rot 270 -> D row along the top, Q row along the bottom.
    parts.append(Part("U2", "74AHCT573", tssop(20), 20.5, 4.6, 90, "573",
                      P({1: "GND", 10: "GND", 11: "ROWLE", 20: "+5V"}),
                      mpn="SN74AHCT573PWR",
                      descr="row address latch, LE = RAS & DLY"))
    parts.append(Part("U3", "74AHCT573", tssop(20), 20.5, 17.7, 270, "573",
                      P({1: "GND", 10: "GND", 11: "CE_N", 20: "+5V"}),
                      mpn="SN74AHCT573PWR",
                      descr="column address latch, LE = CE_N"))

    # --- /CAS decode, guaranteed delay, write and output enables -------------
    parts.append(Part("U4", "74AHCT08", tssop(14), 12.3, 7.8, 90, "08",
                      P({1: "CAS0", 2: "CAS1", 3: "CE_PRE", 4: "CE_PRE", 5: "CE_PRE",
                         6: "CE_D", 7: "GND", 8: "CE_N", 9: "CE_D", 10: "CE_D",
                         11: "ROWLE", 12: "RAS", 13: "DLY", 14: "+5V"}),
                      mpn="SN74AHCT08PWR",
                      descr="CE_PRE = CAS0 & CAS1; CE_N = CE_PRE + 2 gates; ROWLE = RAS & DLY"))
    parts.append(Part("U5", "74LVC1G17", sot23_5(), 19.5, -1.8, 0, "1g17",
                      P({1: None, 2: "DLY_RC", 3: "GND", 4: "DLY", 5: "+5V"}),
                      mpn="SN74LVC1G17QDBVRQ1",
                      descr="Schmitt buffer: DLY = CE_PRE delayed by the RC (CMOS-driven input)"))
    parts.append(Part("U9", "74AHCT1G32", sot23_5(), 29.0, -3.5, 0, "1g32",
                      P({1: "DWE", 2: "DLY", 3: "GND", 4: "WE_N", 5: "+5V"}),
                      mpn="74AHCT1G32W5-7",
                      descr="SRAM /WE = DWE | DLY: a write starts only after the bank latch has settled"))
    parts.append(Part("U10", "74AHCT1G04", sot23_5(), 47.0, -3.5, 0, "1g04",
                      P({1: None, 2: "DWE", 3: "GND", 4: "OE_N", 5: "+5V"}),
                      mpn="SN74AHCT1G04DBVR",
                      descr="SRAM /OE = NOT DWE: outputs off during writes"))
    parts.append(Part("U7", "74AHCT573", tssop(20), 38.0, -1.7, 0, "573",
                      P({1: "GND", 2: "CAS0", 3: "BANK_HI", 4: "GND", 5: "GND", 6: "GND",
                         7: "GND", 8: "GND", 9: "GND", 10: "GND", 11: "DLY",
                         12: None, 13: None, 14: None, 15: None, 16: None, 17: None,
                         18: "A17", 19: "A16", 20: "+5V"}),
                      mpn="SN74AHCT573PWR",
                      descr="bank latch: A16 = /CAS0, A17 = BANK_HI, LE = DLY"))

    # --- test points for the timing measurements --------------------------------
    for k, net in enumerate(TP_NETS):
        parts.append(Part("TP%d" % (k + 1), net, testpoint(), TP_X0 + k * TP_PITCH, TP_Y, 0, "tp",
                          P({1: net}), descr="test point"))

    # --- BANK_HI from the MMU riser (top of +8.9mm right wing past U41) -----
    parts.append(Part("J1", "BANK_HI", jst_ph2_smd_horizontal(), 66.8, 0.5, 90, "jst2_smd",
                      P({1: "BANK_HI", 2: "GND", "MP1": None, "MP2": None}),
                      mpn="PH-2AWT",
                      descr="from the MMU riser (leave open for 128K; JST PH 2-pin SMD horizontal side-entry)"))

    # --- blinkenlights (stacked cleanly in right wing below J1, U41 clear) --
    parts.append(Part("LED1", "PWR", led("0805"), 67.8, 11.4, 0, "led",
                      P({1: "GND", 2: "LED_PWR"}), mpn="KT-0805G",
                      descr="power indicator LED (green 0805, JLC basic)"))
    parts.append(Part("R2", "2.2k", chip_named("R", "0603"), 63.6, 11.4, 0, "r",
                      P({1: "LED_PWR", 2: "+5V"}),
                      descr="LED1 current limit (~1.2 mA)"))
    parts.append(Part("LED2", "WR", led("0805"), 67.8, 16.2, 0, "led",
                      P({1: "WE_N", 2: "LED_WR"}), mpn="KT-0805Y",
                      descr="write activity LED (yellow 0805, active-low /WE, JLC basic)"))
    parts.append(Part("R3", "2.2k", chip_named("R", "0603"), 63.6, 16.2, 0, "r",
                      P({1: "LED_WR", 2: "+5V"}),
                      descr="LED2 current limit (~1.3 mA)"))
    parts.append(Part("LED3", "256K", led("0805"), 67.8, 21.0, 0, "led",
                      P({1: "A17", 2: "LED_256K"}), mpn="KT-0805W",
                      descr="high-bank (banks 2/3) LED (white 0805, active-low A17, JLC basic)"))
    parts.append(Part("R5", "2.2k", chip_named("R", "0603"), 63.6, 21.0, 0, "r",
                      P({1: "LED_256K", 2: "+5V"}),
                      descr="LED3 current limit (~1.0 mA)"))

    # --- decoupling & RC delay & BANK_HI pull-up -------------------------------
    parts.append(Part("C2", "100nF", chip_named("C", "0603"), 16.0, 2.3, 90, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U2), at its +5V pin (20)"))
    parts.append(Part("C3", "100nF", chip_named("C", "0603"), 20.5, 23.3, 0, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U3), below U3"))
    parts.append(Part("C9", "100nF", chip_named("C", "0603"), 29.0, -0.5, 0, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U9), below it, clear of U1's pads"))
    parts.append(Part("C10", "100nF", chip_named("C", "0603"), 46.5, -0.5, 0, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U10), below it, clear of U1's pads"))
    parts.append(Part("C8", "100nF", chip_named("C", "0603"), 19.5, -4.5, 0, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U5), directly above it"))
    parts.append(Part("C7", "33pF", chip_named("C", "0603"), 12.3, 1.0, 0, "c",
                      P({1: "DLY_RC", 2: "GND"}), descr="delay RC, C0G, gap1 next to U4"))
    parts.append(Part("C6", "100nF", chip_named("C", "0603"), 42.9, -1.1, 90, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U7), directly beside it"))
    parts.append(Part("C1", "100nF", chip_named("C", "0603"), 25.25, 3.46, 90, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U1), at its +5V pins (30/32)"))
    parts.append(Part("C4", "100nF", chip_named("C", "0603"), 9.9, 1.3, 90, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U4), at its +5V pin (14)"))
    parts.append(Part("R4", "680", chip_named("R", "0603"), 12.3, 15.3, 0, "r",
                      P({1: "DLY_RC", 2: "CE_PRE"}), descr="delay RC (680R x 33pF = 22 ns), gap1"))
    parts.append(Part("C5", "10uF", chip_named("C", "0805"), 12.3, 18.3, 0, "c",
                      P({1: "+5V", 2: "GND"}), descr="bulk, gap1"))
    parts.append(Part("R1", "10k", chip_named("R", "0603"), 63.6, 7.0, 0, "r",
                      P({1: "BANK_HI", 2: "+5V"}), descr="BANK_HI pull-up, below J1"))

    lcsc = {"U1": "C511135", "U2": "C141311", "U3": "C141311", "U7": "C141311",
            "U4": "C155175", "U5": "C202202", "U9": "C842290", "U10": "C30326",
            "J1": "C2763693", "R1": "C25804", "R2": "C4190", "R3": "C4190",
            "R4": "C23228", "R5": "C4190", "C7": "C1663", "C5": "C15850",
            "LED1": "C2297", "LED2": "C2296", "LED3": "C34499"}
    passive_mpn = {"R1": "0603WAF1002T5E", "R2": "0603WAF2201T5E",
                   "R3": "0603WAF2201T5E", "R4": "0603WAF6800T5E",
                   "R5": "0603WAF2201T5E", "C7": "CL10C330JB8NNNC",
                   "C5": "CL21A106KAYNNNE"}
    manufacturer = {"U1": "Infineon/Cypress Semicon", "U2": "Texas Instruments",
                    "U3": "Texas Instruments", "U7": "Texas Instruments",
                    "U4": "Texas Instruments", "U5": "Texas Instruments",
                    "U9": "Diodes Incorporated", "U10": "Texas Instruments",
                    "J1": "FG", "R1": "UNI-ROYAL", "R2": "UNI-ROYAL",
                    "R3": "UNI-ROYAL", "R4": "UNI-ROYAL", "R5": "UNI-ROYAL",
                    "C5": "Samsung Electro-Mechanics", "C7": "Samsung Electro-Mechanics",
                    "LED1": "Hubei KENTO Elec", "LED2": "Hubei KENTO Elec",
                    "LED3": "Hubei KENTO Elec"}
    for p in parts:
        p.lcsc = lcsc.get(p.ref, "C14663" if p.value == "100nF" else "")
        if not p.mpn:
            p.mpn = passive_mpn.get(p.ref, "CC0603KRX7R9BB104" if p.value == "100nF" else p.mpn)
        p.manufacturer = manufacturer.get(p.ref, "Yageo" if p.value == "100nF" else "")
        p.dnp = False
        p.hand = (not p.fp.smd) or (p.ref[0] in "UJ")
    ref_at = {"U9": (-3.0, 0.0), "U10": (3.5, 0.0),
              "C9": (2.35, 0.0), "C10": (0.0, 1.4),
              "C5": (0.0, 1.9), "R4": (2.35, 0.0),
              "C8": (2.35, 0.0), "C6": (-2.4, 0.0), "C1": (2.4, 0.0),
              "C3": (-2.35, 0.0), "C4": (2.5, 0.0),
              "U5": (-3.0, 0.0),
              "J1": (5.3, 0.0),
              "LED1": (0.0, -1.6), "R2": (0.0, -1.4),
              "LED2": (0.0, -1.6), "R3": (0.0, -1.4),
              "LED3": (0.0, -1.6), "R5": (0.0, -1.4),
              "R1": (0.0, -1.35)}
    for p in parts:
        if p.ref in ref_at:
            p.ref_at = ref_at[p.ref]
    return parts


def assign(parts):
    """Pin swapping: address bits and data bits of a static RAM are fully
    interchangeable, and a '573 is 8 identical channels.  Assign them by
    geometry so the buses nest instead of crossing.  Mutates pin maps."""
    pm = {p.ref: p for p in parts}
    u1, u2, u3 = pm["U1"], pm["U2"], pm["U3"]

    def px(part, num):
        for pd in part.fp.pads:
            if pd.num == str(num):
                return part.pad_xy(pd)[0]
        raise KeyError(num)

    # MA lines in the order they are expected to stack (top->bottom) in the
    # corridor between U2 and U3; top line -> right-most column.
    ma_tb = ["MA7", "MA4", "MA3", "MA5", "MA2", "MA6", "MA1", "MA0"]
    u2d = sorted(range(2, 10), key=lambda p: -px(u2, p))      # right->left
    for p, ma in zip(u2d, ma_tb):
        u2.pins[str(p)] = ma
        u3.pins[str(11 - p)] = ma                                 # same column

    # Row latch U2 (Q row on top): two right-most Q pins dive into the SRAM
    # body to bottom-row pins 3,4; the other six nest over the top to the
    # six top-row address pins (left-most Q -> right-most SRAM pin).
    q2 = sorted(range(12, 20), key=lambda p: px(u2, p))       # left->right
    top_addr = sorted([31, 28, 27, 26, 25, 23], key=lambda p: -px(u1, p))
    tg2 = dict(zip(q2[:6], top_addr))
    tg2[q2[6]] = 4
    tg2[q2[7]] = 3
    for q, t in tg2.items():
        ch = 19 - q
        net = "RA%d" % ch
        u2.pins[str(q)] = net
        u1.pins[str(t)] = net

    # Column latch U3 (Q row at bottom) -> bottom-row pins 5..12.
    q3 = sorted(range(12, 20), key=lambda p: -px(u3, p))      # right->left
    bot_addr = sorted(range(5, 13), key=lambda p: px(u1, p))  # left->right
    for q, t in zip(q3, bot_addr):
        ch = 19 - q
        net = "CA%d" % ch
        u3.pins[str(q)] = net
        u1.pins[str(t)] = net

    # Data.  D4..D7 come from the lower half of U41 (right) -> the DQ pins
    # at the bottom-right corner of the SRAM (+ pin 17 just above them).
    for pin, d in ((17, "D6"), (15, "D7"), (14, "D4"), (13, "D5")):
        u1.pins[str(pin)] = d
    # D0..D3 come from U38 (left) -> remaining DQ pins on the top edge.
    for pin, d in ((21, "D2"), (20, "D1"), (19, "D3"), (18, "D0")):
        u1.pins[str(pin)] = d
    return parts


SRAM_PIN_NAMES = {1: "A17", 2: "A16", 3: "A14", 4: "A12", 5: "A7", 6: "A6",
                  7: "A5", 8: "A4", 9: "A3", 10: "A2", 11: "A1", 12: "A0",
                  13: "DQ0", 14: "DQ1", 15: "DQ2", 16: "VSS", 17: "DQ3",
                  18: "DQ4", 19: "DQ5", 20: "DQ6", 21: "DQ7", 22: "~{CE}",
                  23: "A10", 24: "~{OE}", 25: "A11", 26: "A9", 27: "A8",
                  28: "A13", 29: "~{WE}", 30: "A18", 31: "A15", 32: "VCC"}


def get_design():
    parts = assign(build_parts())
    nets = {}
    for p in parts:
        for num, n in p.pins.items():
            if n:
                nets.setdefault(n, []).append((p.ref, num))
    return parts, nets
