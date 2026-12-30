#!/usr/bin/env python3
"""Y05: göstergede 00-99 sayaç, LED'lerde ileri-geri yürüyen ışık (çoklama testi)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, durum, log, sayi_desen, sonuc

adim_s = 0.5
hat = HAT()
try:
    hat.ac()
    log(f"Sayaç başladı (adım {adim_s} s). Durdurana kadar sürer.")
    sayi, k, sonraki, bas = 0, 0, time.monotonic() + adim_s, time.monotonic()
    tur = 0
    while True:
        if time.monotonic() >= sonraki:
            sayi = (sayi + 1) % 100
            k = (k + 1) % 14
            sonraki = max(sonraki + adim_s, time.monotonic() + adim_s / 2)      # gecikme olursa sayılar üst üste binmez
            if sayi == 0:
                tur += 1
                sure = time.monotonic() - bas
                log(f"{tur}. tur tamam; hane başına tarama ≈ {hat.cerceve / 2 / sure:.0f} Hz")
        led = 1 << (k if k < 8 else 14 - k)
        sol, sag = sayi_desen(sayi)
        hat.tara(sol, sag, led)
finally:
    sure = max(0.001, time.monotonic() - bas) if "bas" in dir() else 1
    if "hat" in dir() and hat.cerceve:
        hz = hat.cerceve / 2 / sure
        sonuc(hz >= 100 if hz else None, f"Hane başına tarama ≈ {hz:.0f} Hz (hedef ≥ 100 Hz). Titreme/gölge gözle kontrol edilir.")
    hat.kapat()
