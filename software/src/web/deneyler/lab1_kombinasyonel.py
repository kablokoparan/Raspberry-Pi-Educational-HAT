#!/usr/bin/env python3
"""Lab 1: kombinasyonel devre (Comb1). F = 1 olan mintermler parametre olarak verilir.
Doğruluk tablosu, kanonik SOP/POS, en sade SOP/POS (Quine-McCluskey) ve Verilog ifadesi çıkarılır.
Kartta: A = SW1, B = SW2, C = SW3, (D = SW4), F = LED 0. Gösterge: sol = giriş kombinasyonu, sağ = F."""
import itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, HEX, RAKAM, Testbench, durum, log, sonuc

metin = sys.argv[1] if len(sys.argv) > 1 else "1,3,5,6,7"
try:
    M = sorted({int(x) for x in metin.replace(";", ",").replace(" ", ",").split(",") if x.strip() != ""})
except ValueError:
    log(f"Minterm listesi okunamadı: '{metin}'. Örnek: 1,3,5,6,7"); M = [1, 3, 5, 6, 7]
n = 4 if any(m >= 8 for m in M) else 3            # 8 ve üstü minterm varsa 4 giriş (D = SW4)
AD = "ABCD"[:n]
M = [m for m in M if 0 <= m < 2 ** n]


def asal_carpanlar(terimler):
    """(deger, maske) çiftleri; maske bitleri 'fark etmez'."""
    grup = {(m, 0) for m in terimler}
    asal = set()
    while grup:
        yeni, kullanildi = set(), set()
        for (v1, m1), (v2, m2) in itertools.combinations(sorted(grup), 2):
            if m1 == m2 and bin(v1 ^ v2).count("1") == 1:
                yeni.add((v1 & ~(v1 ^ v2), m1 | (v1 ^ v2)))
                kullanildi |= {(v1, m1), (v2, m2)}
        asal |= grup - kullanildi
        grup = yeni
    return sorted(asal)


def kapsar(t, m):
    v, mask = t
    return (m & ~mask) == (v & ~mask)


def en_sade(terimler):
    if not terimler:
        return []
    P = asal_carpanlar(terimler)
    for k in range(1, len(P) + 1):
        adaylar = [c for c in itertools.combinations(P, k) if all(any(kapsar(t, m) for t in c) for m in terimler)]
        if adaylar:
            return min(adaylar, key=lambda c: sum(n - bin(t[1]).count("1") for t in c))
    return P


def sop_yaz(c):
    if not c:
        return "0"
    out = []
    for v, mask in c:
        lit = [AD[i] + ("" if v >> (n - 1 - i) & 1 else "'") for i in range(n) if not mask >> (n - 1 - i) & 1]
        out.append("".join(lit) or "1")
    return " + ".join(out)


def pos_yaz(c):
    """F' için en sade SOP -> De Morgan ile F için POS."""
    if not c:
        return "1"
    out = []
    for v, mask in c:
        lit = [AD[i] + ("'" if v >> (n - 1 - i) & 1 else "") for i in range(n) if not mask >> (n - 1 - i) & 1]
        out.append("(" + " + ".join(lit) + ")" if len(lit) > 1 else (lit[0] if lit else "0"))
    return "".join(out)


def verilog(c):
    if not c:
        return "1'b0"
    out = []
    for v, mask in c:
        lit = [("" if v >> (n - 1 - i) & 1 else "~") + AD[i].lower() for i in range(n) if not mask >> (n - 1 - i) & 1]
        out.append("(" + " & ".join(lit) + ")" if len(lit) > 1 else (lit[0] if lit else "1'b1"))
    return " | ".join(out)


maxterm = [m for m in range(2 ** n) if m not in M]
sop, pos_c = en_sade(M), en_sade(maxterm)
sade_sop, sade_pos = sop_yaz(sop), pos_yaz(pos_c)
ifade_c = verilog(sop)


def F(m):
    return int(any(kapsar(t, m) for t in sop)) if sop else 0


log(f"{n} girişli devre, F = 1 olan mintermler: {', '.join(map(str, M)) or '(yok)'}")
log("Doğruluk tablosu:")
log("   " + " ".join(AD) + " | F")
for m in range(2 ** n):
    log("   " + " ".join(str(m >> (n - 1 - i) & 1) for i in range(n)) + f" | {int(m in M)}    (m{m})")
log(f"Kanonik SOP : F = Σm({', '.join(map(str, M))})")
log(f"Kanonik POS : F = ΠM({', '.join(map(str, maxterm))})")
log(f"En sade SOP : F = {sade_sop}")
log(f"En sade POS : F = {sade_pos}")
log(f"Verilog     : assign f = {ifade_c};")

tb = Testbench("Comb1")
for m in range(2 ** n):
    tb.kontrol(F(m), int(m in M), f"{''.join(str(m >> (n - 1 - i) & 1) for i in range(n))} -> F={F(m)}")
ok = tb.bitir()
durum(adim=f"F = {sade_sop}")
sonuc(ok, f"En sade ifade F = {sade_sop} ; testbench {tb.gecen}/{tb.toplam} PASSED")

hat = HAT(girisler=True)
try:
    hat.ac()
    log(f"Canlı: {', '.join(f'{AD[i]} = SW{i + 1}' for i in range(n))}, F = LED 0. Durdur ile çıkılır.")
    onceki = None
    while True:
        sw, _ = hat.girisler()
        m = sum(sw[i] << (n - 1 - i) for i in range(n))
        f = F(m)
        if m != onceki:
            log(f"{' '.join(f'{AD[i]}={sw[i]}' for i in range(n))}  (m{m})  ->  F={f}")
            onceki = m
        hat.tara(HEX[m], RAKAM[f], f)
finally:
    hat.kapat()
