#!/usr/bin/env python3
"""Y10: MCP4725 DAC'a 5 kod yazılır, AIN2 ile geri ölçülür, 64 adım tarama yapılır.
Sonra elle kontrol: sayfadaki kaydırıcı ya da karttaki butonlar (BTN2 azalt, BTN3 arttır, BTN4 = 0 V).
Gösterge verilen gerilimi volt olarak yazar (1.7 = 1,7 V). Çıkışta DAC 0'a çekilir."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, VDD, ArkaADC, Dugmeler, Komutlar, cubuk, durum, log, sonuc, volt_desen

ADIM, TUT_BEKLEME, TUT_ARALIK = 61, 0.5, 0.06          # 61 kod = 0,05 V
hat = HAT(i2c=True, girisler=True)
kom, dugme, olcer = Komutlar(), Dugmeler(), None


def volt(kod):
    return kod * VDD / 4096


def yaz_tr(v):
    return f"{v:.2f}".replace(".", ",")


try:
    hat.ac()
    if not hat.dac_var():
        log("MCP4725 (0x62) yanıt vermiyor; DAC testi yapılamadı. Göstergede '--'.")
        durum(adim="DAC cevap vermiyor.")
        while True:
            hat.goster(0x40, 0x40, 0x00, 1.0)
    log(f"Vout = kod x VDD / 4096, VDD = {VDD} V")
    en_buyuk = 0.0
    for kod in (0, 1024, 2048, 3072, 4095):
        hat.dac(kod)
        durum(dac=kod, adim=f"Kendi kendine ölçüyor: {yaz_tr(volt(kod))} V verdi")
        hat.goster(*volt_desen(volt(kod)), cubuk(kod / 4095 * 99), 0.6)
        olcum = hat.adc_ort(2, 8)
        hata = (olcum - volt(kod)) * 1000
        if kod >= 1024:
            en_buyuk = max(en_buyuk, abs(hata))
        log(f"kod {kod:4d}: beklenen {volt(kod):.3f} V, ölçülen (AIN2) {olcum:.3f} V, fark {hata:+.1f} mV")
    onceki, azaldi = -1.0, 0
    for i in range(64):
        hat.dac(i * 65)
        time.sleep(0.005)
        v = hat.adc(2)
        if v < onceki - 0.005:
            azaldi += 1
        onceki = v
    log(f"64 adım tarama: {'çıkış hep arttı' if not azaldi else f'{azaldi} adımda azaldı'}")
    sonuc(en_buyuk <= 20 and not azaldi, f"En büyük fark {en_buyuk:.1f} mV (hedef ±20 mV)")
    log("Sıra sizde: kaydırıcı ya da BTN3 (arttır), BTN2 (azalt), BTN4 (0 V).")

    kod, yon, sonraki, son_log = hat.dac(0), 0, 0.0, 0
    olcer = ArkaADC(hat, kanallar=(2,), periyot=0.05); olcer.start()
    yazilan = None
    while True:
        yeni = kod
        for k in kom.al():
            if "kod" in k:
                yeni = max(0, min(4095, int(k["kod"])))
        basili, basilan = dugme.guncelle(hat.girisler()[1])
        simdi, simdiki_yon = time.monotonic(), basili[2] - basili[1]
        if basilan[3]:
            yeni = 0
        elif basilan[2] or basilan[1]:
            yeni, sonraki = kod + ADIM * (1 if basilan[2] else -1), simdi + TUT_BEKLEME
        elif simdiki_yon and simdi >= sonraki:
            yeni, sonraki = kod + ADIM * simdiki_yon, simdi + TUT_ARALIK
        yeni = max(0, min(4095, yeni))
        if yeni != kod or yazilan is None:
            kod = yazilan = hat.dac(yeni)
            son_log = simdi
            durum(dac=kod, adim=f"J6 çıkışı: {yaz_tr(volt(kod))} V")
        elif son_log and simdi - son_log > 0.6:            # değer durulunca kayda bir satır
            son_log = 0
            v = olcer.deger[2]
            log(f"J6 = {volt(kod):.2f} V (kod {kod})" + ("" if v is None else f", ölçülen {v:.2f} V"))
        hat.goster(*volt_desen(volt(kod)), cubuk(kod / 4095 * 99), 0.02)
finally:
    if olcer:
        olcer.calis = False; olcer.join(0.5)
    try:
        if hat.dac_var():
            hat.dac(0)
            durum(dac=0)
    except Exception:
        pass
    hat.kapat()
