# C128 / C128D / C128DCR MMU riser, v1.1

Plugs into the C128 / C128D / C128DCR MMU socket (`U7`) and adds a second
MOS 8722 MMU, so the C128DCR ([`c128dcr/sram/`](../c128dcr/sram/)) or flat
C128 / C128D ([`c128/sram/`](../c128/sram/)) SRAM module can use all 256 KB.
The only connection to the SRAM module is one JST-PH 2-pin cable carrying
`BANK_HI`. There is no other wiring and nothing to modify on the motherboard.

**Compatibility & Status:**
* **C128DCR:** v1.1 design complete (updated from hardware-verified v1.0 layout).
* **Flat C128 / C128D (`Assy 310379 / PCB 310381`):** Bench-verified mechanical fit
  on `310381 Rev 7` once the tin RF shield is removed (`15.82 mm` above stock `U7`,
  `7.53 mm` remaining to the keyboard underside even with `6.73 mm` heatsinks
  installed; rear cap `C185` sits just outside the back edge cleanly). Use a
  `~30 cm` JST-PH 2-pin cable to reach `c128/sram/`'s `J1`.

**Changes in v1.1 (from v1.0):**
* **Zero GAL / zero programmer:** replaced the socketed DIP-20 `ATF16V8B` GAL
  with 100% JLC-assembled discrete 74AHCT/ACT SMD logic (`U3–U6`), verified by
  [`check_logic.py`](check_logic.py) against all 512 input combinations.
* **SMD horizontal `J1` (`PH-2AWT`, `C2763693`):** side-entry JST-PH connector
  assembled by JLCPCB pointing left off the left edge (exact v1.0 cable exit).
* **Power LED (`LED1`):** JLC Basic Green 0805 `+5V` indicator.
* **4-layer stackup (`In1.Cu` GND, `In2.Cu` `+5V`):** clean power planes and
  short routing in the bottom control strip.
* **Single-row 24-pin machined female strips for `U1`/`U2`:** `1.0 mm` drills /
  `1.6 mm` pads fit Mill-Max `310-13-124-41-001000` (standard), low-profile
  `315-43-124-41-001000`, or snapped LCSC `C9811` strips—letting you solder `P1`
  cleanly from the **top** first without socket crossbars in the way.

It is based on ytmytm's
[c128-mmu-256k-exp](https://github.com/ytmytm/c128-mmu-256k-exp), itself
after Marko Mäkelä and Pekka Pessi's [256K expansion on Zimmers.net](https://www.zimmers.net/anonftp/pub/cbm/documents/projects/memory/c128/1028/1028.html). The three DIP-48
footprints use his interleaved placement, which is proven to fit between the
SID and the power socket. What changed:

| | ytmytm's GAL board | This riser (v1.1) |
|---|---|---|
| Motherboard work | lift R29/R30, 4 wires to U9 and the RAM | none |
| Link to the RAM | `/CAS2`, `/CAS3` (2 wires) | `BANK_HI` + GND, one keyed JST-PH cable |
| Logic | GAL22V10 (socketed) | Discrete 74AHCT/ACT SMD (JLC-assembled, no programmer) |
| Bank decoding | on the riser (splits `/CAS0`/`/CAS1`) | on the SRAM module |
| P0L/P1L (`$D507`/`$D509`) | bit 6 remapped like the bank bits | passed unchanged (fix, see below) |
| Remap outputs | always driven | driven only during writes |
| Second MMU's /Z80EN, /FSDIR, MS3 | connected to the stock MMU's outputs | left open |

## How it works

* **P1** (machined pins) plugs into U7. **U1** holds the computer's own 8722,
  with every pin passed straight through.
* **U2** is a second 8722 on the same bus. Two of its data bits come from the
  remap circuit, so that its bank bit follows the CPU's 256K bank bit. Its
  `/CAS1` output then means "banks 2/3". That is `BANK_HI`, sent through R1
  (100 Ω) to J1.
* **Discrete remap (`U3–U6`, verified by [`check_logic.py`](check_logic.py)):**
  * `U6` (`SN74AHCT04PWR`): inverts `A0` and `A3` (`A0_N`, `A3_N`).
  * `U3` (`SN74ACT153PWR`): decodes `A3..A0` into `SEL_D0` (active at `$xxx8`/`$xxxA`,
    P0H/P1H bank pointers) and `SEL_D6` (active at `$xxx5` MCR, `$xxx7` P0L, `$xxx9` P1L).
  * `U4` (`SN74ACT153PWR`): selects `D0X_PRE` (`D1` when `SEL_D0`, else `D0`)
    and `D6X_PRE` (`D6` when `SEL_D6`, else `D7`).
  * `U5` (`74AHCT125T14-13`): tri-state buffer driving `D0X`/`D6X` only while
    `R/W` is low, so U2 never fights them when its registers are read.
* **The P0L/P1L fix:** ytmytm's equations (from the original 1999 design)
  remap bit 6 at every address except `$xxx5`. P0L/P1L hold the zero-page and
  stack *page numbers*, so the second MMU stored a different page whenever
  bit 6 ≠ bit 7. For example, zero page relocated to `$40` became `$00`
  there. Accesses to that page could then pick the wrong bank pair. Here they
  are passed unchanged.
* U2's D1–D5/D7 share the bus with U1. Both chips hold the same bits there and
  return the same values on register reads, as on ytmytm's board. U2's other
  outputs (TA8–TA15, `/CAS0`, MS0–MS3, `/Z80EN`, `/FSDIR`) are not connected.
  Its inputs (`/GAME`, `/EXROM`, 40/80, AEC, MUX, ...) are.
  * **`$D50B` (version register):** this one is read-only hardware, not a
    value either MMU was written with. If U1 and U2 are different 8722
    silicon revisions, D1–D5/D7 can read back differently on `$D50B` and the
    two chips will fight. **Use two 8722s of the same revision/date code**
    (and check a clean read of `$D50B` right after power-up, before either
    MMU is reset by the CPU) to avoid this.

The SRAM module latches `BANK_HI` as A17 alongside A16 (`/CAS0`). The second
MMU switches its bank enables at the same time as the original, before the
VIC's `/CAS` falls. Measure this with the SRAM board's test points
(TP5 = A17).

*(The original v1.0 GAL equations and JEDEC simulation are kept in [`gal/`](gal/)
as reference.)*

## Bill of materials

| Qty | Ref | Part | LCSC |
|---|---|---|---|
| 2 | U1, U2 | MOS 8722 MMU: U1 is the computer's own, U2 a second one | salvage |
| 4 strips | (U1, U2) | 24-pin single-row 2.54 mm machined female socket strips (Mill-Max `310-13-124-41-001000`, low-profile `315-43-124-41-001000`, or 4× 40-pin breakaway LCSC `C9811`) | C9811 (or DigiKey/Mouser) |
| 2 | U3, U4 | SN74ACT153PWR (TSSOP-16) | C49329461 |
| 1 | U5 | 74AHCT125T14-13 (TSSOP-14) | C176917 |
| 1 | U6 | SN74AHCT04PWR (TSSOP-14) | C8190 |
| 48 pins | P1 | machined round-pin male strips | |
| 1 | LED1 | KT-0805G Green 0805 LED (`PWR`) | C2297 |
| 1 | R1 | 100 Ω 0603 | C22775 |
| 1 | R2 | 2.2 kΩ 0603 (LED1 current limit) | C4190 |
| 6 | C1–C3, C5–C7 | 100 nF 0603 (one per IC) | C14663 |
| 1 | C4 | 10 µF 0805 | C15850 |
| 1 | J1 | JST PH 2-pin SMD horizontal, PH-2AWT (`S2B-PH-SM4-TB` footprint) | C2763693 |
| 1 | | JST-PH 2-pin cable, crimped both ends, ~15–20 cm (same length as v1.0; check pin 1 to pin 1) | |

JLC can assemble **every SMD component on the board** (passives and LED1 are
basic parts; `U3–U6` and `J1` are extended parts). Only `P1` and the four
24-pin single-row socket strips are hand-soldered.

Upload `fab/c128-mmu-riser-gerbers.zip`, enable **4-layer PCB** and assembly
(**top side**), then upload `fab/jlc-bom.csv` and `fab/jlc-cpl.csv`. In JLC's
3D PCBA placement preview, verify every part sits centered on its pads
(especially `J1` `PH-2AWT` pointing left off the board edge and `U3–U6` pin-1 dots) and check that
`LED1` has its cathode mark pointing down (`+y` / toward pin 1 at `rot 90`).

## Assembly and installation

1. Solder `P1`'s machined pins **from the top side first** (plug `P1` into a
   spare DIP-48 socket or perfboard as a jig so the pins stay plumb—with
   single-row strips there are no crossbars blocking `P1`'s top pads).
2. Plug two 24-pin machined female strips onto an 8722 (or spare IC) as a row
   alignment jig, drop into **`U2` first**, tack the end pins, and solder from
   the bottom; then repeat for **`U1`** (soldering `U2` before `U1` avoids
   reaching into the narrow gap between `U1` and `P1`). The `1.0 mm` drills fit
   Mill-Max `310`, low-profile `315` `0.762 mm` tails, and LCSC `C9811`.
3. Move the 8722 from the motherboard's U7 into U1, and fit the second
   (revision-matched) 8722 in U2, matching pin 1 to the silkscreen. (Note: any
   desoldered/salvaged 8722 must have clean, solder-free legs to fit machined
   socket barrels.)
4. Plug the riser into U7 (dual-wipe socket on motherboard recommended if
   you expect to remove it later), checking that no pin is offset.
5. Connect J1 to the SRAM module's J1 (pin 1 `BANK_HI` to pin 1).

Before ordering: print `fab/c128-mmu-riser-fit-check-1to1.pdf` at 100 % (the
outline must measure **39.4 × 75.0 mm**) and check it around U7 (SID, power
connector, anything tall nearby). On flat C128 / plastic C128D machines, remove
the RF shield.

## Rebuilding

```
cd mmu-riser
python3 build.py            # route, check (parts, logic, DRC, KiCad), write kicad/ docs/ fab/
python3 build.py --reuse    # regenerate from the cached routing
```
