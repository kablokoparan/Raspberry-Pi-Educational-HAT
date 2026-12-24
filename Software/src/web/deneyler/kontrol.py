#!/usr/bin/env python3
"""Elle kontrol: sayfadan göstergeye yazı, LED'leri tek tek aç/kapat, parlaklık ayarı.
Kart üzerindeki anahtar ve buton durumları da sayfada canlı görünür."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, Komutlar, durum, log, metin_desen

hat = HAT(pwm=True, girisler=True)
kom = Komutlar()
metin, led = "--", 0x00
say, sayi, sonraki = False, 0, 0.0             # "Say" düğmesi: 00-99, saniyede 2
try:
    hat.ac()
    log("Elle kontrol hazır. Sayfadan yazı ve LED seçin.")
    sol, sag = metin_desen(metin)
    while True:
        for k in kom.al():
            if "say" in k:
                say, sayi, sonraki = bool(k["say"]), 0, time.monotonic()
                log("Sayma başladı" if say else "Sayma durdu"); durum(say=say)
            if "metin" in k:
                if say:
                    say = False; durum(say=False)
                metin = str(k["metin"])[:5]
                sol, sag = metin_desen(metin)
                log(f"Gösterge: '{metin}'")
            if "led" in k:
                led = int(k["led"]) & 0xFF
                log(f"LED baytı: 0x{led:02X} ({led:08b})")
            if "parlaklik" in k:
                hat.parlaklik_ayarla(k["parlaklik"])
        if say and time.monotonic() >= sonraki:
            sonraki = time.monotonic() + 0.5
            sol, sag = metin_desen(f"{sayi:02d}")
            sayi = (sayi + 1) % 100
        hat.girisler()
        hat.tara(sol, sag, led)
finally:
    hat.kapat()
