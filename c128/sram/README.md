# C128 / C128D 256 KB SRAM Module (`c128-sram`)

Static RAM replacement for the sixteen 64K×1 DRAMs (`4164`, 16-pin DIP) on the
flat Commodore 128 and plastic-case C128D motherboards (**Assy 310379 /
Schematic 310378 / PCB 310381**):

- **Bank 0** (`~CAS0`, front row): `U38–U45` (`D0–D7`)
- **Bank 1** (`~CAS1`, back row): `U46–U53` (`D0–D7`)

Stock operation provides **128 KB** (Banks 0 and 1). Pairing with the
[C128 MMU Riser](../../mmu-riser/) (`mmu-riser/` v1.1, which fits the flat
C128's `U7` socket directly with the RF shield removed) expands main RAM to
**256 KB** via `BANK_HI` on `J1`.

## Verified Motherboard Measurements (`310381 Rev 7`)

- **Chip-to-chip pitch (`CHIP_PITCH`):** `12.70 mm` (`0.500"`), uniform across all 8 columns (`U38–U45` and `U46–U53`).
- **Bank-to-bank row pitch (`BANK_DY`):** `28.20 mm` (`U46` pin 1 to `U38` pin 1 underside pad center-to-center).
- **Orientation:** All 16 DRAMs have Pin 1 bottom-right, notch facing the front keyboard edge.
- **Z-headroom (RF shield removed, accounting for newly installed DIP-16 sockets):** Keyboard assembly underside slopes from **`13.0 mm`** above motherboard over the front DRAM row (`9.04 mm` putty over unsocketed `4.0 mm` 4164) to **`16.0 mm`** over the back row (`11.95 mm` putty over unsocketed `4.0 mm` 4164). Installing dual-wipe DIP-16 sockets (`4.6 mm`) + machined pin shoulder (`2.5 mm`) + `1.6 mm` PCB puts our PCB top at **`8.7 mm`** (`4.3 mm` clear on front half, `7.3 mm` clear on back half). `U1` (`2.65 mm`, centered in back bay) reaches `~11.35 mm` (`> 3 mm` clear), and taller `J1` (`4.8 mm`, `~13.5 mm` total) sits at the back edge (`16.0 mm` ceiling).
- **PCB size:** `99.78 × 51.40 mm` (`99.88 × 51.50 mm` `.gbrjob` outer bounds, `< 100 × 100 mm`), staying clear of `RP6` (left), `RP3`/`RP4` (right), and `C46–C53` (back).

## Assembly and Installation

- **RF shield must be removed** for clearance over the MMU riser and SRAM module.
- **Motherboard disc capacitor clearance (check before seating!):**
  - Gently fold/tilt **`C38–C45`** (middle row between Bank 0 and Bank 1) down toward the motherboard so their height stays **`< 7 mm`** under the SRAM PCB's `~7.1 mm` underside clearance.
  - Check **`C46–C53`** along the back row — especially **`C51` and `C52`** behind `U51`/`U52` (`x = 71–79 mm`), leaning them slightly back/apart if upright so the `J1` horizontal `PHR-2` plug and cable clear cleanly at the back edge.
- **Pin headers (14× 8-pin strips, 112 pins total):**
  - Full 16-pin (`2× 8-pin` machined male strips) at the four corners: **`U38`**, **`U45`**, **`U46`**, **`U53`**.
  - Single 8-pin machined male strip (`pins 9–16` only) at **`U39–U44`** (`DOUT` = `D1–D6` on Pin 14 + `GND` on Pin 16). To populate full 16-pin plugs on `U39–U44` instead, set `FULL_MIDDLE_DIPS = True` in `design.py` and run a full rebuild (`python3 build.py`).
  - Standard dual-wipe **DIP-16 sockets** are recommended on `U38–U45`, `U46`, and `U53` (`U47–U52` remain unpopulated). All 16 original `4164` DRAMs must be removed.
- **Turnkey PCBA:** All SMD parts (`U1` `CY62148ELL-55SXIT`, `74AHCT/LVC` logic, `J1` `PH-2AWT`, `LED1–3`, passives) are Top-side JLC/PCBWay assembled.

Before ordering: print `fab/c128-sram-fit-check-1to1.pdf` at **true 1:1 scale** (`lp -o media=Letter -o print-scaling=none -o fit-to-page=false c128-sram-fit-check-1to1.pdf`, outline `99.8 × 51.4 mm`) and verify hole alignment across `U38–U53`.
