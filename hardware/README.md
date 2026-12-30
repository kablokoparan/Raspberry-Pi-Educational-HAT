# Raspberry Pi Educational HAT Board

The board adds user inputs, LEDs, a two-digit display and analog input/output channels to a Raspberry Pi 4/5. It runs from its own USB-C input and can also supply a Pi 4 through jumper J4.

![Raspberry Pi Educational HAT top view](assets/Mechanical/top.png)

![Hardware block diagram](assets/Diagrams/Donanim_Blok_Diyagrami.png)

## Configuration

| Item | Configuration |
| --- | --- |
| Host | Raspberry Pi 4/5, 40-pin header through an 8.5 mm socket and M2.5 × 11 mm spacers |
| Supply | USB-C 5 V → AP22804 load switch (2.5 A, reverse blocking) → +5V_SYS → TPS562201 buck → 3V3_HAT (3.30 V) |
| Pi Power Sharing | J4 with two jumpers: fitted for one adapter, removed when the Pi and the HAT use separate adapters |
| I²C | ISO1540 isolator; ADS1115 ADC at 0x48, MCP4725A1 DAC at 0x62 |
| Analog Channels | AIN0 potentiometer, AIN1 0–5 V input through a CPC1017N SSR and 10 kΩ / 10 kΩ divider, AIN2 DAC feedback, J6 0–3.3 V DAC output |
| Display And LEDs | Two SN74HC595 on SPI through an SN74LVC244A buffer; eight LEDs and a two-digit common-anode display |
| User Inputs | Four slide switches and four push buttons with on-board pull-ups |
| Test Points | TP1–TP5 plated through-holes: VUSB, 5V, 3V3, GND, PI5V |
| PCB | Two layers, 65 × 56.5 mm, 1.6 mm FR-4, 1 oz copper, 135 parts |

## Results And Assessment

ERC, DRC (project and JLCPCB rules) and schematic–PCB parity report zero errors. Every part is hand-solderable and was chosen from Özdisan stock. Five boards were ordered on 17 November 2026 and the first board was soldered on 11–13 December 2026. The jumper text next to J4 was rewritten on 31 December 2026, so the ordered boards still carry the earlier text; copper, drills and outline are unchanged.

The Pi 4 may be powered from the HAT's USB-C input through J4; a Pi 5 must not be. The U6 display leads must be trimmed to 1.5 mm or less because they sit close to the Pi 4 PoE pins. All circuit blocks have been brought up from the Raspberry Pi; the results of the formal checks T01–T14 are in the hardware test plan.

[Detailed reference guide](REFERENCE_GUIDE.md) · [KiCad and manufacturing archive](RaspberryPi_Educational_HAT.zip) · [BOM](assets/BOM/RaspberryPi_Educational_HAT_BOM.xlsx) · [Schematic PDF](assets/Schematics/RaspberryPi_Educational_HAT_Schematic.pdf) · [Hardware requirements](../docs/RaspberryPi_Educational_HAT_Donanim_Gereksinimleri.pdf) · [Hardware test plan](../acceptance-test/RaspberryPi_Educational_HAT_Donanim_Test_Plani.pdf)
