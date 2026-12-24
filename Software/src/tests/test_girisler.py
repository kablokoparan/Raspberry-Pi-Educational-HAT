#!/usr/bin/env python3
"""Raspberry Pi Educational HAT giriş testi (canlı):
  gösterge = potansiyometre (AIN0) 00-99
  LED 0-3  = SW1-SW4 (aktif = anahtar GND'ye bağlı)
  LED 4-7  = BTN1-BTN4 (basılı)
Her değişiklik ekrana yazılır. Kullanım: python3 test_girisler.py [dakika]
"""
import signal
import sys
import time

import smbus
import spidev
from gpiozero import DigitalInputDevice, DigitalOutputDevice

HAT_IO_EN = DigitalOutputDevice(12, initial_value=False)
LED_EN = DigitalOutputDevice(13, initial_value=False)
DIG1 = DigitalOutputDevice(24, initial_value=False)
DIG2 = DigitalOutputDevice(25, initial_value=False)
SW = [DigitalInputDevice(p, pull_up=None, active_state=False) for p in (17, 27, 22, 23)]
BTN = [DigitalInputDevice(p, pull_up=None, active_state=False) for p in (5, 6, 16, 26)]
spi = spidev.SpiDev(); spi.open(0, 0); spi.max_speed_hz = 500_000; spi.mode = 0
bus = smbus.SMBus(1)

RAKAM = [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F]
seg = lambda d: (~d) & 0xFF
gonder = lambda s, l: spi.xfer2([s & 0xFF, l & 0xFF])


def ain0():
    cfg = 0x8000 | (4 << 12) | (1 << 9) | (1 << 8) | (7 << 5) | 3   # AIN0, ±4.096 V, tek atış, 860 SPS
    bus.write_i2c_block_data(0x48, 1, [cfg >> 8, cfg & 0xFF]); time.sleep(0.003)
    d = bus.read_i2c_block_data(0x48, 0, 2); r = (d[0] << 8) | d[1]
    return (r - 65536 if r > 32767 else r) * 4.096 / 32768


signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(SystemExit(0)))
signal.signal(signal.SIGHUP, lambda *_: (_ for _ in ()).throw(SystemExit(0)))
dakika = float(sys.argv[1]) if len(sys.argv) > 1 else 10
try:
    HAT_IO_EN.on(); gonder(0xFF, 0x00); LED_EN.on()
    bitis = time.monotonic() + dakika * 60
    onceki, son_adc, v = None, 0, 0.0
    print("t        SW1-4  BTN1-4  RV1", flush=True)
    while time.monotonic() < bitis:
        if time.monotonic() - son_adc > 0.15:
            v = ain0(); son_adc = time.monotonic()
        sw = [int(s.value) for s in SW]; bt = [int(b.value) for b in BTN]
        pct = max(0, min(99, round(v / 3.3 * 99)))
        durum = (tuple(sw), tuple(bt), round(v, 2))
        if onceki is None or durum[:2] != onceki[:2] or abs(durum[2] - onceki[2]) >= 0.1:
            print(f"{time.strftime('%H:%M:%S')}  {''.join(map(str, sw))}   {''.join(map(str, bt))}    {v:.2f} V ({pct:02d})", flush=True)
            onceki = durum
        led = sum(b << i for i, b in enumerate(sw)) | sum(b << (i + 4) for i, b in enumerate(bt))
        DIG1.off(); DIG2.off(); gonder(seg(RAKAM[pct // 10]), led); DIG1.on(); time.sleep(0.004)
        DIG1.off(); DIG2.off(); gonder(seg(RAKAM[pct % 10]), led); DIG2.on(); time.sleep(0.004)
finally:
    DIG1.off(); DIG2.off()
    try:
        gonder(0xFF, 0x00)
    except Exception:
        pass
    LED_EN.off(); HAT_IO_EN.off(); spi.close()
