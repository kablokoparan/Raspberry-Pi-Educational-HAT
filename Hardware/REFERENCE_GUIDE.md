# Raspberry Pi Educational HAT Hardware Reference

## Power

| Rail | Source | Test Point | Notes |
| --- | --- | --- | --- |
| USB_5V_IN | USB-C J1 (5.1 kΩ CC resistors) | TP1 · VUSB | SMAJ6.0A TVS (D1) to GND |
| +5V_SYS | AP22804 U1 | TP2 · 5V | 2.5 A continuous, 2.7–3.3 A current limit, reverse-current blocking; SS34 (D2) clamp |
| 3V3_HAT | TPS562201 U2, 3.3 µH, 2 × 22 µF | TP3 · 3V3 | 33 kΩ / 10 kΩ 0.1 % feedback, 3.30 V nominal |
| PI_5V | Pi 40-pin header pins 2 and 4 | TP5 · PI5V | Joined to +5V_SYS only when both J4 jumpers are fitted |
| GND | — | TP4 · GND | — |

J4 rows: pins 1 and 3 are PI_5V, pins 2 and 4 are +5V_SYS. One jumper joins pins 1–2 and the other joins pins 3–4.

## GPIO Map

| Signal | Pi Pin | GPIO | Function |
| --- | --- | --- | --- |
| SDA / SCL | 3 / 5 | GPIO2 / GPIO3 | I²C-1 through ISO1540 |
| MOSI / SCLK | 19 / 23 | GPIO10 / GPIO11 | SPI0 to the SN74HC595 chain |
| LATCH | 24 | GPIO8 (CE0) | SN74HC595 RCLK |
| DIG1 / DIG2 | 18 / 22 | GPIO24 / GPIO25 | Display digit select, HIGH = on |
| HAT_IO_EN | 32 | GPIO12 | Enables the SN74LVC244A buffer and the CPC1017N SSR |
| LED_EN | 33 | GPIO13 | SN74HC595 output enable, PWM capable |
| SW1–SW4 | 11, 13, 15, 16 | GPIO17, 27, 22, 23 | Slide switches |
| BTN1–BTN4 | 29, 31, 36, 37 | GPIO5, 6, 16, 26 | Push buttons, LOW when pressed |

HAT_IO_EN and LED_EN have pull-down resistors, so the buffer and the shift-register outputs stay off until software enables them.

## SPI Chain

Each frame is two bytes, MSB first, SPI mode 0. The first byte lands in U5 (segments a–g and dot, active LOW). The second byte lands in U4 (LEDs D4–D11, active HIGH). The start-up sequence sends 0xFF and 0x00, latches them, and only then sets LED_EN HIGH.

## Analog Channels

| Channel | Source | Scaling |
| --- | --- | --- |
| AIN0 | RV1 potentiometer through 1 kΩ | 0–3.3 V |
| AIN1 | J5 (AIN) through the CPC1017N SSR and a 10 kΩ / 10 kΩ 0.1 % divider | V(J5) = 2 × V(AIN1), J5 range 0–5 V |
| AIN2 | J6 (AOUT) through 1 kΩ | DAC feedback |
| AIN3 | GND | Zero reference |
| DAC | MCP4725A1 output through 1 kΩ to J6 | V = code × VDD / 4096 |

## Usage Conditions

- Fit both J4 jumpers when only one adapter is used; remove both when the Pi and the HAT have separate adapters.
- Do not power a Raspberry Pi 5 from the HAT.
- Trim the U6 display leads to 1.5 mm or less before mounting on a Pi 4.
- Mount with four M2.5 × 11 mm spacers; the HAT sits about 11 mm above the Pi.
- Keep the default LED_EN duty at 50 % or less when all LEDs are on, to limit the SN74HC595 package current.

## Measurement Points

![Measurement points](assets/Diagrams/Measurement_Points.png)
