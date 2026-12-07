# Halo EMG — 8-channel EMG wristband board (Half Life · Week 1: PCB)

A tiny 4-layer board (32 × 28 × 0.8 mm) that reads 8 differential EMG channels from the forearm, so I can eventually "write anywhere": air-writing and gestures turned into text and PC shortcuts over Bluetooth.

## What's on it
- **TI ADS1298** 24-bit, 8-channel biopotential front-end, with an RC anti-alias filter on each input
- **Seeed XIAO nRF52840 Sense** (BLE + IMU), mounted on top; it drives the ADS1298 PWDN pin to put EMG to sleep
- **TPS7A2030** low-noise 3.0 V LDO for the analog rail
- Two 10-pin 0.5 mm FPC connectors to the stainless-steel electrodes in the strap
- Tactile button, power switching with AO3400A, protection diodes

## Status
- Layout routed in KiCad 9; DRC clean (0 violations, 0 unconnected)
- Production files ready for JLCPCB: Gerbers, BOM and CPL in `/production`
- Not fabricated yet

## Files
- `pcb/` — KiCad project
- `production/` — Gerber zip, BOM, pick-and-place
- `images/board.png` — board render

## Funding request
Bare boards plus ADS1298 assembly from JLCPCB. The XIAO is hand-soldered.

Made by René (14), Saint-Raphaël, France.
