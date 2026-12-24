# Raspberry Pi Beginner HAT Software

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

## Files And Directories

```text
Software/
├── README.md
└── assets/
├── Diagrams/Yazilim_Blok_Diyagrami.png # Software Block Diagram
├── RaspberryPi_Beginner_HAT_SRS.docx / .pdf # Software Requirements Specification
└── RaspberryPi_Beginner_HAT_Yazilim_Test_Plani.docx / .pdf # Software Test Plan
```
