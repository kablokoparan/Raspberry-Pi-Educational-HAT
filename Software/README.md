# Raspberry Pi Educational HAT Software

The software runs on a Raspberry Pi 4/5 in Python. It drives the HAT through I²C (ADS1115, MCP4725), SPI (two SN74HC595) and GPIO. A main application runs the board on its own, and a web test panel starts each test from a browser and keeps a log of every run.

![Software block diagram](assets/Diagrams/Yazilim_Blok_Diyagrami.png)

## Functions

| Function | Interface |
| --- | --- |
| Safe start-up: all-off data first, then LED_EN | SPI, GPIO8, GPIO12, GPIO13 |
| LED and two-digit display output with multiplexing | SPI, GPIO24, GPIO25 |
| LED brightness | 1 kHz PWM on GPIO13 |
| Switch and button input with debouncing | GPIO17, 27, 22, 23 and GPIO5, 6, 16, 26 |
| ADC reading and scaling | I²C, ADS1115 at 0x48 |
| DAC output with ADC feedback | I²C, MCP4725 at 0x62 |
| External input relay control | GPIO12 |

The GPIO map is in the [hardware reference guide](../Hardware/REFERENCE_GUIDE.md#gpio-map). The software test plan (Y01–Y16) defines the checks and contains the result forms.

## Web Test Panel

![Web test panel](assets/Diagrams/Web_Paneli.png)

*Web test panel running Lab 1 in simulation mode on a PC.*

The panel starts every board test and the seven digital design labs from a browser, shows the live board state and saves a log of each run. It has no login, so use it only on a trusted local network. Setup and usage notes are in [KULLANIM.md](src/web/KULLANIM.md) (Turkish).

## Running

The code needs Python 3 with `gpiozero`, `lgpio`, `spidev` and `smbus`. I²C and SPI must be enabled on the Pi.

```bash
python3 src/muhtas_uygulama.py          # Main application
python3 src/tests/test_led_gosterge.py  # One of the single tests
sudo python3 src/web/sunucu.py          # Web panel on port 80
python3 src/web/sunucu.py 8000          # Web panel on a PC; the board is simulated
```

Run one program at a time, because the GPIO pins are shared.

## Files And Directories

```text
Software/
├── README.md
├── src/
│   ├── muhtas_uygulama.py # Main Application
│   ├── tests/ # Single Tests: LEDs And Display, Inputs, ADC, DAC, Counter Demo
│   └── web/
│       ├── sunucu.py # Web Server
│       ├── ortak.py # HAT Driver Shared By The Panel Tests
│       ├── ornekler.py # Lab Descriptions And Examples
│       ├── deneyler/ # Panel Tests And Labs L0–L6
│       ├── static/ # Panel Page And Board Image
│       ├── muhtas-web.service # systemd Service
│       └── KULLANIM.md # Setup And Usage (Turkish)
└── assets/
    ├── Diagrams/ # Software Block Diagram And Panel Screenshot
    ├── RaspberryPi_Educational_HAT_SRS.docx / .pdf # Software Requirements Specification
    └── RaspberryPi_Educational_HAT_Yazilim_Test_Plani.docx / .pdf # Software Test Plan
```
