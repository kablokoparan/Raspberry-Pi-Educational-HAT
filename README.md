# Raspberry Pi Educational HAT

**Course:** Mühendislik Tasarımı 1 (MT1) · **Project:** Raspberry Pi Educational HAT · Kübra Terzi, 230207060

An educational Raspberry Pi 4/5 HAT with four slide switches, four push buttons, eight LEDs, a two-digit seven-segment display, a 16-bit ADC and a 12-bit DAC. The board has its own USB-C input and 3.3 V buck regulator, and can share its 5 V supply with a Pi 4 through jumper J4.

![Raspberry Pi Educational HAT assembly](hardware/assets/Mechanical/assembly.png)

A page-by-page guide in Turkish is in the [project wiki](https://github.com/kablokoparan/Raspberry-Pi-Educational-HAT/wiki).

## Hardware

- USB-C 5 V input with an AP22804 load switch (2.5 A, reverse blocking) and a TPS562201 buck regulator for the 3.3 V HAT rail.
- ISO1540 I²C isolator with an ADS1115 16-bit ADC (0x48) and an MCP4725 12-bit DAC (0x62). A CPC1017N solid-state relay connects the 0–5 V external input.
- Two SN74HC595 shift registers on SPI drive eight LEDs and a two-digit common-anode display through an SN74LVC244A buffer. LED_EN supports PWM brightness control.

## Block Diagram

![Hardware block diagram](hardware/assets/Diagrams/Donanim_Blok_Diyagrami.png)

The main loop of the control software is shown in the [software block diagram](software/assets/Diagrams/Yazilim_Blok_Diyagrami.png).

## Results

| Folder | Content |
| --- | --- |
| [docs](docs/README.md) | Hardware requirements, software requirements (SRS), project report, progress logs and task list |
| [acceptance-test](acceptance-test/README.md) | Hardware and software test plans, test evidence |
| [hardware](hardware/README.md) | Schematics, KiCad sources and Gerber files, BOM, 3D renders |
| [software](software/README.md) | Python application, single tests and web test panel |

ERC, DRC and schematic–PCB parity checks report zero errors. Five boards were ordered on 17 November 2026 and the first board was soldered on 11–13 December 2026. The power circuit, LEDs, display, switches, buttons, ADC, DAC and the external input relay have all been brought up from the Raspberry Pi. The hardware (T01–T14) and software (Y01–Y16) tests have been completed; the results are in the [test plans](acceptance-test/README.md).

## Build And Run

1. **Board:** unpack [`hardware/RaspberryPi_Educational_HAT.zip`](hardware/RaspberryPi_Educational_HAT.zip) and open `mühtas1.kicad_pro` in KiCad. The Gerber and drill files are in the `Manufacturing` folder of the same archive, and the parts are listed in the [BOM](hardware/assets/BOM/RaspberryPi_Educational_HAT_BOM.xlsx).
2. **Raspberry Pi:** enable I²C and SPI, then install the libraries:

   ```bash
   sudo raspi-config nonint do_i2c 0
   sudo raspi-config nonint do_spi 0
   sudo apt install python3-gpiozero python3-lgpio python3-spidev python3-smbus
   ```

3. **Software:** copy `software/src` to the Pi and start the main application or the web test panel from that folder. The Python code needs no compilation.

   ```bash
   python3 muhtas_uygulama.py     # Main application
   sudo python3 web/sunucu.py     # Web test panel on port 80
   ```

More details are in the [software README](software/README.md) and the [panel guide](software/src/web/KULLANIM.md) (Turkish).

## Board And Tool Versions

| Item | Version |
| --- | --- |
| Board | First production run, ordered on 17 November 2026; two layers, 65 × 56.5 mm |
| Tested host | Raspberry Pi 4 Model B |
| PCB design | KiCad 10.0 |
| Operating system | Raspberry Pi OS (Trixie) |
| Language | Python 3.13 with `gpiozero`, `lgpio`, `spidev` and `smbus` |

## Files And Directories

```text
├── README.md # Project Overview, Block Diagram, Build Steps And Versions
├── LICENSE # MIT License
├── LICENSING.md # License Scope And Third-Party Notices
├── docs/ # Requirements, Project Report And Progress Logs
├── acceptance-test/
│   ├── README.md # Test Plans And Evidence
│   └── kanit/ # Test Evidence
├── hardware/
│   ├── README.md # Hardware Overview
│   ├── REFERENCE_GUIDE.md # GPIO Map And Detailed Hardware Reference
│   ├── PORTABILITY.md # CAD Paths And Archive Notes
│   ├── RaspberryPi_Educational_HAT.zip # KiCad Sources And Manufacturing Files
│   └── assets/ # BOM, Schematics, Diagrams And Renders
└── software/
    ├── README.md # Software Overview
    ├── src/ # Main Application, Tests And Web Test Panel
    └── assets/ # Software Block Diagram And Panel Screenshot
```

[License scope and third-party notices](LICENSING.md)
