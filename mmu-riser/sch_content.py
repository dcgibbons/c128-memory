"""Schematic content of the C128 / C128D / C128DCR MMU riser: symbols, sheet layout, notes
and title.  The generic writer is common/sch_writer.py."""
import design as D
from sch_writer import box_symbol, two_pin

TITLE = ("C128 / C128D / C128DCR MMU riser", "2026-12-07", "1.1",
         "Plugs into U7: stock 8722 + second 8722; BANK_HI to the SRAM module",
         "After ytmytm/c128-mmu-256k-exp (Makela/Pessi 256K expansion); discrete 74AHCT/ACT remap")


def build_symbols():
    syms = {}
    n = D.MMU_PIN_NAMES
    left = [(str(k), n[k], "passive") for k in [2, 16, 17] + list(range(18, 34))]
    left += [None] + [(str(k), n[k], "passive") for k in range(43, 49)]
    right = [(str(k), n[k], "passive") for k in range(3, 16)]
    right += [None] + [(str(k), n[k], "passive") for k in range(35, 43)]
    syms["mmu"] = box_symbol("MOS_8722_MMU", "U", left, right,
                             top=[("1", "VDD", "power_in")], bottom=[("34", "VSS", "power_in")],
                             width=20.32, descr="MOS 8722 memory management unit")
    left = [(str(k), n[k], "passive") for k in range(1, 2)] + [None]
    left += [(str(k), n[k], "passive") for k in range(2, 25)]
    right = [(str(k), n[k], "passive") for k in range(48, 34, -1)]
    right += [("34", n[34], "passive"), None]
    right += [(str(k), n[33], "passive") for k in range(33, 24, -1)]
    # Fix right list pin names properly:
    right = [(str(k), n[k], "passive") for k in range(48, 34, -1)]
    right += [("34", n[34], "passive"), None]
    right += [(str(k), n[k], "passive") for k in range(33, 24, -1)]
    syms["plug48"] = box_symbol("Plug_DIP48_MMU_Socket", "P", left, right, width=20.32,
                                descr="Machined pins into the C128 MMU socket U7")

    # 74AHCT04 (hex inverter)
    left = [("1", "1A", "input"), ("3", "2A", "input"), ("5", "3A", "input"),
            ("9", "4A", "input"), ("11", "5A", "input"), ("13", "6A", "input")]
    right = [("2", "1Y", "output"), ("4", "2Y", "output"), ("6", "3Y", "output"),
             ("8", "4Y", "output"), ("10", "5Y", "output"), ("12", "6Y", "output")]
    syms["04"] = box_symbol("74AHCT04", "U", left, right, top=[("14", "VCC", "power_in")],
                            bottom=[("7", "GND", "power_in")], width=10.16,
                            descr="Hex inverter")

    # 74ACT153 (dual 4:1 mux)
    left = [("14", "A", "input"), ("2", "B", "input"), None,
            ("1", "1~{G}", "input"), ("6", "1C0", "input"), ("5", "1C1", "input"),
            ("4", "1C2", "input"), ("3", "1C3", "input"), None,
            ("15", "2~{G}", "input"), ("10", "2C0", "input"), ("11", "2C1", "input"),
            ("12", "2C2", "input"), ("13", "2C3", "input")]
    right = [None, None, None, None, None, ("7", "1Y", "output"), None, None, None,
             None, None, ("9", "2Y", "output"), None, None]
    syms["153"] = box_symbol("74ACT153", "U", left, right, top=[("16", "VCC", "power_in")],
                             bottom=[("8", "GND", "power_in")], width=12.7,
                             descr="Dual 4-line to 1-line data selector/multiplexer")

    # 74AHCT125 (quad 3-state buffer)
    left = [("1", "1~{OE}", "input"), ("2", "1A", "input"), None,
            ("4", "2~{OE}", "input"), ("5", "2A", "input"), None,
            ("10", "3~{OE}", "input"), ("9", "3A", "input"), None,
            ("13", "4~{OE}", "input"), ("12", "4A", "input")]
    right = [None, ("3", "1Y", "tri_state"), None,
             None, ("6", "2Y", "tri_state"), None,
             None, ("8", "3Y", "tri_state"), None,
             None, ("11", "4Y", "tri_state")]
    syms["125"] = box_symbol("74AHCT125", "U", left, right, top=[("14", "VCC", "power_in")],
                             bottom=[("7", "GND", "power_in")], width=12.7,
                             descr="Quad 3-state bus buffer")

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
    "P1": (45.72, 106.68), "U1": (134.62, 106.68), "U2": (223.52, 106.68),
    "U6": (294.64, 58.42), "U3": (345.44, 68.58),
    "U4": (294.64, 134.62), "U5": (345.44, 134.62),
    "R1": (294.64, 187.96), "J1": (335.28, 190.5),
    "R2": (368.3, 182.88), "LED1": (368.3, 198.12),
    "C1": (294.64, 236.22), "C2": (309.88, 236.22), "C3": (325.12, 236.22),
    "C4": (340.36, 236.22), "C5": (355.6, 236.22), "C6": (370.84, 236.22),
    "C7": (386.08, 236.22),
}

NOTES = """C128 / C128D / C128DCR MMU RISER v1.1 - plugs into the 8722 MMU socket U7; adds a second 8722 for 256 KB

HOW IT WORKS
 - P1 plugs into U7.  U1 holds the computer's own 8722, every pin passed straight through.
 - U2 is a second 8722 on the same bus.  Its data bits D0/D6 come from U3-U6 so that its
   bank bit follows the CPU's 256K bank bit; its ~CAS1 output then means "banks 2/3".
   That output, BANK_HI, goes through R1 and J1 to the SRAM module, which does the rest of
   the bank decoding.  Nothing else is wired to the motherboard.
 - Discrete 74AHCT/ACT remap (checked against all 512 input states by check_logic.py):
     U6 (74AHCT04): A0_N, A3_N
     U3 (74ACT153): SEL_D0 = 1 at $xxx8/$xxxA (P0H/P1H), SEL_D6 = 1 at $xxx5/$xxx7/$xxx9 (MCR/P0L/P1L)
     U4 (74ACT153): D0X_PRE = SEL_D0 ? D1 : D0 ; D6X_PRE = SEL_D6 ? D6 : D7
     U5 (74AHCT125): drives D0X/D6X only while R/~W is low, so U2 never fights on register reads.
 - U2's D1-D5/D7 share the bus with U1; U2's other outputs (TA8-15, ~CAS0, MS0-3, ~Z80EN, ~FSDIR) are open.
 - LED1 (green 0805): +5V power indicator.

INSTALL: 100% of SMD parts (U3-U6, J1, LED1, passives) are JLC-assembled.
Solder P1's machined pins from the TOP first (using a spare DIP-48 socket as a jig),
then align the four 24-pin single-row machined female strips on an 8722 and solder U2 before U1 from the bottom.
Move the 8722 from U7 to U1; fit a matching-revision second 8722 in U2.
Cable J1 to the SRAM module's J1 (JST-PH 2-pin, pin 1 = BANK_HI, pin 2 = GND)."""


def decorate(sh):
    sh.flag(401.32, 236.22, 180)
    sh.power("+5V", 401.32, 236.22)
    sh.flag(411.48, 231.14, 0)
    sh.power("GND", 411.48, 231.14)
    sh.text(NOTES, 30.48, 205.74, 1.27)
    sh.text("Decoupling: C1 U1, C2 U2, C3 U3, C5 U4, C6 U6, C7 U5, C4 bulk.  100% JLC SMD assembly; only P1/U1/U2 DIP-48 hardware is hand-soldered.", 254.0, 254.0)
