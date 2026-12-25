# Raspberry Pi Educational HAT

**Course:** Mühendislik Tasarımı 1 (MT1) · **Project:** Raspberry Pi Educational HAT · Kübra Terzi, 230207060

An educational Raspberry Pi 4/5 HAT with four slide switches, four push buttons, eight LEDs, a two-digit seven-segment display, a 16-bit ADC and a 12-bit DAC. The board has its own USB-C input and 3.3 V buck regulator, and can share its 5 V supply with a Pi 4 through jumper J4.

![Raspberry Pi Educational HAT assembly](Hardware/assets/Mechanical/assembly.png)

## Planned Outputs And Hardware

- USB-C 5 V input with an AP22804 load switch (2.5 A, reverse blocking) and a TPS562201 buck regulator for the 3.3 V HAT rail.
- ISO1540 I²C isolator with an ADS1115 16-bit ADC (0x48) and an MCP4725 12-bit DAC (0x62). A CPC1017N solid-state relay connects the 0–5 V external input.
- Two SN74HC595 shift registers on SPI drive eight LEDs and a two-digit common-anode display through an SN74LVC244A buffer. LED_EN supports PWM brightness control.

## Results

| Area | Available Evidence |
| --- | --- |
| [Hardware](Hardware/README.md) | Schematics, KiCad sources and Gerber files, BOM, 3D renders, hardware requirements and hardware test plan |
| [Software](Software/README.md) | Python application, web test panel, software requirements (SRS), block diagram and software test plan |
| [Project Report](Report/230207060_K%C3%BCbraTerzi.pdf) | Mühendislik Tasarımı 1 project report: design, schedule, measurements and problems solved |
| [Project Management](Management/README.md) | Trello task board, daily and weekly work logs |

ERC, DRC and schematic–PCB parity checks report zero errors. Five boards were ordered on 17 November 2026 and the first board was soldered on 11–13 December 2026. The power circuit, LEDs, display, switches, buttons, ADC, DAC and the external input relay have all been brought up from the Raspberry Pi. The hardware (T01–T14) and software (Y01–Y16) test plans define the formal validation steps; their results will be recorded in the forms.

## Files And Directories

```text
Raspberry-Pi-Educational-HAT/
├── README.md # Project Overview And Results
├── LICENSE # MIT License
├── LICENSING.md # License Scope And Third-Party Notices
├── Hardware/
│ ├── README.md # Hardware Overview
│ ├── REFERENCE_GUIDE.md # Detailed Hardware Reference
│ ├── PORTABILITY.md # CAD Paths And Archive Notes
│ ├── RaspberryPi_Educational_HAT.zip # KiCad Sources And Manufacturing Files
│ └── assets/ # BOM, Schematics, Renders, Block Diagram, Requirements And Test Documents
├── Report/ # Project Report (PDF)
├── Software/
│ ├── README.md # Software Overview
│ ├── src/ # Main Application, Tests And Web Test Panel
│ └── assets/ # SRS, Software Block Diagram And Software Test Plan
└── Management/
    ├── README.md # Trello Task Board
    ├── RaspberryPi_Educational_HAT_Proje_Calisma_Gunlugu.pdf # Work Log Document (Also .docx)
    ├── Daily.md # Daily Work Log
    └── Weekly.md # Weekly Summaries
```

[License scope and third-party notices](LICENSING.md)
