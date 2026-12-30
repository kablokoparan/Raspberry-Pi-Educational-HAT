#!/usr/bin/env python3
"""Lab 3: 8 bitlik öncelik kodlayıcı (PriorityEncode8). code = 1 olan en anlamlı bitin numarası, z = tüm girişler 0.
Kartta: in[0..3] = SW1..SW4, in[4..7] = BTN1..BTN4 (basılı tutulur; BTN4 = in[7] en yüksek öncelik).
LED 0-2 = code[0..2], LED 7 = z. Gösterge: sağ hane code, tüm girişler 0 iken '--'."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, HARF, RAKAM, Testbench, durum, log, sonuc


def priority_encode8(giris):
    for i in range(7, -1, -1):          # if (in[7]) code = 7; else if (in[6]) ...
        if giris >> i & 1:
            return i, 0
    return 0, 1


tb = Testbench("PriorityEncode8")
for giris in range(256):
    code, z = priority_encode8(giris)
    bek_code = giris.bit_length() - 1 if giris else 0
    tb.kontrol((code, z), (bek_code, int(giris == 0)), f"in={giris:08b} -> code={code:03b} z={z}", yaz=giris in (0, 1, 2, 4, 8, 16, 32, 64, 128, 255))
ok = tb.bitir()
sonuc(ok, f"Testbench {tb.gecen}/{tb.toplam} (256 girişin hepsi) PASSED")

hat = HAT(girisler=True)
try:
    hat.ac()
    log("Canlı: SW1-SW4 = in[0..3], BTN1-BTN4 = in[4..7] (basılı tutun). Durdur ile çıkılır.")
    onceki = None
    while True:
        sw, bt = hat.girisler()
        giris = sum(b << i for i, b in enumerate(sw + bt))
        code, z = priority_encode8(giris)
        if giris != onceki:
            log(f"in={giris:08b}  ->  code={code} ({code:03b})  z={z}")
            durum(adim=f"in = {giris:08b} -> code = {code}, z = {z}")
            onceki = giris
        sol, sag = (HARF["-"], HARF["-"]) if z else (HARF["C"], RAKAM[code])
        hat.tara(sol, sag, code | z << 7)
finally:
    hat.kapat()
