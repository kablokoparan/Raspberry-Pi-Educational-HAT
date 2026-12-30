#!/usr/bin/env python3
"""Raspberry Pi Educational HAT: ADC girişini göstergede canlı volt olarak gösterir (1.7 = 1,7 V).

Kullanım: python3 test_adc_canli.py [kanal] [dakika]
  kanal 0 = AIN0, potansiyometre (0-3,3 V)
  kanal 1 = AIN1, J5 harici giriş; bölücü 1/2 olduğu için ekranda J5'teki gerilim (AIN1 x 2) görünür.
Bütün kanallar her değişiklikte ekrana yazılır. HAT_IO_EN açık olduğu için J5 rölesi de kapalı (iletimde).
"""
import signal
import sys
import threading
import time

import smbus
import spidev
from gpiozero import DigitalOutputDevice

KANAL = int(sys.argv[1]) if len(sys.argv) > 1 else 0
DAKIKA = float(sys.argv[2]) if len(sys.argv) > 2 else 15

HAT_IO_EN = DigitalOutputDevice(12, initial_value=False)
LED_EN = DigitalOutputDevice(13, initial_value=False)
HANE = [DigitalOutputDevice(p, initial_value=False) for p in (24, 25)]   # sol, sağ
spi = spidev.SpiDev(); spi.open(0, 0); spi.max_speed_hz = 500_000; spi.mode = 0
bus = smbus.SMBus(1)
RAKAM = [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F]
durum = {"v": [0.0] * 4, "hata": 0, "dur": False}


def gonder(segment, led):
    spi.xfer2([(~segment) & 0xFF, led & 0xFF])


def oku(k):
    cfg = 0x8000 | ((4 + k) << 12) | (1 << 9) | (1 << 8) | (4 << 5) | 3    # tek uçlu, ±4.096 V, 128 SPS
    bus.write_i2c_block_data(0x48, 1, [cfg >> 8, cfg & 0xFF]); time.sleep(0.010)
    d = bus.read_i2c_block_data(0x48, 0, 2); r = (d[0] << 8) | d[1]
    return (r - 65536 if r > 32767 else r) * 4.096 / 32768


def dongu():
    onceki = None
    while not durum["dur"]:
        try:
            v = [oku(k) for k in range(4)]
        except OSError as e:
            durum["hata"] += 1
            if durum["hata"] in (1, 10, 100):
                print(f"{time.strftime('%H:%M:%S')}  I2C hatası ({durum['hata']}): {e}", flush=True)
            time.sleep(0.2); continue
        durum["v"] = v
        if onceki is None or max(abs(a - b) for a, b in zip(v, onceki)) >= 0.05:
            print(time.strftime("%H:%M:%S"), "  ".join(f"AIN{i}={x:.2f}" for i, x in enumerate(v)), flush=True)
            onceki = v
        time.sleep(0.05)


def bitir(*_):
    raise SystemExit(0)


signal.signal(signal.SIGTERM, bitir)
signal.signal(signal.SIGHUP, bitir)
try:
    HAT_IO_EN.on(); gonder(0, 0); LED_EN.on()
    threading.Thread(target=dongu, daemon=True).start()
    bitis = time.monotonic() + DAKIKA * 60
    while time.monotonic() < bitis:
        volt = max(0.0, durum["v"][KANAL] * (2 if KANAL == 1 else 1))
        onda = min(99, round(volt * 10))
        led = (1 << min(8, round(volt / (5.0 if KANAL == 1 else 3.3) * 8))) - 1
        for h, desen in ((0, RAKAM[onda // 10] | 0x80), (1, RAKAM[onda % 10])):
            HANE[0].off(); HANE[1].off(); gonder(desen, led); HANE[h].on(); time.sleep(0.003)
finally:
    durum["dur"] = True
    HANE[0].off(); HANE[1].off()
    try:
        gonder(0, 0)
    except Exception:
        pass
    LED_EN.off(); HAT_IO_EN.off(); spi.close()
