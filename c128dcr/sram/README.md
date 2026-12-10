# C128DCR 256 KB SRAM module, v1.1

A drop-on replacement for the four main-memory DRAMs (U38–U41, 41464/41254
64K×4) of the Commodore 128DCR, built around one CY62148ELL-55SXIT static RAM
(512K×8, 256 KB of it used; `IS61C5128AS-25QLI` is a pin-for-pin drop-in
fallback).

**C128DCR only.** The flat C128 and the plastic C128D have a different RAM
layout, and in the flat C128 the keyboard leaves no room for a board at this
height.

* Stock C128: uses banks 0/1 (128 KB), exactly like the original DRAM.
* With the [MMU riser](../../mmu-riser/) (second 8722 MMU) plugged into J1 with a
  JST-PH 2-pin cable, all 256 KB are usable. No other wiring and no
  motherboard modifications.

**Changes in v1.1 (from v1.0 hardware-verified build):**
* **100% JLC SMD turnkey assembly:** `U1` switched to LCSC-stocked
  `CY62148ELL-55SXIT` (`C511135`, SOIC-32) and `J1` switched to SMD horizontal
  side-entry `PH-2AWT` (`C2763693`) on a `+8.9 mm` right-side extension past `U41`
  (`74.9 × 31.32 mm` outline — keeps the exact v1.0 `31.32 mm` height so it clears
  both `U36` behind and the chassis front steel lip in front, with the exact same v1.0
  cable exit). Only the `P1`/`P4` pin strips are hand-soldered.
* **Full 18-pin `P4` (`U41`):** no more cutting/soldering partial pin strips
  (two intact 9-pin strips each at `P1` and `P4`).
* **Status LEDs (`LED1–LED3`):** 3× JLC Basic 0805 LEDs (`PWR` green, `WR`
  yellow on `/WE`, `256K` white on `A17`) at ~1 mA each, stacked cleanly below
  `J1` in the right wing so the `U41` (`P4`) pins stay completely clear.
* **High-stock `U5`:** updated `SN74LVC1G17` from low-stock `C7836` to TI
  `SN74LVC1G17QDBVRQ1` (`C202202`).
* **Bend-free removal:** recommend **dual-wipe DIP-18 sockets** on the
  motherboard instead of rigid machined sockets (cuts extraction force ~3× and
  prevents bending pins during removal).

Only the generator is kept in git. `kicad/`, `docs/` and `fab/` are build
outputs: run `pip install -r ../../requirements.txt` and then `python3 build.py`
in this folder to create them (see "Rebuilding").

```
build.py, design.py, sch_content.py   this board (shared code is in ../../common)
kicad/            KiCad 9 project (zones filled; ERC/DRC clean)
docs/             previews (pcb_*.png, schematic_preview.png) and bom.csv
fab/              Gerbers + drill (zip), jlc-bom.csv / jlc-cpl.csv, schematic PDF,
                  1:1 fit-check PDF, KiCad erc.rpt / drc.rpt
```

## How it works

The C128 drives the DRAM with a multiplexed address: `MA0-7` carries the row
address when `/RAS` falls and the column address when `/CAS` falls. Bank 0 is
selected by `/CAS0` (U38/U39) and bank 1 by `/CAS1` (U40/U41). The module turns
that back into a flat 18-bit address:

| Part | Function |
|---|---|
| U4 74AHCT08 | `CE_PRE = CAS0 & CAS1`: the SRAM's `/CE` (one gate). `CE_N` = CE_PRE + 2 gates (column-latch LE). `ROWLE = RAS & DLY` (row-latch LE) |
| R4, C7, U5 74LVC1G17Q | `DLY` = CE_PRE through 680 Ω / 33 pF into a Schmitt buffer: both edges lag CE_PRE by a delay set by the RC and U5's datasheet thresholds, not by gate speeds |
| U7 74AHCT573 | **bank latch** (2 of 8 channels): `A16 = /CAS0` (high = bank 1), `A17 = BANK_HI` (low = banks 2/3), LE = `DLY`. TTL-level inputs take `/CAS0` (74F32 output) and `BANK_HI` (8722 NMOS output) directly |
| U2 74AHCT573 | **row latch**, LE = `RAS & DLY`: closes when `/RAS` falls and stays closed until after the SRAM is deselected |
| U3 74AHCT573 | **column latch**, LE = `CE_N` |
| U9 74AHCT1G32 | SRAM `/WE = DWE \| DLY`: a write can only start once A16/A17 have settled |
| U10 74AHCT1G04 | SRAM `/OE = NOT DWE`: the SRAM drives the bus only on reads |
| J1 + R1 | `BANK_HI` from the MMU riser (its second MMU's `/CAS1`). R1 pulls it high: with nothing plugged in the board is a plain 128 KB module |
| U1 CY62148ELL-55SXIT | 512K×8 SRAM, 256K used (pin 1 = A17, pin 30 = A18 held high) |
| LED1–LED3 + R2, R3, R5 | Status LEDs: `PWR` (green, `+5V`), `WR` (yellow, active-low `/WE`), `256K` (white, active-low `A17`) |
| TP1–TP7 | test points: CE_PRE (`/CE`), DLY, `/WE`, A16, A17, GND, +5V |

RAS-only refresh never asserts a `/CAS`, so the SRAM ignores refresh cycles.

Address and data lines are deliberately permuted between the latches and the
SRAM to make the routing clean. A static RAM doesn't care which pin is which
address or data bit, as long as the mapping never changes.

### Timing, from datasheet limits

The bank bit A16 comes from `/CAS0` itself, so it changes at the same moment
the cycle starts. Two things must happen in order, with guaranteed margins
rather than typical gate delays:

* the bank latch must close only after `/CAS0` has reached it (setup 3.5 ns);
* a write must start only after A16 has reached the SRAM (latch D→Q up to
  ≈10 ns).

Both use `DLY`. With τ = 680 Ω × (33 pF + input capacitance), R ±1 %, C ±5 %
(τ ≈ 21–29 ns), and U5's thresholds at 4.5–5.5 V (falling 1.51–2.4 V, rising
2.19–3.33 V, TI SN74LVC1G17 datasheet):

| Event | Min | Max | Needs |
|---|---|---|---|
| DLY falls after CE_PRE falls | ≈13 ns | ≈37 ns (+ U5 delay) | — |
| bank latch closes after `/CAS` falls | ≈15 ns | ≈50 ns | ≥ 3.5 ns setup |
| write starts (`/WE` falls) after `/CAS` falls | ≈16 ns | ≈55 ns | ≥ A16 settled (≈10 ns) |
| latches re-open after `/CE` rises | ≈11 ns | ≈46 ns | after the write ends; before the next `/RAS` falls |

* **Reads:** `/CE` is one AHCT gate after `/CAS` (≤ ≈8.5 ns), so data is valid
  about ≤ 64 ns after `/CAS` falls with the 55 ns `CY62148ELL-55SXIT` (or
  ≤ 35 ns with the 25 ns `IS61C5128AS-25QLI`).
* **Write end:** a write ends when `/CE` rises, one gate (≤ ≈8.5 ns) after
  `/CAS` rises. The 8502 holds write data ≥ 40 ns after φ0 falls (Programmer's
  Reference Guide, Table 16-5), so `/CAS` must rise no later than ≈30 ns after
  φ0 falls.
* **Write pulse:** the `CY62148ELL-55SXIT` requires `tPWE` ≥ 45 ns (`IS61C5128AS-25QLI`
  requires `tWP` ≥ 15 ns). Keeping `U9` as a single gate on `/WE` preserves the
  full ≈55 ns `DLY` margin, requiring `/CAS` low ≥ ≈100 ns on writes.
* **Column latch:** closes 3 gates after `/CAS` (≈3–25 ns). This relies on MA
  holding the column address that long after `/CAS` falls, which DRAM timing
  requires anyway.

### Qualification (to do on real hardware)

Scope these in C128 (1 and 2 MHz), C64 and CP/M (Z80) mode, using TP1–TP7 and
the socket pins:
* φ0, socket `/CAS`, `/CE` (TP1), DLY (TP2), `/WE` (TP3), A16/A17 (TP4/5) and a
  data line: write-end vs data hold, `/CAS` low time, read data vs the CPU/VIC
  sampling point.
* `/CAS` rising to the next `/RAS` falling (must exceed the latch re-open time).
* Data-bus high level against the SRAM's 2.2 V input threshold (`VIH`).
* BANK_HI at the SRAM board with the riser cable fitted (edges, ringing).

## SRAM choice

The BOM uses the **CY62148ELL-55SXIT** (Infineon/Cypress, 512K×8, 4.5–5.5 V,
TTL-level inputs: `VIH` 2.2 V min, LCSC `C511135`) so JLCPCB can assemble the
entire board. Its pin 1 (A17) is driven by our A17 directly and pin 30 (A18) is
held high, so the upper 256 KB are used. The **IS61C5128AS-25QLI** (25 ns,
Mouser/DigiKey) is pin-for-pin and footprint-identical as a hand-solder drop-in
fallback whenever `C511135` stock is low.

Substitutes must have the same JEDEC SOP-32/SOIC-32 450 mil pinout, ≤ 55 ns
access and **VIH ≤ 2.4 V at 5 V** (TTL-compatible inputs). Several 2.7–5.5 V
SRAMs specify VIH as 0.7 × VCC (3.5 V at 5 V) and will not read the C128's bus
reliably. Check the datasheet before substituting. The AS6C2008A in particular
is not a supported substitute.

## ⚠ Before ordering boards

1. **Check orientation.** The design assumes U38→U41 in a row (computer in
   normal orientation, ROMs behind them), with **pin 1 at the bottom-right /
   notch toward the front**, on a caliper-measured **0.6875″ (17.4625 mm)**
   pitch. U38 pin 1 → U41 pin 1 is 52.3875 mm. Print
   `fab/c128dcr-sram-fit-check-1to1.pdf` at 100 % (the outline must measure
   74.9 × 31.32 mm) and lay it over the RAM row to confirm before ordering. If
   your board differs, set `CHIP_PITCH` in `design.py` and rebuild.
2. Only **U38** (D0–D3, `/CAS0`) and **U41** (D4–D7, `/CAS1`) carry signals the
   module needs. The board spans all four positions and plugs into those two
   sockets with full 18-pin strips; U39/U40 stay empty.
3. Plug pins: **machined round-pin male strips** (2× 9-pin strips per plug,
   36 pins total) into **dual-wipe DIP-18 sockets** at U38 and U41 (dual-wipe
   sockets reduce extraction force ~3× vs. machined sockets and avoid bent pins
   if you remove the board later).
4. Check clearance to `U36` / the ROMs above the RAM row, the chassis front
   steel lip just in front of the RAM sockets, and the passives to the right of
   `U41` (v1.1 keeps the exact v1.0 `31.32 mm` height and extends `+8.9 mm`
   past `U41` on the right for horizontal SMD `J1`).

## Bill of materials

Generated to `docs/bom.csv` (and `fab/jlc-bom.csv` / `fab/macrofab-bom.csv`) by `build.py`. Summary:

| Qty | Ref | Part | LCSC |
|---|---|---|---|
| 1 | U1 | CY62148ELL-55SXIT (SOIC-32 450 mil) *(or IS61C5128AS-25QLI)* | C511135 |
| 3 | U2, U3, U7 | SN74AHCT573PWR (TSSOP-20) | C141311 |
| 1 | U4 | SN74AHCT08PWR (TSSOP-14) | C155175 |
| 1 | U5 | SN74LVC1G17QDBVRQ1 (SOT-23-5) | C202202 |
| 1 | U9 | 74AHCT1G32W5-7 (SOT-23-5) | C842290 |
| 1 | U10 | SN74AHCT1G04DBVR (SOT-23-5) | C30326 |
| 1 | LED1 | KT-0805G Green 0805 LED (`PWR`) | C2297 |
| 1 | LED2 | KT-0805Y Yellow 0805 LED (`WR`) | C2296 |
| 1 | LED3 | KT-0805W White 0805 LED (`256K`) | C34499 |
| 8 | C1–C4, C6, C8–C10 | 100 nF 0603 X7R (one per IC) | C14663 |
| 1 | C5 | 10 µF 0805 X5R | C15850 |
| 1 | C7 | 33 pF 0603 C0G | C1663 |
| 1 | R1 | 10 kΩ 0603 | C25804 |
| 3 | R2, R3, R5 | 2.2 kΩ 0603 (LED current limit) | C4190 |
| 1 | R4 | 680 Ω 0603 1 % | C23228 |
| 1 | J1 | JST PH 2-pin SMD horizontal, PH-2AWT (`S2B-PH-SM4-TB` footprint) | C2763693 |
| 36 pins | P1, P4 | machined round-pin male strip (4× 9-pin strips) | |
| | TP1–TP7 | bare test-point pads, no part | |

### Ordering from JLCPCB

JLC assembles **every SMD component on the board** (passives and LEDs are all
JLC *basic* parts with no extended fees; the ICs and SMD JST-PH connector `J1`
are extended parts). Once received, only the `P1` and `P4` machined pin strips
need to be soldered by hand.

Upload `fab/c128dcr-sram-gerbers.zip`, enable **4-layer PCB** and assembly
(**top side**), then upload `fab/jlc-bom.csv` and `fab/jlc-cpl.csv`. In JLC's
3D PCBA placement preview, verify every part sits centered on its pads
(especially `J1` `PH-2AWT` pointing right off the right edge, `U1`, and all ICs) and check that `LED1–LED3`
cathode marks point left (`-x`, pin 1).

## Installation

1. Remove U38–U41 and fit **dual-wipe 18-pin sockets** at U38 and U41.
2. Solder the full 18-pin `P1` and `P4` machined strips (using the motherboard
   sockets as a soldering jig keeps them dead straight). Check for shorts
   between +5 V and GND.
3. Plug in with the square pads / silk notches matching the original chips
   (pin 1 bottom-right, toward the front of the machine). The SRAM side faces up.
4. Stock machine: leave J1 open. With the MMU riser: connect its J1 to this
   J1 with a JST-PH 2-pin cable (pin 1 to pin 1: `BANK_HI`, pin 2: GND).

## Rebuilding / changing the design

```
cd c128dcr/sram
python3 build.py            # place → route (≈5 min) → checks → write all files
python3 build.py --reuse    # regenerate files from the cached routing
```

The build runs the catalog part check (`--offline` to skip), its own DRC, and
KiCad 9's zone fill, ERC and DRC with schematic parity, then writes `fab/`. It
exits non-zero if any check fails or cannot run (`--no-kicad` skips KiCad,
removes `fab/` and also exits non-zero). See `../../AGENTS.md`.

## Sources

* C128DCR schematic (sheet 4: U38–U41 wiring):
  [zimmers.net c128 schematics](http://www.zimmers.net/anonftp/pub/cbm/schematics/computers/c128/)
* CY62148ELL-55SXIT datasheet (pin 1 = A17, pin 30 = A18; VIH 2.2 V min, tPWE 45 ns):
  [Infineon](https://www.infineon.com/)
* IS61C5128AS-25QLI datasheet (pin-for-pin 25 ns fallback):
  [ISSI](https://www.issi.com/)
* SN74LVC1G17 datasheet (Schmitt thresholds): [TI](https://www.ti.com/product/SN74LVC1G17)
* Commodore 128 Programmer's Reference Guide, chapter 16 (8502 timing, MMU pins)
* Reference/inspiration: [ytmytm/c128-mmu-256k-exp](https://github.com/ytmytm/c128-mmu-256k-exp)
