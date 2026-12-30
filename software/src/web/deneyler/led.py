#!/usr/bin/env python3
"""Y04 (LED kısmı): yürüyen 1 ile 8 LED'in her biri sırayla, sonra hepsi birden."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, durum, log, sonuc

hat = HAT()
try:
    hat.ac()
    t = 0
    while True:
        t += 1
        log(f"Tur {t}: LED 0 -> 7 tek tek")
        for i in range(8):
            durum(adim=f"LED {i}  (U4 Q{'ABCDEFGH'[i]}, bayt 0x{1 << i:02X})")
            hat.sabit(0xFF, 1 << i)
            time.sleep(0.5)
        log("8 LED birden (0xFF)")
        durum(adim="8 LED birden")
        hat.sabit(0xFF, 0xFF); time.sleep(2)
        hat.sabit(0xFF, 0x00); time.sleep(0.5)
finally:
    hat.kapat()
