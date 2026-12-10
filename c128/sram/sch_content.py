"""Schematic content of the C128/C128D flat SRAM module."""
import design as D
from sch_writer import box_symbol, two_pin

TITLE = ("C128/C128D 256KB SRAM module", "2026-12-09", "1.0",
         "Replaces U38-U53 (16x 4164 64Kx1 DRAM) in the flat Commodore 128 and plastic C128D",
         "CY62148ELL-55SXIT SRAM (IS61C5128AS-25 fallback), 74AHCT573 latches, RC-timed /CAS decode, 3x status LEDs")


DRAM4164_PIN_NAMES = {
    1: "NC", 2: "DIN", 3: "~{W}", 4: "~{RAS}", 5: "A0", 6: "A2", 7: "A1", 8: "VCC",
    9: "A7", 10: "A5", 11: "A4", 12: "A3", 13: "A6", 14: "DOUT", 15: "~{CAS}", 16: "VSS",
}


def build_symbols():
    syms = {}
    dram = DRAM4164_PIN_NAMES
    left = [(str(k), dram[k], "passive") for k in range(1, 9)]
    right = [(str(k), dram[k], "passive") for k in range(16, 8, -1)]
    syms["dip16"] = box_symbol("DRAM_Socket_4164", "P", left, right, width=12.7,
                               descr="Full 16-pin plug into original 4164 64Kx1 DRAM socket")
    half_right = [(str(k), dram[k], "passive") for k in range(16, 8, -1)]
    syms["dip16_half"] = box_symbol("DRAM_Socket_4164_Half", "P", [], half_right, width=10.16,
                                    descr="Single 8-pin strip (pins 9-16) into 4164 DRAM socket")
    sp = D.SRAM_PIN_NAMES
    addr_order = [12, 11, 10, 9, 8, 7, 6, 5, 27, 26, 23, 25, 4, 28, 3, 31, 2, 1]
    left = [(str(p), sp[p], "input") for p in addr_order]
    right = [(str(p), sp[p], "bidirectional") for p in (13, 14, 15, 17, 18, 19, 20, 21)]
    right += [None, ("22", sp[22], "input"), ("30", sp[30], "input"), None,
              ("24", sp[24], "input"), ("29", sp[29], "input")]
    syms["sram"] = box_symbol("CY62148ELL", "U", left, right,
                              top=[("32", "VCC", "power_in")], bottom=[("16", "VSS", "power_in")],
                              width=17.78, descr="512K x 8 static RAM (CY62148ELL-55SXIT, SOIC-32)")
    left = [(str(2 + k), "D%d" % k, "input") for k in range(8)] + [None, ("11", "LE", "input"),
                                                                   ("1", "~{OE}", "input")]
    right = [(str(19 - k), "Q%d" % k, "tri_state") for k in range(8)]
    syms["573"] = box_symbol("74AHCT573", "U", left, right, top=[("20", "VCC", "power_in")],
                             bottom=[("10", "GND", "power_in")], width=12.7,
                             descr="Octal D-type transparent latch, 3-state")
    left = [("1", "1A", "input"), ("2", "1B", "input"), None, ("4", "2A", "input"),
            ("5", "2B", "input"), None, ("9", "3A", "input"), ("10", "3B", "input"), None,
            ("12", "4A", "input"), ("13", "4B", "input")]
    right = [None, ("3", "1Y", "output"), None, None, ("6", "2Y", "output"), None, None,
             ("8", "3Y", "output"), None, None, ("11", "4Y", "output")]
    syms["08"] = box_symbol("74AHCT08", "U", left, right, top=[("14", "VCC", "power_in")],
                            bottom=[("7", "GND", "power_in")], width=10.16,
                            descr="Quad 2-input AND")
    syms["1g32"] = box_symbol("74AHCT1G32", "U", [("1", "A", "input"), ("2", "B", "input")],
                              [None, ("4", "Y", "output")], top=[("5", "VCC", "power_in")],
                              bottom=[("3", "GND", "power_in")], width=10.16,
                              descr="Single 2-input OR")
    syms["1g17"] = box_symbol("74LVC1G17", "U", [("1", "NC", "no_connect"), ("2", "A", "input")],
                              [None, ("4", "Y", "output")], top=[("5", "VCC", "power_in")],
                              bottom=[("3", "GND", "power_in")], width=10.16,
                              descr="Single Schmitt-trigger buffer")
    syms["1g04"] = box_symbol("74AHCT1G04", "U", [("1", "NC", "no_connect"), ("2", "A", "input")],
                              [None, ("4", "Y", "output")], top=[("5", "VCC", "power_in")],
                              bottom=[("3", "GND", "power_in")], width=10.16,
                              descr="Single inverter")
    syms["tp"] = box_symbol("TestPoint", "TP", [("1", "1", "passive")], [], width=2.54,
                            descr="test point")
    syms["jst2_smd"] = box_symbol("Conn_JST_PH_2_SMD", "J",
                                  [("1", "Pin_1", "passive"), ("2", "Pin_2", "passive")],
                                  [("MP1", "MP", "passive"), ("MP2", "MP", "passive")],
                                  width=7.62, descr="JST PH 2-pin SMD horizontal header (PH-2AWT)")
    syms["r"] = two_pin("R", "R", "R")
    syms["c"] = two_pin("C", "C", "C")
    syms["led"] = two_pin("LED", "D", "LED")
    return syms


def sym_key(part):
    return part.sym


LAYOUT = {   # ref -> (x, y) on A3 sheet, all on 2.54 grid
    "P38": (45.72, 66.04), "P46": (45.72, 129.54), "P45": (45.72, 187.96), "P53": (45.72, 241.3),
    "P39": (91.44, 58.42), "P40": (91.44, 96.52), "P41": (91.44, 134.62),
    "P42": (91.44, 172.72), "P43": (91.44, 210.82), "P44": (91.44, 248.92),
    "U2": (147.32, 71.12), "U3": (147.32, 152.4),
    "U1": (248.92, 124.46), "U4": (342.9, 66.04),
    "R4": (325.12, 121.92), "C7": (340.36, 129.54), "U5": (365.76, 119.38),
    "U9": (203.2, 205.74), "U10": (248.92, 205.74), "U7": (284.48, 210.82),
    "J1": (350.52, 165.1), "R1": (378.46, 162.56),
    "R2": (294.64, 144.78), "LED1": (294.64, 160.02),
    "R3": (304.8, 144.78), "LED2": (304.8, 160.02),
    "R5": (314.96, 144.78), "LED3": (314.96, 160.02),
    "TP1": (320.04, 190.5), "TP2": (335.28, 190.5), "TP3": (350.52, 190.5),
    "TP4": (365.76, 190.5), "TP5": (381.0, 190.5), "TP6": (396.24, 190.5),
    "TP7": (411.48, 190.5),
    "C1": (124.46, 238.76), "C2": (139.7, 238.76), "C3": (154.94, 238.76),
    "C4": (170.18, 238.76), "C5": (185.42, 238.76), "C6": (200.66, 238.76),
    "C8": (215.9, 238.76), "C9": (231.14, 238.76), "C10": (246.38, 238.76),
}


NOTES = """C128 / C128D 256 KB SRAM MODULE v1.0 - replaces U38..U53 (16x 4164 64Kx1 DRAM) on Assy 310379 / PCB 310381

HOW IT WORKS
 - Bank 0 is U38..U45 (~CAS0, front row, D0..D7); Bank 1 is U46..U53 (~CAS1, back row).
   On the C128 motherboard, each 4164's DIN (pin 2) and DOUT (pin 14) are tied together.
 - U4: CE_PRE = CAS0 & CAS1 = SRAM ~CE (fast reads, write ends 1 gate after ~CAS rises).
   CE_N = CE_PRE + 2 gates closes column latch U3.  ROWLE = RAS & DLY drives row latch U2.
 - DLY = CE_PRE delayed by R4/C7 (680R x 33pF) and Schmitt buffer U5 (>= ~13 ns per edge).
 - U7 bank latch: A16 = ~CAS0 (high = bank 1), A17 = BANK_HI (low = banks 2/3), LE = DLY.
 - U9: ~WE = DWE | DLY; U10: ~OE = NOT DWE.
 - LED1 (PWR, green), LED2 (WR, yellow, active-low ~WE), LED3 (256K, white, active-low A17).
 - TP1-TP7: CE_PRE (~CE), DLY, ~WE, A16, A17, GND, +5V.

STOCK C128 = 128 KB (banks 0/1).  Banks 2/3 need the shared C128 MMU riser v1.1 on U7 (fits under
the keyboard with RF shield removed): BANK_HI arrives on J1.  Leave J1 open for 128K.

SRAM: CY62148ELL-55SXIT (512Kx8, 55ns, VIH 2.2 V min, JLC turnkey).  IS61C5128AS-25QLI drop-in fallback.
PHYSICAL: 14x intact 8-pin machined strips (U38,U45,U46,U53 full 16-pin; U39..U44 pins 9-16 only).
Dual-wipe DIP-16 sockets recommended on U38..U45, U46, U53 (U47..U52 stay unpopulated). RF shield removed."""


def decorate(sh):
    sh.flag(124.46, 264.16, 180)
    sh.power("+5V", 124.46, 264.16)
    sh.flag(124.46, 274.32, 0)
    sh.power("GND", 124.46, 274.32)
    sh.text(NOTES, 182.88, 15.0, 1.27)
    sh.text("Decoupling: C1 U1, C2 U2, C3 U3, C4 U4, C6 U7, C8 U5, C9 U9, C10 U10, C5 bulk.  100% JLC SMD assembly (only pin strips hand-soldered).", 124.46, 254.0)
