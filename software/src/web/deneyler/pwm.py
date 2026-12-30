#!/usr/bin/env python3
"""Y06: LED_EN (GPIO13) 1 kHz PWM ile parlaklık: %0, %25, %50, %100, sonra nefes efekti."""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, RAKAM, NOKTA, durum, log, sonuc

hat = HAT(pwm=True)
try:
    hat.parlaklik = 0
    hat.ac()
    while True:
        for d in (0, 25, 50, 100):
            log(f"Doluluk %{d}")
            durum(adim=f"Doluluk %{d}")
            hat.parlaklik_ayarla(d)
            hat.goster(RAKAM[8] | NOKTA, RAKAM[8] | NOKTA, 0xFF, 4)
        log("Nefes efekti (yumuşak artıp azalma)")
        durum(adim="Nefes efekti")
        bas = time.monotonic()
        while time.monotonic() - bas < 8:
            y = round(50 - 50 * math.cos((time.monotonic() - bas) * math.pi / 2))
            if y != hat.parlaklik:
                hat.parlaklik_ayarla(y)
            hat.tara(RAKAM[8], RAKAM[8], 0xFF)
finally:
    hat.kapat()
