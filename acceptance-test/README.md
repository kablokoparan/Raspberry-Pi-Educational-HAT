# Acceptance Tests

| Test plan | Content |
| --- | --- |
| Hardware test plan: [PDF](RaspberryPi_Educational_HAT_Donanim_Test_Plani.pdf) · [Word](RaspberryPi_Educational_HAT_Donanim_Test_Plani.docx) | T01–T14: inspection, power rails, Pi connection, LEDs, display, inputs and analog channels |
| Software test plan: [PDF](RaspberryPi_Educational_HAT_Yazilim_Test_Plani.pdf) · [Word](RaspberryPi_Educational_HAT_Yazilim_Test_Plani.docx) | Y01–Y16: start-up, SPI, I²C, inputs, ADC, DAC, relay, long run and Lab 0–6 |

All tests have been completed and the results are recorded in the plans. Where a plan says “Uygun” (within limits), the numeric value was not noted. Y07 was done with 2–3 presses per button instead of 50, and Y11 with 4 relay cycles instead of 10. The measurements taken during bring-up are in the [project report](../docs/230207060_K%C3%BCbraTerzi.pdf).

## Evidence

![Board running on a Raspberry Pi](kanit/calisan_kart.png)

*The board on a Raspberry Pi 4 (December 2026): all eight LEDs are on and both display digits show 3. The two wires are the repairs of the open RCLK and second digit traces.*

### Test Panel Logs

Unedited log files of the web test panel, copied from the Raspberry Pi (22 and 24 December 2026). The text is in Turkish.

| Test | Log | What it shows |
| --- | --- | --- |
| Y01 | [20261222_185016_Y01_ortam.log](kanit/kayitlar/20261222_185016_Y01_ortam.log) | Pi model, operating system, Python version and script hashes |
| T11, Y04 | [20261222_185052_Y04_led.log](kanit/kayitlar/20261222_185052_Y04_led.log) | Eight LEDs one by one, then all on |
| T11, Y04 | [20261222_185110_Y04_segment.log](kanit/kayitlar/20261222_185110_Y04_segment.log) | All segments of both digits one by one |
| Y05 | [20261222_191523_Y05_sayac.log](kanit/kayitlar/20261222_191523_Y05_sayac.log) | Counter 00–99, refresh rate 115 Hz |
| Y05 | [20261224_124930_Y05_sayac.log](kanit/kayitlar/20261224_124930_Y05_sayac.log) | Counter, refresh rate 116 Hz |
| Y06 | [20261224_125001_Y06_pwm.log](kanit/kayitlar/20261224_125001_Y06_pwm.log) | 0, 25, 50 and 100 % duty steps |
| Y07 | [20261224_125208_Y07_girisler.log](kanit/kayitlar/20261224_125208_Y07_girisler.log) | Functional check of all four switches and buttons (3, 2, 2 and 2 presses counted) |
| T09, Y08 | [20261224_124440_Y08_i2c.log](kanit/kayitlar/20261224_124440_Y08_i2c.log) | 0x48 and 0x62 found, ADS1115 register verified |
| Y09 | [20261224_125311_Y09_adc.log](kanit/kayitlar/20261224_125311_Y09_adc.log) | Potentiometer from 0.001 V to 3.349 V |
| T13, Y10 | [20261224_124418_Y10_dac.log](kanit/kayitlar/20261224_124418_Y10_dac.log) | Five DAC codes read back, largest difference 14.7 mV |
| Y16 | [20261222_183415_L0_lab0.log](kanit/kayitlar/20261222_183415_L0_lab0.log) | Lab 0 self-test passed |
| Y16 | [20261222_183422_L1_lab1.log](kanit/kayitlar/20261222_183422_L1_lab1.log) | Lab 1 self-test passed |
| Y16 | [20261222_183429_L2_lab2.log](kanit/kayitlar/20261222_183429_L2_lab2.log) | Lab 2 self-test passed |
| Y16 | [20261222_183437_L3_lab3.log](kanit/kayitlar/20261222_183437_L3_lab3.log) | Lab 3 self-test passed |
| Y16 | [20261222_183444_L4_lab4.log](kanit/kayitlar/20261222_183444_L4_lab4.log) | Lab 4 self-test passed |
| Y16 | [20261222_183451_L5_lab5.log](kanit/kayitlar/20261222_183451_L5_lab5.log) | Lab 5 self-test passed |
| Y16 | [20261222_183458_L6_lab6.log](kanit/kayitlar/20261222_183458_L6_lab6.log) | Lab 6 self-test passed |

The other results were entered in the plans directly and have no log file.
