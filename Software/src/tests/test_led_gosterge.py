#!/usr/bin/env python3
"""Raspberry Pi Educational HAT: 8 LED ve 2 haneli gösterge testi (SPI, I2C gerekmez).

Bağlantılar karttan doğrulandı:
  SPI0: MOSI GPIO10 -> U7 -> U4 SER, U4 QH' -> U5 SER (ilk gönderilen bayt U5'e ulaşır)
  SCLK GPIO11, LATCH = CE0 GPIO8 (xfer sonunda yükselir -> kilitler)
  U4 bit0 = QA = D4 ... bit7 = QH = D11, LED'ler aktif-yüksek
  U5 bit0 = SEG_A ... bit6 = SEG_G, bit7 = DP, segmentler aktif-düşük (ortak anot)
  HAT_IO_EN GPIO12 (tampon + röle), LED_EN GPIO13 (595 çıkışları), DIG1 GPIO24, DIG2 GPIO25 (yüksek = hane açık)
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

spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 500_000
spi.mode = 0

RAKAM = {0: 0x3F, 1: 0x06, 2: 0x5B, 3: 0x4F, 4: 0x66, 5: 0x6D, 6: 0x7D, 7: 0x07, 8: 0x7F, 9: 0x6F}
SONUK = 0xFF  # tüm segmentler sönük (aktif-düşük)


def seg(desen, nokta=False):
    return (~(desen | (0x80 if nokta else 0))) & 0xFF


def gonder(seg_bayt, led_bayt):
    spi.xfer2([seg_bayt & 0xFF, led_bayt & 0xFF])  # 1. bayt U5'e, 2. bayt U4'e


def goster(b1, b2, ledler, sure):
    bitis = time.monotonic() + sure
    while time.monotonic() < bitis:
        DIG1.off(); DIG2.off(); gonder(b1, ledler); DIG1.on(); time.sleep(0.004)
        DIG1.off(); DIG2.off(); gonder(b2, ledler); DIG2.on(); time.sleep(0.004)
    DIG1.off(); DIG2.off()


def faz(ad):
    print(f"{time.strftime('%H:%M:%S')}  {ad}", flush=True)


def kapat(*_):
    raise SystemExit(0)


signal.signal(signal.SIGTERM, kapat)
signal.signal(signal.SIGHUP, kapat)

try:
    # SR-03 açılış sırası: tampon aç -> "hepsi sönük" yükle -> LED_EN en son
    HAT_IO_EN.on()
    gonder(SONUK, 0x00)
    LED_EN.on()
    tur = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    for t in range(1, tur + 1):
        faz(f"--- tur {t}/{tur}")
        faz("A: LED'ler tek tek D4 -> D11")
        for _ in range(2):
            for i in range(8):
                gonder(SONUK, 1 << i)
                time.sleep(0.4)
        faz("B: 8 LED birden")
        gonder(SONUK, 0xFF); time.sleep(2)
        gonder(SONUK, 0x00)
        faz("C: iki hanede 8. (tüm segmentler + nokta)")
        goster(seg(RAKAM[8], True), seg(RAKAM[8], True), 0x00, 3)
        faz("D: sadece HANE 1 -> 1")
        goster(seg(RAKAM[1]), SONUK, 0x00, 2)
        faz("D: sadece HANE 2 -> 2")
        goster(SONUK, seg(RAKAM[2]), 0x00, 2)
        for sayi in (0, 15, 50, 99):
            faz(f"E: sayı {sayi:02d}")
            goster(seg(RAKAM[sayi // 10]), seg(RAKAM[sayi % 10]), 0x00, 2.5)
    faz("bitti")
finally:
    DIG1.off(); DIG2.off()
    try:
        gonder(SONUK, 0x00)
    except Exception:
        pass
    LED_EN.off()
    HAT_IO_EN.off()
    spi.close()
