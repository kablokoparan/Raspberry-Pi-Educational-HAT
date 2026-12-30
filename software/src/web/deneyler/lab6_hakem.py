#!/usr/bin/env python3
"""Lab 6: Hakem (Arbiter) HLSM. A ve B kullanıcıları tek bir kaynağı paylaşır.
Kartta: ra = SW1, rb = SW2, SW3 = adım modu (1 iken saat yalnız BTN3 ile ilerler),
BTN1 = PA'yı arttır (0-3), BTN2 = PB'yi arttır (0-3), BTN3 = elle saat darbesi, BTN4 = rst (adım modunda
bir basış reset'i saatle birlikte uygular).
LED 0 = ga, LED 1 = gb, LED 4 = ra, LED 5 = rb, LED 7 = saat. Gösterge: sol = PA, sağ = PB."""
import os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, RAKAM, Dugmeler, Testbench, durum, log, sonuc

hz = 2.0
hz = max(0.2, min(50.0, hz))
BOSTA, VER_A, VER_B = 0, 1, 2
AD = {BOSTA: "BOŞTA", VER_A: "A'YA VERİLDİ", VER_B: "B'YE VERİLDİ"}


def arbiter(durum_, rst, ra, rb, pa, pb):
    """always @(posedge clk): bir sonraki durum. Moore çıkışları: ga = (durum == VER_A), gb = (durum == VER_B)."""
    if rst:
        return BOSTA
    if durum_ == BOSTA:
        if ra and rb:
            return VER_A if pa >= pb else VER_B      # kural 4: yüksek öncelik, eşitse A
        if ra:
            return VER_A                              # kural 3
        if rb:
            return VER_B
        return BOSTA
    if durum_ == VER_A:
        return VER_A if ra else BOSTA                 # kural 5 ve 6
    return VER_B if rb else BOSTA


def ga_gb(d):
    return int(d == VER_A), int(d == VER_B)


# ---------------- testbench: kurallar 1-7, yönlendirilmiş + rastgele
tb = Testbench("tb_arbiter")
log("Yönlendirilmiş testler:")
d = arbiter(BOSTA, 1, 1, 1, 3, 3)
tb.kontrol(ga_gb(d), (0, 0), "kural 7: rst=1 -> ga=0 gb=0", yaz=True)
tb.kontrol(ga_gb(arbiter(BOSTA, 0, 1, 0, 0, 3)), (1, 0), "kural 3: yalnız A ister -> ga=1", yaz=True)
tb.kontrol(ga_gb(arbiter(BOSTA, 0, 0, 1, 3, 0)), (0, 1), "kural 3: yalnız B ister -> gb=1", yaz=True)
tb.kontrol(ga_gb(arbiter(BOSTA, 0, 1, 1, 1, 2)), (0, 1), "kural 4: ikisi birden, PB > PA -> gb=1", yaz=True)
tb.kontrol(ga_gb(arbiter(BOSTA, 0, 1, 1, 3, 2)), (1, 0), "kural 4: ikisi birden, PA > PB -> ga=1", yaz=True)
tb.kontrol(ga_gb(arbiter(BOSTA, 0, 1, 1, 2, 2)), (1, 0), "kural 4: öncelikler eşit -> A kazanır", yaz=True)
tb.kontrol(ga_gb(arbiter(VER_A, 0, 1, 1, 0, 3)), (1, 0), "kural 5: A sahipken B yüksek öncelikle isterse A korur", yaz=True)
d = arbiter(VER_A, 0, 0, 1, 0, 3)
tb.kontrol(ga_gb(d), (0, 0), "kural 6: A isteği düşer -> boşta", yaz=True)
tb.kontrol(ga_gb(arbiter(d, 0, 0, 1, 0, 3)), (0, 1), "kural 6: bekleyen B bir sonraki saatte alır", yaz=True)
tb.kontrol(ga_gb(arbiter(BOSTA, 0, 0, 0, 1, 1)), (0, 0), "kural 2: istek yok -> grant yok", yaz=True)

log("Rastgele test: 5000 saat çevrimi, kurallar her çevrimde denetleniyor...")
rnd = random.Random(211)
d, onceki_g = BOSTA, (0, 0)
hata0 = len(tb.hatalar)
for t in range(5000):
    rst = int(rnd.random() < 0.02)
    ra, rb = rnd.randint(0, 1), rnd.randint(0, 1)
    pa, pb = rnd.randint(0, 3), rnd.randint(0, 3)
    yeni = arbiter(d, rst, ra, rb, pa, pb)
    ga, gb = ga_gb(yeni)
    tb.kontrol(ga & gb, 0, f"t={t} kural 1")
    tb.kontrol((ga and not ra) or (gb and not rb), False, f"t={t} kural 2")
    if rst:
        tb.kontrol((ga, gb), (0, 0), f"t={t} kural 7")
    elif d == VER_A and ra:
        tb.kontrol(ga, 1, f"t={t} kural 5 (A)")
    elif d == VER_B and rb:
        tb.kontrol(gb, 1, f"t={t} kural 5 (B)")
    elif d in (VER_A, VER_B):
        tb.kontrol((ga, gb), (0, 0), f"t={t} kural 6")
    elif ra and rb:
        tb.kontrol((ga, gb), (1, 0) if pa >= pb else (0, 1), f"t={t} kural 4")
    elif ra or rb:
        tb.kontrol((ga, gb), (ra, rb), f"t={t} kural 3")
    d = yeni
ok = tb.bitir()
sonuc(ok, f"Testbench {tb.gecen}/{tb.toplam} denetim PASSED (10 yönlendirilmiş + 5000 rastgele çevrim)")

hat = HAT(girisler=True)
dug = Dugmeler()
d, pa, pb, clk, onceki_yazi = BOSTA, 0, 0, 0, None
try:
    hat.ac()
    log(f"Canlı: SW1 = ra, SW2 = rb, BTN1/BTN2 = PA/PB, SW3 = adım modu (BTN3 = saat), BTN4 = rst. Saat {hz} Hz.")
    periyot = 1 / hz
    zaman = time.monotonic() + periyot
    clk_sonu = 0.0
    while True:
        sw, bt = hat.girisler()
        kar, bas = dug.guncelle(bt)
        if bas[0]:
            pa = (pa + 1) % 4; log(f"PA = {pa}")
        if bas[1]:
            pb = (pb + 1) % 4; log(f"PB = {pb}")
        ra, rb, adim_modu, rst = sw[0], sw[1], sw[2], kar[3]
        kenar = False
        if adim_modu:
            kenar = bas[2] or bas[3]              # BTN4 adım modunda reset + saat darbesi verir
            rst = int(rst or bas[3])
            zaman = time.monotonic() + periyot
        elif time.monotonic() >= zaman:
            zaman += periyot
            kenar = True
        if kenar:                                 # posedge clk
            clk_sonu = time.monotonic() + min(0.15, periyot / 2)
            eski = d
            d = arbiter(d, rst, ra, rb, pa, pb)
            if d != eski:
                ga, gb = ga_gb(d)
                log(f"clk: ra={ra} rb={rb} PA={pa} PB={pb} rst={rst}  |  {AD[eski]} -> {AD[d]}  (ga={ga} gb={gb})")
        yazi = f"{AD[d]}  ·  ra={ra} rb={rb}  PA={pa} PB={pb}" + ("  ·  saat BTN3'te" if adim_modu else "")
        if yazi != onceki_yazi:
            durum(adim=yazi); onceki_yazi = yazi
        clk = int(time.monotonic() < clk_sonu)
        ga, gb = ga_gb(d)
        hat.tara(RAKAM[pa], RAKAM[pb], ga | gb << 1 | ra << 4 | rb << 5 | clk << 7)
finally:
    hat.kapat()
