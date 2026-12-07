# Halo EMG — 8-channel EMG wristband board (Half Life · Week 1: PCB)

A tiny 4-layer board (32 × 28 × 1.0 mm) that reads 8 differential EMG channels from the forearm, so I can eventually "write anywhere": air-writing and gestures turned into text and PC shortcuts over Bluetooth.

![Board](images/board.png)

## What's on it
- **TI ADS1298** 24-bit, 8-channel biopotential front-end, with an RC anti-alias filter on each input (5.1 kΩ + 47 pF C0G to GND + 4.7 nF differential)
- **Seeed XIAO nRF52840 Sense** (BLE + IMU), mounted on top; it drives the ADS1298 PWDN pin to put EMG to sleep
- **TPS7A2030** low-noise 3.0 V LDO for the analog rail (enabled by the XIAO)
- Right-leg drive (RLD) loop: 1 MΩ ∥ 1.5 nF feedback, 10 kΩ output resistor
- Vibration motor (ERM) driver: AO3400A MOSFET + 1N4148WS flyback diode
- Two 10-pin 0.5 mm FPC connectors to the stainless-steel electrodes in the strap
- Tactile button, Schottky diode for the 5 V charge input, test pads (battery, motor, SWD)

## Schematic
![Schematic](images/schematic.png)

- `pcb/halo_emg_final.kicad_sch` — KiCad 9 schematic (one A3 sheet), PDF: `pcb/halo_emg_final_schematic.pdf`
- The schematic was regenerated from the routed board, and its netlist is **identical** to the PCB: same 77 references, values, footprints and 61 nets (checked with `tools/compare.py`, and KiCad's own DRC *schematic parity* check reports **0 issues**).
- Custom symbols (XIAO, TPS7A2030 SOT-23-5, FPC 10P) are in `pcb/Halo.kicad_sym` (project library table included).
- ⚠️ References like `R1P`, `C1N`, `C1D` (channel 1, P/N/differential) are intentional: do **not** run *Annotate* or they will be renamed and no longer match the PCB.

## Status
- Layout routed in KiCad 9.0.2; DRC clean (0 errors, 0 unconnected; 11 silkscreen warnings only), schematic parity 0
- Production files ready for JLCPCB: Gerbers, BOM and CPL in `/production`
- Not fabricated yet

## Files
- `pcb/` — KiCad project (PCB + schematic + PDF)
- `production/` — Gerber zip, BOM, pick-and-place (JLCPCB format)
- `images/` — board render and schematic preview
- `tools/` — scripts that generated the schematic and check it against the PCB

## Cost (real JLCPCB quote, 7 Dec 2026, delivered to France)
Quote taken on my JLCPCB account with these exact files. Nothing ordered yet.

| Item | USD |
|---|---|
| PCB: 5 pcs, 4 layers, 32 × 28 mm, 1.0 mm, lead-free HASL, green | 13.00 |
| Economic PCBA, 2 boards, bottom side: setup fee | 8.24 |
| — stencil | 1.55 |
| — components (16 lines, incl. 2 × ADS1298 = 39.74) | 42.85 |
| — extended parts loading fee (4 × 3.09) | 12.36 |
| — SMT assembly + nitrogen reflow | 1.50 |
| **Merchandise total** | **79.50** |
| Shipping, Global Standard Direct Line (10–12 business days) | 1.50 |
| EU customs duties & VAT (IOSS, collected by JLCPCB) | 27.05 |
| Total before coupon (shown on checkout page) | 108.05 |
| New-user SMT coupon | −10.00 |
| **Total paid (estimate)** | **≈ 98.05** |

How it got under $100 (the first NextPCB quote was ≈ $172.51):
- **JLCPCB Economic PCBA** instead of Standard: Economic is not offered for 4-layer boards at 0.8 mm, so the board is now **1.0 mm** thick (same Gerbers).
- **Basic part instead of Extended**: the 8 differential filter caps C1D–C8D changed from C0G (C576818, extended) to X7R (C53987, basic): one less loading fee.
- **New-user SMT coupon** ($10).
- The XIAO is hand-soldered (not included above); the second assembled board is a spare (JLCPCB minimum is 2).

The coupon is applied at payment, so the final figure is an estimate (it can be a bit lower if the VAT is recalculated on the discounted price).

Made by René (14), Saint-Raphaël, France.
