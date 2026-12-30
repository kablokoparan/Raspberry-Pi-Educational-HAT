#!/usr/bin/env python3
"""Lab Intro: 2'ye 1 MUX (Mux2x1). a = SW1, b = SW2, s = SW3, c = LED 7.
s = 0 iken c = a, s = 1 iken c = b. Gösterge: sol = seçilen giriş (A/b), sağ = c."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, HARF, RAKAM, Testbench, durum, log, sonuc


def mux2x1(a, b, s):                     # assign c = s ? b : a;  ==  (~s & a) | (s & b)
    return ((1 - s) & a) | (s & b)


tb = Testbench("Intro_Mux2x1")
for s in (0, 1):
    for a in (0, 1):
        for b in (0, 1):
            tb.kontrol(mux2x1(a, b, s), b if s else a, f"a={a} b={b} s={s} -> y={mux2x1(a, b, s)}", yaz=True)
ok = tb.bitir()
sonuc(ok, f"Testbench {tb.gecen}/{tb.toplam} PASSED. Kartta SW1-SW3 ile deneyin.")

hat = HAT(girisler=True)
try:
    hat.ac()
    log("Canlı: SW1 = a, SW2 = b, SW3 = s, LED 7 = c. Durdur ile çıkılır.")
    onceki = None
    while True:
        sw, _ = hat.girisler()
        a, b, s = sw[0], sw[1], sw[2]
        c = mux2x1(a, b, s)
        if (a, b, s) != onceki:
            log(f"a={a} b={b} s={s}  ->  c={c}  ({'a' if s == 0 else 'b'} seçili)")
            durum(adim=f"s={s}: çıkış {'a' if s == 0 else 'b'} girişini izliyor, c={c}")
            onceki = (a, b, s)
        hat.tara(HARF["A"] if s == 0 else HARF["B"], RAKAM[c], c << 7)
finally:
    hat.kapat()
