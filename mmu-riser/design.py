"""C128 / C128D / C128DCR MMU riser -- single source of truth for the design.

Plugs into the 8722 MMU socket (U7) and carries the stock 8722 plus a second
8722 that tracks the 256K bank bits.  The second MMU's /CAS1 output says
"banks 2/3"; it leaves on J1 as BANK_HI for the SRAM module, which does the
rest of the bank decoding.  Nothing else is wired to the motherboard.

Based on ytmytm's c128-mmu-256k-exp (after Marko Makela and Pekka Pessi):
the three DIP-48 footprints are interleaved on 6.35 mm offsets exactly as
on his board, which is proven to fit between the SID and the power socket
of a C128DCR.  Board coordinates: mm, y down, origin = top-left corner of
the board.

Second-MMU data remap (v1.1: 100% JLC-assembled discrete 74AHCT/ACT SMD logic,
replacing the v1.0 socketed ATF16V8B GAL -- checked by check_logic.py against
all 512 input combinations):
  D6 into MMU2 = CPU D6 at $xxx5 (MCR), $xxx7 (P0L), $xxx9 (P1L), else D7
  D0 into MMU2 = CPU D1 at $xxx8/$xxxA (P0H/P1H), else D0
P0L/P1L are passed unremapped (they hold page numbers, which must match the
stock MMU), and U5 (74AHCT125) drives D0X/D6X only during writes (/OE = RW).
"""
import uuid
from board import Part, P
from footprints import dip_plug, tssop, chip_named, led, jst_ph2_smd_horizontal

# --- board -------------------------------------------------------------------
BOARD = (0.0, 0.0, 39.37, 75.0)
ROUTE_AREA = BOARD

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

# Project identity (file names, KiCad library name, UUID namespaces)
PROJECT = "c128-mmu-riser"
LIB = "c128mmu"
LIB_DESCR = "C128 / C128D / C128DCR MMU riser"
SCH_NS = uuid.UUID("4f6a1c2d-7e3b-4a59-9c21-c128d5a0d003")
PCB_NS = uuid.UUID("9b2e5d71-0c4f-4e86-a3d7-c128d5a0d004")
PCB_TITLE = ("C128 / C128D / C128DCR MMU riser", "1.1", "Stock 8722 + second 8722 for 256K banks; discrete 74AHCT/ACT remap")

# --- the three DIP-48 positions (pin 1 of each, rotated 180: pins 1-24 run up
# the right column, 25-48 down the left column) ----------------------------
ROW48 = 15.24
PIN1_Y = 60.95
PLUG_X = 24.135        # P1: machined pins into the motherboard's U7 socket
MMU1_X = 17.785        # U1: socket for the stock 8722
MMU2_X = 36.835        # U2: socket for the second 8722

MMU_PIN_NAMES = {
    1: "VDD", 2: "~{RESET}", 3: "TA15", 4: "TA14", 5: "TA13", 6: "TA12", 7: "TA11",
    8: "TA10", 9: "TA9", 10: "TA8", 11: "~{CAS1}", 12: "~{CAS0}", 13: "MS2/~{IOSEL}",
    14: "MS1", 15: "MS0", 16: "AEC", 17: "MUX", 18: "A0", 19: "A1", 20: "A2", 21: "A3",
    22: "A5/A4", 23: "A7/A6", 24: "A8", 25: "A9", 26: "A10", 27: "A11", 28: "A12",
    29: "A13", 30: "A14", 31: "A15", 32: "R/~{W}", 33: "PHI_IN", 34: "VSS", 35: "D0",
    36: "D1", 37: "D2", 38: "D3", 39: "D4", 40: "D5", 41: "D6", 42: "D7",
    43: "~{Z80EN}", 44: "~{FSDIR}", 45: "~{GAME}", 46: "~{EXROM}", 47: "MS3", 48: "40/~{80}"}

MMU_NETS = {
    1: "+5V", 2: "RESET", 3: "TA15", 4: "TA14", 5: "TA13", 6: "TA12", 7: "TA11", 8: "TA10",
    9: "TA9", 10: "TA8", 11: "GCAS1", 12: "GCAS0", 13: "MS2", 14: "MS1", 15: "MS0",
    16: "AEC", 17: "MUX", 18: "A0", 19: "A1", 20: "A2", 21: "A3", 22: "A5A4", 23: "A7A6",
    24: "A8", 25: "A9", 26: "A10", 27: "A11", 28: "A12", 29: "A13", 30: "A14", 31: "A15",
    32: "RW", 33: "PHI", 34: "GND", 35: "D0", 36: "D1", 37: "D2", 38: "D3", 39: "D4",
    40: "D5", 41: "D6", 42: "D7", 43: "Z80EN", 44: "FSDIR", 45: "GAME", 46: "EXROM",
    47: "MS3", 48: "4080"}

MMU2_NETS = dict(MMU_NETS)
for _p in (3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 43, 44, 47):
    MMU2_NETS[_p] = None
MMU2_NETS[11] = "CAS1_HI"
MMU2_NETS[35] = "D0X"
MMU2_NETS[41] = "D6X"

ALL48 = set(range(1, 49))


def build_parts():
    parts = []
    plug = dip_plug("DIP48_Plug_U7", ALL48, n=48, row=ROW48, pad=1.5, drill=0.9, silk=False,
                    descr="DIP-48 plug (machined pin strips) into the C128DCR MMU socket U7")
    sock = dip_plug("DIP48_Socket", ALL48, n=48, row=ROW48, pad=1.6, drill=1.0,
                    descr="DIP-48 600mil from 2x 24-pin single-row machined female strips (1.0mm drill)",
                    notch=0.45)
    parts.append(Part("P1", "to U7 socket", plug, PLUG_X, PIN1_Y, 180, "plug48",
                      P(MMU_NETS), descr="machined pins into the motherboard MMU socket U7"))
    parts.append(Part("U1", "8722 (stock)", sock, MMU1_X, PIN1_Y, 180, "mmu",
                      P(MMU_NETS), mpn="MOS 8722", descr="the computer's own MMU, moved from U7"))
    parts.append(Part("U2", "8722 (second)", sock, MMU2_X, PIN1_Y, 180, "mmu",
                      P(MMU2_NETS), mpn="MOS 8722",
                      descr="second MMU: tracks the 256K bank bits, /CAS1 = banks 2/3"))

    # --- second-MMU data remap: discrete 74AHCT/ACT SMD logic -----------------
    # U6: inverts A0 and A3 for U3's 4:1 address decoder muxes.
    # Unused inputs (5,9,11,13) tie to GND on the GND side (5 next to 7) and
    # to A0 on the right side (9,11,13) so pin 14 (+5V) has no crowded power neighbor.
    parts.append(Part("U6", "74AHCT04", tssop(14), 14.8, 65.5, 0, "04",
                      P({1: "A0", 2: "A0_N", 3: "A3", 4: "A3_N",
                         5: "GND", 6: None, 7: "GND", 8: None, 9: "A0", 10: None,
                         11: "A0", 12: None, 13: "A0", 14: "+5V"}),
                      mpn="SN74AHCT04PWR",
                      descr="hex inverter: A0_N, A3_N for register address decode"))
    # U3: decodes A3..A0 into SEL_D0 ($xxx8/$xxxA) and SEL_D6 ($xxx5/$xxx7/$xxx9).
    parts.append(Part("U3", "74ACT153", tssop(16), 26.2, 65.5, 0, "153",
                      P({1: "A0", 2: "A1", 3: "GND", 4: "A3", 5: "GND", 6: "A3", 7: "SEL_D0", 8: "GND",
                         9: "SEL_D6", 10: "A3", 11: "A3_N", 12: "GND", 13: "A3_N", 14: "A2",
                         15: "A0_N", 16: "+5V"}),
                      mpn="SN74ACT153PWR",
                      descr="dual 4:1 mux address decoder -> SEL_D0, SEL_D6"))
    # U4: dual 2:1 data mux (D0/D1 selected by SEL_D0; D7/D6 selected by SEL_D6).
    # Enables /1G,/2G tie to RW (active low during writes when U5 drives the bus),
    # keeping pin 15 off GND so pin 16 (+5V) has no adjacent opposite-rail via.
    parts.append(Part("U4", "74ACT153", tssop(16), 14.8, 71.7, 0, "153",
                      P({1: "RW", 2: "SEL_D0", 3: "D1", 4: "D1", 5: "D0", 6: "D0", 7: "D0X_PRE", 8: "GND",
                         9: "D6X_PRE", 10: "D7", 11: "D6", 12: "D7", 13: "D6", 14: "SEL_D6",
                         15: "RW", 16: "+5V"}),
                      mpn="SN74ACT153PWR",
                      descr="dual 4:1 mux data selector -> D0X_PRE, D6X_PRE"))
    # U5: tri-state bus driver; drives D0X/D6X only during writes (/OE = RW).
    # Uses channels 1 (1..3) and 4 (13,12,11) so pin 13 (/4OE = RW) separates
    # pin 14 (+5V) from adjacent +5V pins, and disabled inputs 2A/3A tie to RW.
    parts.append(Part("U5", "74AHCT125", tssop(14), 26.2, 71.7, 0, "125",
                      P({1: "RW", 2: "D0X_PRE", 3: "D0X", 4: "+5V", 5: "RW", 6: None, 7: "GND",
                         8: None, 9: "RW", 10: "+5V", 11: "D6X", 12: "D6X_PRE", 13: "RW", 14: "+5V"}),
                      mpn="74AHCT125T14-13",
                      descr="quad tri-state buffer: D0X/D6X driven only when R/W is low"))

    # --- BANK_HI out (SMD horizontal side-entry JST-PH 2-pin) ----------------
    parts.append(Part("R1", "100", chip_named("R", "0603"), 9.2, 63.7, 0, "r",
                      P({1: "BANK_HI", 2: "CAS1_HI"}), descr="series resistor for the cable"))
    parts.append(Part("J1", "BANK_HI", jst_ph2_smd_horizontal(), 5.05, 69.8, 270, "jst2_smd",
                      P({1: "BANK_HI", 2: "GND", "MP1": None, "MP2": None}),
                      mpn="PH-2AWT",
                      descr="to the SRAM module J1 (JST PH 2-pin cable, SMD horizontal side-entry)"))

    # --- PWR blinkenlight (JLC Basic Green 0805 LED + Basic 2.2k 0603) -------
    parts.append(Part("LED1", "PWR", led("0805"), 36.2, 69.8, 90, "led",
                      P({1: "GND", 2: "LED_PWR"}), mpn="KT-0805G",
                      descr="power indicator LED (green 0805, JLC basic)"))
    parts.append(Part("R2", "2.2k", chip_named("R", "0603"), 36.2, 73.2, 0, "r",
                      P({1: "LED_PWR", 2: "+5V"}),
                      descr="LED1 current limit (~1.2 mA)"))

    # --- decoupling ----------------------------------------------------------
    caps = [("C1", 2.4, 63.7, 0, "100nF"),      # U1 (stock MMU)
            ("C2", 36.2, 63.6, 0, "100nF"),     # U2 (second MMU)
            ("C6", 20.4, 65.5, 90, "100nF"),    # U6 (74AHCT04)
            ("C3", 32.0, 64.6, 90, "100nF"),    # U3 (74ACT153 addr)
            ("C5", 20.4, 71.7, 90, "100nF"),    # U4 (74ACT153 data)
            ("C7", 32.0, 71.2, 90, "100nF"),    # U5 (74AHCT125)
            ("C4", 36.2, 66.4, 0, "10uF")]      # bulk
    for ref, x, y, r, v in caps:
        parts.append(Part(ref, v, chip_named("C", "0805" if v == "10uF" else "0603"),
                          x, y, r, "c", P({1: "+5V", 2: "GND"}), descr="decoupling"))

    lcsc = {"U3": "C49329461", "U4": "C49329461", "U5": "C176917", "U6": "C8190",
            "J1": "C2763693", "R1": "C22775", "R2": "C4190", "C4": "C15850",
            "LED1": "C2297"}
    passive_mpn = {"R1": "0603WAF1000T5E", "R2": "0603WAF2201T5E",
                   "C4": "CL21A106KAYNNNE"}
    manufacturer = {"U1": "MOS Technology", "U2": "MOS Technology",
                    "U3": "Texas Instruments", "U4": "Texas Instruments",
                    "U5": "Diodes Incorporated", "U6": "Texas Instruments",
                    "J1": "FG", "R1": "UNI-ROYAL", "R2": "UNI-ROYAL",
                    "C4": "Samsung Electro-Mechanics", "LED1": "Hubei KENTO Elec"}
    for p in parts:
        p.lcsc = lcsc.get(p.ref, "C14663" if p.value == "100nF" else "")
        if not p.mpn:
            p.mpn = passive_mpn.get(p.ref, "CC0603KRX7R9BB104" if p.value == "100nF" else p.mpn)
        p.manufacturer = manufacturer.get(p.ref, "Yageo" if p.value == "100nF" else "")
        p.dnp = False
        p.hand = (not p.fp.smd) or (p.ref[0] in "UJ")
    ref_at = {"C1": (2.35, 0.0), "R1": (-2.35, 0.0),
              "C2": (0.0, 1.4), "C4": (-2.5, 0.0), "R2": (-2.35, 0.0),
              "LED1": (0.0, -1.75),
              "C6": (2.25, 0.0), "C5": (-2.25, 0.0),
              "C3": (0.3, 1.55), "C7": (2.35, 0.0),
              "J1": (0.0, 0.0)}
    for p in parts:
        if p.ref in ref_at:
            p.ref_at = ref_at[p.ref]
    return parts


def get_design():
    parts = build_parts()
    nets = {}
    for p in parts:
        for pin, net in p.pins.items():
            if net:
                nets.setdefault(net, []).append((p.ref, pin))
    return parts, nets
