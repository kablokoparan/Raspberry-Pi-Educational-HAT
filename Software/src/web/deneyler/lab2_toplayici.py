#!/usr/bin/env python3
"""Lab 2: 2 bitlik toplayıcı/çıkarıcı (addsub2_top). İki 1 bitlik hücre: tam toplayıcı + tam çıkarıcı + 2'ye 1 MUX.
Kartta: A0 = SW1, A1 = SW2, B0 = SW3, B1 = SW4, S = BTN1 (her basışta toplama/çıkarma değişir; FPGA'daki sw[4]).
LED 0 = R0, LED 1 = R1, LED 2 = Cout/Borç, LED 7 = çıkarma modu. Gösterge: işlemin sonucu."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, RAKAM, HARF, Dugmeler, Testbench, durum, log, sonuc


def tam_toplayici(a, b, c):        # s = a ^ b ^ c ; cout = ab + c(a ^ b)
    return a ^ b ^ c, (a & b) | (c & (a ^ b))


def tam_cikarici(a, b, bi):        # d = a ^ b ^ bi ; bout = a'b + bi(a ^ b)'
    return a ^ b ^ bi, ((1 - a) & b) | (bi & (1 - (a ^ b)))


def mux(s, x0, x1):
    return x1 if s else x0


def hucre(a, b, ci, s):
    t, c = tam_toplayici(a, b, ci)
    d, bo = tam_cikarici(a, b, ci)
    return mux(s, t, d), mux(s, c, bo)


def addsub2(sw):                   # sw[4:0] -> led[7:0]
    a0, a1, b0, b1, s = (sw >> 0) & 1, (sw >> 1) & 1, (sw >> 2) & 1, (sw >> 3) & 1, (sw >> 4) & 1
    r0, c0 = hucre(a0, b0, 0, s)
    r1, c1 = hucre(a1, b1, c0, s)
    return r0 | r1 << 1 | c1 << 2 | s << 7


log("Hücre denklemleri: Toplam = A ^ B ^ Cin, Elde = AB + Cin(A ^ B); Fark = A ^ B ^ Bin, Borç = A'B + Bin(A ^ B)'")
log("  S | A  | B  | İşlem | Beklenen (CB R) | Devre (CB R) | Durum")
tb = Testbench("tb_addsub2")
for s in (0, 1):
    for a in range(4):
        for b in range(4):
            led = addsub2(a | b << 2 | s << 4)
            br, bcb = ((a + b) % 4, int(a + b > 3)) if s == 0 else ((a - b + 4) % 4, int(a < b))
            dr, dcb = led & 3, led >> 2 & 1
            ok = (dr, dcb) == (br, bcb)
            tb.toplam += 1; tb.gecen += ok
            log(f"  {s} | {a:02b} | {b:02b} | {a} {'-' if s else '+'} {b} |      {bcb}  {br:02b}       |     {dcb}  {dr:02b}    | {'OK' if ok else 'HATA <<<'}")
ok = tb.bitir()
sonuc(ok, f"Testbench {tb.gecen}/{tb.toplam} OK. Kartta SW1-SW4 = A, B; BTN1 = toplama/çıkarma.")

hat = HAT(girisler=True)
dug = Dugmeler()
s = 0
try:
    hat.ac()
    log("Canlı: SW1-SW2 = A (A0, A1), SW3-SW4 = B (B0, B1), BTN1 = S. Durdur ile çıkılır.")
    onceki = None
    while True:
        sw, bt = hat.girisler()
        _, bas = dug.guncelle(bt)
        if bas[0]:
            s ^= 1
        a, b = sw[0] | sw[1] << 1, sw[2] | sw[3] << 1
        led = addsub2(a | b << 2 | s << 4)
        r, cb = led & 3, led >> 2 & 1
        if s == 0:
            deger = cb << 2 | r                       # Cout R1 R0 birlikte 0-6
            sol, sag = RAKAM[deger // 10] if deger >= 10 else 0, RAKAM[deger % 10]
        else:
            fark = a - b
            sol, sag = (HARF["-"] if fark < 0 else 0), RAKAM[abs(fark)]
        if (a, b, s) != onceki:
            log(f"A={a} ({a:02b})  B={b} ({b:02b})  {'A - B' if s else 'A + B'}  ->  R={r:02b}  {'Borç' if s else 'Elde'}={cb}"
                + (f"  (sonuç {cb << 2 | r})" if not s else f"  (gerçek fark {a - b})"))
            durum(adim=f"{'Çıkarma' if s else 'Toplama'}: {a} {'-' if s else '+'} {b}")
            onceki = (a, b, s)
        hat.tara(sol, sag, led)
finally:
    hat.kapat()
