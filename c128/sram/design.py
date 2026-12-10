"""Commodore 128 / C128D (flat motherboard, Assy 310379 / PCB 310381) 256KB SRAM module.

Replaces the sixteen 4164 (64Kx1) DRAMs in two rows of eight:
  - Back row:  U46..U53 (Bank 1, left->right, Pin 1 bottom-right, notch forward)
  - Front row: U38..U45 (Bank 0, left->right, Pin 1 bottom-right, notch forward)

Board coordinate system: mm, y down, origin = top-left pin (Pin 9) of U46.
Verified caliper measurements from Assy 310379 / PCB 310381 Rev 7:
  - CHIP_PITCH = 12.70 mm (0.500", uniform across U38..U45 and U46..U53;
    measured U38 pin 16 -> U45 pin 1 body-to-body = 95.25 mm = 7*12.70 + 6.35 mm)
  - ROW = 7.62 mm (0.300" DIP-16 row width)
  - BANK_DY = 28.20 mm (U46 pin 1 -> U38 pin 1 underside pad center-to-center)

Pin-strip strategy (Option #1 — 14x uniform 8-pin machined strips, 112 pins total):
  - U46, U53 (back corners): full 16-pin (2x 8-pin) for mechanical rigidity,
    +5V, GND, and /CAS1 (at U46.15).
  - U38, U45 (front corners): full 16-pin (2x 8-pin) for MA0..MA7, /RAS, /WE,
    /CAS0, +5V, GND, D0 (U38.14), and D7 (U45.14).
  - U39..U44 (front middle 6 chips): 1x 8-pin strip on pins 9..16 only (left
    column), picking up D1..D6 on Pin 14 (+ GND on Pin 16) while cutting total
    insertion force. Standard DIP-16 dual-wipe sockets recommended on U38..U45,
    U46, and U53; U47..U52 stay unpopulated on the motherboard.
"""
import uuid
from board import Part, P
from footprints import (dip_plug, sop32_450, tssop, sot23_5, chip_named,
                        led, jst_ph2_smd_horizontal, testpoint)

CHIP_PITCH = 0.500 * 25.4         # 12.70 mm chip-to-chip center spacing
ROW = 7.62                        # 0.300" DIP row spacing
BANK_DY = 28.20                   # U46 -> U38 row pitch (mm), bench-measured

DRAFT_MODE = False

# Board outline (99.78 x 51.40 mm; .gbrjob 99.88 x 51.50 mm < 100 mm promo tier):
# clears RP6 (left of U46/U38), RP3/RP4 (right of U53/U45), and disc caps.
BOARD = (-1.63, -2.40, 98.15, 49.00)
ROUTE_AREA = (-1.63, -2.40, 98.15, 49.00)

# Design rules (mm)
CLEARANCE = 0.15
W_SIG = 0.2
W_PWR = 0.4
VIA_D = 0.6
VIA_DRILL = 0.3
EDGE_CLR = 0.35

POWER_NETS = {"GND", "+5V"}
PLANE_POWER = True
FULL_ASSEMBLY = True

# Test points in a single horizontal row below U1 (clear above U39..U44 outlines)
TP_NETS = ["CE_PRE", "DLY", "WE_N", "A16", "A17", "GND", "+5V"]
TP_X0, TP_Y, TP_PITCH = 35.5, 22.8, 3.50

PROJECT = "c128-sram"
LIB = "c128flat_sram"
LIB_DESCR = "C128/C128D SRAM module"
SCH_NS = uuid.UUID("c128f1a0-4b11-4c22-9d33-000000000001")
PCB_NS = uuid.UUID("c128f1a0-4b11-4c22-9d33-000000000002")
PCB_TITLE = ("C128/C128D 256KB SRAM module", "1.0", "Replaces U38-U53 (16x 4164 64Kx1 DRAM)")

ALL16 = set(range(1, 17))
HALF_L16 = set(range(9, 17))      # pins 9..16 (carries DOUT Pin 14 + VSS Pin 16)

# Toggle for U39..U44 middle plugs:
#   False (default, Option #1): 1x 8-pin machined strip on pins 9..16 (112 pins total)
#   True  (Option #3):          full 16-pin DIP plugs on U39..U44 (160 pins total)
# Flipping this changes copper pads, so run a full route (`python3 build.py`, no --reuse).
FULL_MIDDLE_DIPS = False


def build_parts():
    cp = CHIP_PITCH
    parts = []

    # --- plugs into motherboard 4164 DRAM sockets ----------------------------
    # All DIP-16 plugs are rotated 180 deg so Pin 1 (square pad) is bottom-right
    # and the notch faces the front of the C128.
    parts.append(Part("P46", "U46 plug", dip_plug("DIP16_Plug_U46", ALL16, n=16),
                      ROW, 17.78, 180, "dip16", P({
                          1: None, 2: None, 3: None, 4: None, 5: None, 6: None, 7: None, 8: "+5V",
                          9: None, 10: None, 11: None, 12: None, 13: None, 14: None,
                          15: "CAS1", 16: "GND"}),
                      descr="to U46 socket (bank 1 /CAS1 anchor, full 16-pin)"))
    parts.append(Part("P53", "U53 plug", dip_plug("DIP16_Plug_U53", ALL16, n=16),
                      7 * cp + ROW, 17.78, 180, "dip16", P({
                          1: None, 2: None, 3: None, 4: None, 5: None, 6: None, 7: None, 8: "+5V",
                          9: None, 10: None, 11: None, 12: None, 13: None, 14: None,
                          15: None, 16: "GND"}),
                      descr="to U53 socket (back-right mechanical + power anchor, full 16-pin)"))

    y_front = 17.78 + BANK_DY
    parts.append(Part("P38", "U38 plug", dip_plug("DIP16_Plug_U38", ALL16, n=16),
                      ROW, y_front, 180, "dip16", P({
                          1: None, 2: None, 3: "DWE", 4: "RAS", 5: "MA0", 6: "MA2", 7: "MA1", 8: "+5V",
                          9: "MA7", 10: "MA5", 11: "MA4", 12: "MA3", 13: "MA6",
                          14: "D0", 15: "CAS0", 16: "GND"}),
                      descr="to U38 socket (bus + /CAS0 + D0, full 16-pin)"))

    for i in range(1, 7):
        ref = "P%d" % (38 + i)
        lbl = "U%d plug" % (38 + i)
        if FULL_MIDDLE_DIPS:
            pins_used = ALL16
            sym = "dip16"
            pmap = {1: None, 2: None, 3: None, 4: None, 5: None, 6: None, 7: None, 8: "+5V",
                    9: None, 10: None, 11: None, 12: None, 13: None, 14: "D%d" % i, 15: None, 16: "GND"}
            descr = "to U%d socket (D%d on pin 14; full 16-pin plug)" % (38 + i, i)
        else:
            pins_used = HALF_L16
            sym = "dip16_half"
            pmap = {9: None, 10: None, 11: None, 12: None, 13: None, 14: "D%d" % i, 15: None, 16: "GND"}
            descr = "to U%d socket (D%d on pin 14; 8-pin strip pins 9-16)" % (38 + i, i)
        parts.append(Part(ref, lbl, dip_plug("DIP16_Plug_U%d" % (38 + i), pins_used, n=16),
                          i * cp + ROW, y_front, 180, sym, P(pmap), descr=descr))

    parts.append(Part("P45", "U45 plug", dip_plug("DIP16_Plug_U45", ALL16, n=16),
                      7 * cp + ROW, y_front, 180, "dip16", P({
                          1: None, 2: None, 3: None, 4: None, 5: None, 6: None, 7: None, 8: "+5V",
                          9: None, 10: None, 11: None, 12: None, 13: None,
                          14: "D7", 15: None, 16: "GND"}),
                      descr="to U45 socket (D7 + front-right anchor, full 16-pin)"))

    # --- SRAM (centered in open bay over U48..U51) -------------------------
    sram = {1: "A17", 2: "A16", 16: "GND", 22: "CE_PRE", 24: "OE_N",
            29: "WE_N", 30: "+5V", 32: "+5V"}
    parts.append(Part("U1", "CY62148ELL-55SXIT", sop32_450(), 46.0, 14.0, 90,
                      "sram", P(sram), mpn="CY62148ELL-55SXIT",
                      descr="512K x 8 SRAM (256K used), 55ns, TTL-level inputs, SOIC-32 450mil"))

    # --- address latches -----------------------------------------------------
    parts.append(Part("U2", "74AHCT573", tssop(20), 25.5, 9.5, 90, "573",
                      P({1: "GND", 10: "GND", 11: "ROWLE", 20: "+5V"}),
                      mpn="SN74AHCT573PWR",
                      descr="row address latch, LE = RAS & DLY"))
    parts.append(Part("U3", "74AHCT573", tssop(20), 25.5, 21.0, 270, "573",
                      P({1: "GND", 10: "GND", 11: "CE_N", 20: "+5V"}),
                      mpn="SN74AHCT573PWR",
                      descr="column address latch, LE = CE_N"))

    # --- /CAS decode, guaranteed delay, write and output enables -------------
    parts.append(Part("U4", "74AHCT08", tssop(14), 15.5, 12.0, 90, "08",
                      P({1: "CAS0", 2: "CAS1", 3: "CE_PRE", 4: "CE_PRE", 5: "CE_PRE",
                         6: "CE_D", 7: "GND", 8: "CE_N", 9: "CE_D", 10: "CE_D",
                         11: "ROWLE", 12: "RAS", 13: "DLY", 14: "+5V"}),
                      mpn="SN74AHCT08PWR",
                      descr="CE_PRE = CAS0 & CAS1; CE_N = CE_PRE + 2 gates; ROWLE = RAS & DLY"))
    parts.append(Part("U5", "74LVC1G17", sot23_5(), 24.5, 3.0, 0, "1g17",
                      P({1: None, 2: "DLY_RC", 3: "GND", 4: "DLY", 5: "+5V"}),
                      mpn="SN74LVC1G17QDBVRQ1",
                      descr="Schmitt buffer: DLY = CE_PRE delayed by the RC (CMOS-driven input)"))
    parts.append(Part("U9", "74AHCT1G32", sot23_5(), 36.0, 1.5, 0, "1g32",
                      P({1: "DWE", 2: "DLY", 3: "GND", 4: "WE_N", 5: "+5V"}),
                      mpn="74AHCT1G32W5-7",
                      descr="SRAM /WE = DWE | DLY: a write starts only after the bank latch has settled"))
    parts.append(Part("U10", "74AHCT1G04", sot23_5(), 57.0, 1.5, 0, "1g04",
                      P({1: None, 2: "DWE", 3: "GND", 4: "OE_N", 5: "+5V"}),
                      mpn="SN74AHCT1G04DBVR",
                      descr="SRAM /OE = NOT DWE: outputs off during writes"))
    parts.append(Part("U7", "74AHCT573", tssop(20), 46.5, 2.2, 0, "573",
                      P({1: "GND", 2: "CAS0", 3: "BANK_HI", 4: "GND", 5: "GND", 6: "GND",
                         7: "GND", 8: "GND", 9: "GND", 10: "GND", 11: "DLY",
                         12: None, 13: None, 14: None, 15: None, 16: None, 17: None,
                         18: "A17", 19: "A16", 20: "+5V"}),
                      mpn="SN74AHCT573PWR",
                      descr="bank latch: A16 = /CAS0, A17 = BANK_HI, LE = DLY"))

    # --- test points ---------------------------------------------------------
    for k, net in enumerate(TP_NETS):
        parts.append(Part("TP%d" % (k + 1), net, testpoint(), TP_X0 + k * TP_PITCH, TP_Y, 0, "tp",
                          P({1: net}), descr="test point"))

    # --- BANK_HI from MMU riser (taller back half, opening faces -y back) ---
    parts.append(Part("J1", "BANK_HI", jst_ph2_smd_horizontal(), 75.0, 2.75, 180, "jst2_smd",
                      P({1: "BANK_HI", 2: "GND", "MP1": None, "MP2": None}),
                      mpn="PH-2AWT",
                      descr="from the MMU riser (leave open for 128K; JST PH 2-pin SMD horizontal side-entry)"))

    # --- blinkenlights (below J1 in open right-back bay, clear of U44/U45) -
    parts.append(Part("LED1", "PWR", led("0805"), 75.5, 13.8, 0, "led",
                      P({1: "GND", 2: "LED_PWR"}), mpn="KT-0805G",
                      descr="power indicator LED (green 0805, JLC basic)"))
    parts.append(Part("R2", "2.2k", chip_named("R", "0603"), 71.0, 13.8, 0, "r",
                      P({1: "LED_PWR", 2: "+5V"}),
                      descr="LED1 current limit (~1.2 mA)"))
    parts.append(Part("LED2", "WR", led("0805"), 75.5, 18.1, 0, "led",
                      P({1: "WE_N", 2: "LED_WR"}), mpn="KT-0805Y",
                      descr="write activity LED (yellow 0805, active-low /WE, JLC basic)"))
    parts.append(Part("R3", "2.2k", chip_named("R", "0603"), 71.0, 18.1, 0, "r",
                      P({1: "LED_WR", 2: "+5V"}),
                      descr="LED2 current limit (~1.3 mA)"))
    parts.append(Part("LED3", "256K", led("0805"), 75.5, 22.4, 0, "led",
                      P({1: "A17", 2: "LED_256K"}), mpn="KT-0805W",
                      descr="high-bank (banks 2/3) LED (white 0805, active-low A17, JLC basic)"))
    parts.append(Part("R5", "2.2k", chip_named("R", "0603"), 71.0, 22.4, 0, "r",
                      P({1: "LED_256K", 2: "+5V"}),
                      descr="LED3 current limit (~1.0 mA)"))

    # --- decoupling, RC delay, and BANK_HI pull-up --------------------------
    parts.append(Part("C2", "100nF", chip_named("C", "0603"), 20.8, 7.0, 90, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U2), at its +5V pin (20)"))
    parts.append(Part("C3", "100nF", chip_named("C", "0603"), 25.5, 25.9, 0, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U3), below U3"))
    parts.append(Part("C9", "100nF", chip_named("C", "0603"), 36.0, 4.7, 0, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U9), below it"))
    parts.append(Part("C10", "100nF", chip_named("C", "0603"), 57.0, 4.7, 0, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U10), below it"))
    parts.append(Part("C8", "100nF", chip_named("C", "0603"), 24.5, -0.3, 0, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U5), above it"))
    parts.append(Part("C7", "33pF", chip_named("C", "0603"), 15.5, 5.2, 0, "c",
                      P({1: "DLY_RC", 2: "GND"}), descr="delay RC, C0G, above U4"))
    parts.append(Part("C6", "100nF", chip_named("C", "0603"), 51.8, 2.2, 90, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U7), beside it"))
    parts.append(Part("C1", "100nF", chip_named("C", "0603"), 32.5, 8.5, 90, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U1), at its +5V pins (30/32)"))
    parts.append(Part("C4", "100nF", chip_named("C", "0603"), 12.2, 6.0, 90, "c",
                      P({1: "+5V", 2: "GND"}), descr="decoupling (U4), at its +5V pin (14)"))
    parts.append(Part("R4", "680", chip_named("R", "0603"), 15.5, 19.5, 0, "r",
                      P({1: "DLY_RC", 2: "CE_PRE"}), descr="delay RC (680R x 33pF = 22 ns)"))
    parts.append(Part("C5", "10uF", chip_named("C", "0805"), 15.5, 22.8, 0, "c",
                      P({1: "+5V", 2: "GND"}), descr="bulk decoupling"))
    parts.append(Part("R1", "10k", chip_named("R", "0603"), 75.0, 9.8, 0, "r",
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

    ref_at = {
        "U5": (-3.0, 0.0), "U9": (-3.0, 0.0), "U10": (3.5, 0.0),
        "C8": (2.35, 0.0), "C9": (2.35, 0.0), "C10": (2.85, 0.0),
        "C6": (-2.35, 0.0), "C1": (-2.4, 0.0), "C2": (-2.4, 0.0),
        "C3": (-2.35, 0.0), "C4": (-2.4, 0.0), "C7": (0.0, -1.4),
        "R4": (2.35, 0.0), "C5": (2.6, 0.0),
        "J1": (5.5, 0.0),
        "R1": (-2.4, 0.0),
        "LED1": (0.0, -1.55), "R2": (0.0, -1.4),
        "LED2": (0.0, -1.55), "R3": (0.0, -1.4),
        "LED3": (0.0, -1.55), "R5": (0.0, -1.4),
    }
    for p in parts:
        if p.ref in ref_at:
            p.ref_at = ref_at[p.ref]
    return parts


def assign(parts):
    """Pin swapping on U1/U2/U3 so the row/col buses nest without crossing."""
    pm = {p.ref: p for p in parts}
    u1, u2, u3 = pm["U1"], pm["U2"], pm["U3"]

    def px(part, num):
        for pd in part.fp.pads:
            if pd.num == str(num):
                return part.pad_xy(pd)[0]
        raise KeyError(num)

    ma_tb = ["MA7", "MA4", "MA3", "MA5", "MA2", "MA6", "MA1", "MA0"]
    u2d = sorted(range(2, 10), key=lambda p: -px(u2, p))
    for p, ma in zip(u2d, ma_tb):
        u2.pins[str(p)] = ma
        u3.pins[str(11 - p)] = ma

    q2 = sorted(range(12, 20), key=lambda p: px(u2, p))
    top_addr = sorted([31, 28, 27, 26, 25, 23], key=lambda p: -px(u1, p))
    tg2 = dict(zip(q2[:6], top_addr))
    tg2[q2[6]] = 4
    tg2[q2[7]] = 3
    for q, t in tg2.items():
        ch = 19 - q
        net = "RA%d" % ch
        u2.pins[str(q)] = net
        u1.pins[str(t)] = net

    q3 = sorted(range(12, 20), key=lambda p: -px(u3, p))
    bot_addr = sorted(range(5, 13), key=lambda p: px(u1, p))
    for q, t in zip(q3, bot_addr):
        ch = 19 - q
        net = "CA%d" % ch
        u3.pins[str(q)] = net
        u1.pins[str(t)] = net

    # Data bits from U38..U45 entering from the bottom corridor -> place D0..D3
    # on top or bottom naturally, and D4..D7 on the right end toward U42..U45.
    for pin, d in ((17, "D6"), (15, "D7"), (14, "D4"), (13, "D5")):
        u1.pins[str(pin)] = d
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
