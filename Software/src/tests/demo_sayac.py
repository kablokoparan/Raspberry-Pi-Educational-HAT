#!/usr/bin/env python3
"""Raspberry Pi Educational HAT gösterim: göstergede 00-99 sayar, LED'ler yürüyen ışık yapar.

Kullanım: python3 demo_sayac.py [dakika]   (varsayılan 15 dk, Ctrl+C ile durur)
DIG1 = soldaki hane (onlar), DIG2 = sağdaki hane (birler); kartta doğrulandı.
"""
import signal
import sys
import time

import spidev
from gpiozero import DigitalOutputDevice

HAT_IO_EN = DigitalOutputDevice(12, initial_value=False)
LED_EN = DigitalOutputDevice(13, initial_value=False)
DIG1 = DigitalOutputDevice(24, initial_value=False)
DIG2 = DigitalOutputDevice(25, initial_value=False)
spi = spidev.SpiDev(); spi.open(0, 0); spi.max_speed_hz = 500_000; spi.mode = 0

RAKAM = [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F]
seg = lambda d: (~d) & 0xFF
gonder = lambda s, l: spi.xfer2([s & 0xFF, l & 0xFF])

signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(SystemExit(0)))
signal.signal(signal.SIGHUP, lambda *_: (_ for _ in ()).throw(SystemExit(0)))

dakika = float(sys.argv[1]) if len(sys.argv) > 1 else 15
try:
    HAT_IO_EN.on(); gonder(0xFF, 0x00); LED_EN.on()
    bitis = time.monotonic() + dakika * 60
    sayi, adim, sonraki = 0, 0, time.monotonic()
    while time.monotonic() < bitis:
        if time.monotonic() >= sonraki:
            sayi = (sayi + 1) % 100
            adim = (adim + 1) % 14
            sonraki += 0.25
        k = adim if adim < 8 else 14 - adim          # ileri-geri yürüyen ışık
        led = 1 << k
        DIG1.off(); DIG2.off(); gonder(seg(RAKAM[sayi // 10]), led); DIG1.on(); time.sleep(0.004)
        DIG1.off(); DIG2.off(); gonder(seg(RAKAM[sayi % 10]), led); DIG2.on(); time.sleep(0.004)
finally:
    DIG1.off(); DIG2.off()
    try:
        gonder(0xFF, 0x00)
    except Exception:
        pass
    LED_EN.off(); HAT_IO_EN.off(); spi.close()
