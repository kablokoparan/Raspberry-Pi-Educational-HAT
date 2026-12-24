#!/usr/bin/env python3
"""Y07: anahtar ve buton okuma. LED 0-3 = SW1-4, LED 4-7 = BTN1-4, gösterge = anahtarların oluşturduğu sayı 00-15.
Her buton basışı 20 ms sıçrama önleme ile sayılır."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, durum, log, sayi_desen, sonuc

SICRAMA = 0.020
hat = HAT(girisler=True)
sayac = [0, 0, 0, 0]
sw_degisim = [0, 0, 0, 0]
try:
    hat.ac()
    log("Anahtarları çevirin, butonlara basın. Durdurana kadar sürer.")
    kararli, aday, aday_t = [0] * 4, [0] * 4, [0.0] * 4
    onceki_sw = None
    while True:
        sw, bt = hat.girisler()
        simdi = time.monotonic()
        for i in range(4):
            if bt[i] != aday[i]:
                aday[i], aday_t[i] = bt[i], simdi
            elif bt[i] != kararli[i] and simdi - aday_t[i] >= SICRAMA:
                kararli[i] = bt[i]
                if bt[i]:
                    sayac[i] += 1
                    log(f"BTN{i + 1} basıldı (toplam {sayac[i]})")
                    durum(sayac=sayac)
        if onceki_sw is not None:
            for i in range(4):
                if sw[i] != onceki_sw[i]:
                    sw_degisim[i] += 1
                    log(f"SW{i + 1} -> {'AKTİF (aşağı)' if sw[i] else 'pasif'}  ({sw_degisim[i]}. değişim)")
        onceki_sw = sw
        deger = sum(b << i for i, b in enumerate(sw))          # SW1 en düşük bit
        led = sum(b << i for i, b in enumerate(sw)) | sum(b << (i + 4) for i, b in enumerate(kararli))
        sol, sag = sayi_desen(deger)
        hat.tara(sol, sag, led)
finally:
    log("Buton sayıları: " + " / ".join(f"BTN{i + 1}={n}" for i, n in enumerate(sayac)))
    log("Anahtar değişimleri: " + " / ".join(f"SW{i + 1}={n}" for i, n in enumerate(sw_degisim)))
    sonuc(None, f"Butonlar {sayac[0]}/{sayac[1]}/{sayac[2]}/{sayac[3]} basış; sayılarınızla eşleşiyor mu?")
    hat.kapat()
