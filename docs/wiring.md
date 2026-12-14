---
layout: page
title: Wiring
permalink: /wiring/
---

**MFC01 is the reference setup for this guide.** On the mounting panel, **CELL MONITOR** identifies the eight IV boards that measure current and voltage, **CV LOADS** identifies the eight boards that regulate cell voltage, and **EZO SENSORS** identifies the feed-tank sensor section with the pink carrier boards. Each channel C1–C8 has one IV board and one CV board. The Raspberry Pi and HAT communicate with the CV boards through an eight-port I²C multiplexer.

[![Eight channels and their connections to the monitor]({{ '/assets/wiring/overview.svg' | relative_url }})]({{ '/assets/wiring/overview.svg' | relative_url }})

## Open in Fritzing

Download a sketch for the way your cells are connected and open it in [Fritzing](https://fritzing.org/). Start in **Breadboard** view. Each sketch includes MFC01’s cell channels and the ENV-SDS sensor branch. The simplified board drawings use the connector references printed on the boards or shown in KiCad.

| Setup | Editable Fritzing sketch | What it shows |
| --- | --- | --- |
| Individual cells | [Download individual-cell sketch]({{ '/assets/wiring/mfc-wiring-independent.fzz' | relative_url }}) | All eight channels with separate cells and no patch board. |
| Series stack | [Download series sketch]({{ '/assets/wiring/mfc-wiring-series.fzz' | relative_url }}) | The same eight channels with the series patch board shown as one eight-cell chain. |
| Parallel group | [Download parallel sketch]({{ '/assets/wiring/mfc-wiring-parallel.fzz' | relative_url }}) | The same eight channels with all eight cells connected to the parallel patch board. |

## Follow one channel

Repeat this path for each channel. Keep the same C-number on the cell, IV board, and CV board. Labels such as **J1.1** mean **connector J1, pin 1**. The cable colors in the drawings distinguish signals and can differ from your harness.

[![A single cell wired to the IV board and then to the CV board, with a separate control cable into the CV board]({{ '/assets/wiring/channel.svg' | relative_url }})]({{ '/assets/wiring/channel.svg' | relative_url }})

| Cable | Positive lead | Negative lead |
| --- | --- | --- |
| Cell → IV board | Cell + → IV J1 pin 1 (IN+) | Cell − → IV J1 pin 2 |
| IV board → CV board | IV J2 pin 2 (IN−, after the current-sense resistor) → CV J5 pin 1 | IV J2 pin 1 → CV J5 pin 2 |

On the IV board, **IN−** names the load side of the current-sense resistor. It connects to the positive input on the CV board. The two negative terminals on the IV board share the cell return. [IV board drawings](https://github.com/Mi-Hy/mfc-monitor-hardware/tree/main/power-sensor-INA226-INA228) · [CV board drawings](https://github.com/Mi-Hy/mfc-monitor-hardware/tree/main/constant-voltage-programmable-load)

## Follow the control cables

- **IV measurement bus.** The sketches use the HAT v2 on the Pi's 40-pin header. HAT **J9** connects to IV C1 **J3**, then each IV board's **J4** connects to the next IV board's **J3**. The IV boards share the same data bus and each has a different address.
- **CV control cables.** The sketches use HAT **J10** to multiplexer **J1**. Connect each multiplexer output to **J3** on its corresponding CV board. Multiplexer ports count from zero, so port **0** goes to **C1**.
- **Four-wire order.** These **control** connectors use pin 1 **GND**, pin 2 **SCL**, pin 3 **SDA**, and pin 4 **+5 V**. Match pin numbers at both ends. The patch connectors below also have four pins but carry the cell circuit.

| Channel | IV address | Multiplexer port | Multiplexer connector | Optional patch connector |
| --- | --- | --- | --- | --- |
| C1 | `0x40` | 0 | J2 | J1 |
| C2 | `0x41` | 1 | J3 | J2 |
| C3 | `0x42` | 2 | J4 | J3 |
| C4 | `0x43` | 3 | J5 | J4 |
| C5 | `0x44` | 4 | J6 | J5 |
| C6 | `0x45` | 5 | J7 | J6 |
| C7 | `0x46` | 6 | J8 | J7 |
| C8 | `0x47` | 7 | J9 | J8 |

[HAT v2 drawings](https://github.com/Mi-Hy/mfc-monitor-hardware/tree/main/raspberry-pi-hat/RPI-HAT-v2) · [Multiplexer drawings](https://github.com/Mi-Hy/mfc-monitor-hardware/tree/main/i2c-multiplexer) · [Controller channel addresses](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/cell_measurements.py)

## Identify the pink EZO sensor boards

The pink boards in MFC01’s **EZO SENSORS** section are carrier boards for the **Atlas Scientific ENV-SDS kit**. The kit supplies circuits and probes for pH, oxidation-reduction potential (ORP), dissolved oxygen (DO), electrical conductivity (EC), and temperature (PT-1000 RTD). It includes four isolated carriers and one non-isolated carrier. [ENV-SDS kit from Sensors & Probes](https://sensorsandprobes.com/products/env-sds-kit) · [Atlas Scientific kit documentation](https://atlas-scientific.com/kits/env-sds-kit/)

[![MFC01 HAT v2 connects to the five ENV-SDS sensors through its switched I²C connector bank]({{ '/assets/wiring/sensors.svg' | relative_url }})]({{ '/assets/wiring/sensors.svg' | relative_url }})

The controller uses the HAT v2’s **switched 5 V I²C bank, J11–J16**, for these sensors. The sockets share the same signals. The sketches show one possible order for the five carriers, so use each carrier’s label and circuit address to identify it on the mounted panel. The controller connects the bank during tank measurements and disables the CV multiplexer outputs during that poll. This keeps the default dissolved-oxygen address `0x61` from colliding with the CV load DACs at the same address. [HAT v2 schematic](https://github.com/Mi-Hy/mfc-monitor-hardware/blob/main/raspberry-pi-hat/RPI-HAT-v2/RPI-HAT-v2.kicad_sch) · [Controller bus switching](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/lib/i2c_manager.py) · [CV load address](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/lib/cv_load.py)

Match the **signal labels** across the HAT and carrier ends. The physical header order differs between the two ends of the harness.

| HAT J11–J16 pin | EZO carrier label |
| --- | --- |
| 1 · GND | GND |
| 2 · SCL | RX (SCL) |
| 3 · SDA | TX (SDA) |
| 4 · +5 V | VCC |

Use the datasheet for the fitted carrier when reviewing its header. The table covers the host-side four-wire connection. The ENV-SDS temperature probe connects to the EZO RTD circuit. A separate DS18B20 probe, when fitted, uses the Pi’s 1-Wire interface. [Isolated carrier pinout](https://www.atlas-scientific.com/files/electrically-isolated-ezo-carrier-board.pdf#page=4) · [EZO RTD datasheet](https://atlas-scientific.com/files/EZO_RTD_Datasheet.pdf) · [Default EZO addresses](https://files.atlas-scientific.com/Wi-Fi-Hydroponics-kit-setup-guide.pdf#page=6)

## Add a patch board for a stack

The patch board sits on the cell side. In the sketches, each CV board's **J6** connects to the corresponding **J1–J8** socket on the selected patch board. Connect like-numbered pins. Pins **1 and 2** are the cell return, and pins **3 and 4** are cell positive. **J9** is the combined output and is shown without an external load.

[![Series joins channels end to end. Parallel connects each channel to the same positive and return lines.]({{ '/assets/wiring/patch-options.svg' | relative_url }})]({{ '/assets/wiring/patch-options.svg' | relative_url }})

| Patch board | Connection | Jumper configuration drawn |
| --- | --- | --- |
| Series | Connects each channel's positive side to the next channel's return. The output spans the chain from C1 return to C8 positive. | The seven factory-bridged links **JP1–JP7** are intact. Only **JP15** selects C8 for the positive output. |
| Parallel | Joins the positive terminals from the CV-side cables and shares the cell returns. The output spans those two common connections. | The seven factory-bridged return links **JP1–JP7** are intact. All eight positive links **JP8–JP15** are selected. |

The two examples show fully populated eight-channel configurations. Confirm the fitted board revision, cable pin order, and jumper positions against the hardware before energizing a stack. Use the connector labels and schematics to check the physical layout, power entry, and any other peripherals. [Hardware revision used for the sketches](https://github.com/Mi-Hy/mfc-monitor-hardware/tree/cd55dab494594e9d2bedc9b9bf79066ca0b914e5)

[Series board drawings](https://github.com/Mi-Hy/mfc-monitor-hardware/tree/main/patch-boards/mfc-connect-in-series-board) · [Parallel board drawings](https://github.com/Mi-Hy/mfc-monitor-hardware/tree/main/patch-boards/mfc-connect-in-parallel-board)
