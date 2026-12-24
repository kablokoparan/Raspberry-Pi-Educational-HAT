#!/usr/bin/env python3
"""Lab 5: sonlu durum makinesi (Moore). Örnek senaryo: yaya butonlu trafik ışığı.
(Laboratuvarda her gruba farklı senaryo verilir; bu, kart üzerinde gösterilecek örnek senaryodur.)

Hikâye: Araçlara normalde yeşil yanar. Yaya butona basarsa (BTN1) araç yeşili en az 4 saniye yandıktan
sonra sarıya, sonra kırmızıya döner ve yayalara yeşil yanar. Yaya yeşilinin sonunda yaya ışığı yanıp söner,
araçlara kırmızı-sarı yanar ve tekrar yeşile dönülür. Gece anahtarı (SW1) açıkken sarı yanıp söner.
Reset: BTN4.

Girişler : BTN1 = yaya isteği (kilitlenir), SW1 = gece modu, BTN4 = reset
Çıkışlar : LED 0 araç kırmızı, LED 1 araç sarı, LED 2 araç yeşil, LED 5 yaya isteği bekliyor,
           LED 6 yaya kırmızı, LED 7 yaya yeşil
Gösterge : sol = durum numarası, sağ = durumda kalan saniye"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, HARF, RAKAM, Dugmeler, Testbench, durum, log, sonuc

hz = 1.0
hz = max(0.5, min(10.0, hz))

# durum: (ad, kodlama, süre (saat), Moore çıkışı LED baytı)
S0, S1, S2, S3, S4, S5 = range(6)
DURUM = {
    S0: ("ARAÇ YEŞİL", 4, 0b0100_0100),     # araç yeşil + yaya kırmızı
    S1: ("ARAÇ SARI", 2, 0b0100_0010),
    S2: ("YAYA YEŞİL", 5, 0b1000_0001),     # araç kırmızı + yaya yeşil
    S3: ("YAYA BİTİYOR", 3, 0b1000_0001),   # yaya yeşil yanıp söner
    S4: ("KIRMIZI-SARI", 1, 0b0100_0011),
    S5: ("GECE", 1, 0b0000_0010),           # sarı yanıp söner
}


def sonraki(s, sayac, istek, gece, rst):
    """Durum kaydı + sonraki durum mantığı. (yeni durum, yeni sayaç) döndürür."""
    if rst:
        return S0, 0
    if gece:
        return S5, 0
    if s == S5:
        return S0, 0
    bitti = sayac + 1 >= DURUM[s][1]
    if s == S0:
        return (S1, 0) if bitti and istek else (S0, min(sayac + 1, DURUM[S0][1]))
    if not bitti:
        return s, sayac + 1
    return {S1: S2, S2: S3, S3: S4, S4: S0}[s], 0


def cikis(s, faz):
    led = DURUM[s][2]
    if s == S3 and faz:
        led &= ~0x80                         # yaya yeşil yanıp söner
    if s == S5 and faz:
        led = 0
    return led


log("Durum kodlaması ve Moore çıkışları:")
log("   Durum  Kod  Ad              Süre  LED (7..0)")
for k, (ad, sure, led) in DURUM.items():
    log(f"   S{k}     {k:03b}  {ad:<15} {sure} s   {led:08b}")
log("Geçiş tablosu (öncelik: reset > gece > diğer):")
log("   herhangi, rst=1                    -> S0")
log("   herhangi, gece=1                   -> S5")
log("   S5, gece=0                         -> S0")
log("   S0, süre doldu VE yaya isteği=1    -> S1   (aksi halde S0'da kalır)")
log("   S1 -> S2 -> S3 -> S4 -> S0          (her biri süresi dolunca)")

tb = Testbench("Lab5 FSM")
s, c = S0, 0
iz = []
for t in range(30):                           # istek yokken S0'da kalmalı
    s, c = sonraki(s, c, 0, 0, 0)
tb.kontrol(s, S0, "istek yokken araç yeşilde kalır", yaz=True)
for t in range(40):
    s, c = sonraki(s, c, 1 if t < 3 else 0, 0, 0)
    iz.append(s)
gecis = [x for i, x in enumerate(iz) if i == 0 or x != iz[i - 1]]
tb.kontrol(gecis[:5], [S1, S2, S3, S4, S0], "yaya isteği tam çevrimi S1 -> S2 -> S3 -> S4 -> S0", yaz=True)
s, c = sonraki(S2, 1, 0, 1, 0)
tb.kontrol(s, S5, "gece anahtarı her durumdan S5'e götürür", yaz=True)
s, c = sonraki(S3, 1, 1, 1, 1)
tb.kontrol(s, S0, "reset her şeyden önce gelir", yaz=True)
ok = tb.bitir()
sonuc(ok, f"Durum makinesi testi {tb.gecen}/{tb.toplam} PASSED. Saat {hz} Hz.")

hat = HAT(girisler=True)
dug = Dugmeler()
s, c, istek, faz = S0, 0, 0, 0
try:
    hat.ac()
    log("Canlı: BTN1 = yaya butonu, SW1 = gece modu, BTN4 = reset. Durdur ile çıkılır.")
    periyot = 1 / hz
    zaman = time.monotonic() + periyot
    yanip = time.monotonic()
    while True:
        sw, bt = hat.girisler()
        kar, bas = dug.guncelle(bt)
        if bas[0] and not istek:
            istek = 1
            log("Yaya butona bastı (istek kaydedildi)")
        if time.monotonic() >= zaman:          # saat kenarı
            zaman += periyot
            eski = s
            s, c = sonraki(s, c, istek, sw[0], kar[3])
            if s == S2:
                istek = 0                       # yaya geçişi başladı, istek temizlenir
            if s != eski:
                log(f"S{eski} {DURUM[eski][0]}  ->  S{s} {DURUM[s][0]}")
            durum(adim=f"S{s} {DURUM[s][0]}" + ("  ·  yaya bekliyor" if istek else ""))
        if time.monotonic() - yanip > 0.25:
            yanip, faz = time.monotonic(), faz ^ 1
        kalan = max(0, DURUM[s][1] - c) if s != S5 else 0
        sag = HARF["-"] if s == S5 else RAKAM[min(9, kalan)]
        hat.tara(RAKAM[s], sag, cikis(s, faz) | istek << 5)
finally:
    hat.kapat()
