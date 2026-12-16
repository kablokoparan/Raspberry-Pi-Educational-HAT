# Raspberry Pi HAT

An educational Raspberry Pi 4 HAT with four slide switches, four push buttons, eight LEDs, a two-digit seven-segment display, a 16-bit ADC and a 12-bit DAC. The board has its own USB-C input and 3.3 V buck regulator, and can share its 5 V supply with the Pi through jumper J4.

![Raspberry Pi HAT assembly](Hardware/assets/Mechanical/assembly.png)

## Planned Outputs And Hardware

- USB-C 5 V input with an AP22804 load switch (2.5 A, reverse blocking) and a TPS562201 buck regulator for the 3.3 V HAT rail.
- ISO1540 I²C isolator with an ADS1115 16-bit ADC (0x48) and an MCP4725 12-bit DAC (0x62). A CPC1017N solid-state relay connects the 0–5 V external input.
- Two SN74HC595 shift registers on SPI drive eight LEDs and a two-digit common-anode display through an SN74LVC244A buffer. LED_EN supports PWM brightness control.

## Results

| Area | Available Evidence |
| --- | --- |
| [Hardware](Hardware/README.md) | Schematics, KiCad sources and Gerber files, BOM, 3D renders, hardware requirements and hardware test plan |
| [Software](Software/README.md) | Software requirements (SRS), GPIO map and software test plan |

ERC, DRC and schematic–PCB parity checks report zero errors. Five boards were ordered on 17 November 2026. The test plans define the first power-up and the validation steps; measured results will be added after assembly.

## Files And Directories

```text
Raspberry-Pi-HAT/
├── README.md # Project Overview And Results
├── LICENSE # MIT License
├── LICENSING.md # License Scope And Third-Party Notices
├── Hardware/
│ ├── README.md # Hardware Overview
│ ├── REFERENCE_GUIDE.md # Detailed Hardware Reference
│ ├── PORTABILITY.md # CAD Paths And Archive Notes
│ ├── RaspberryPi_HAT.zip # KiCad Sources And Manufacturing Files
│ └── assets/ # BOM, Schematics, Renders, Requirements And Test Documents
└── Software/
├── README.md # Software Overview
└── assets/ # SRS And Software Test Plan
```

[License scope and third-party notices](LICENSING.md)
