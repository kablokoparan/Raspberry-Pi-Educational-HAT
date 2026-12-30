#!/usr/bin/env python3
"""Y08: I2C tarama ve cihaz başlatma."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import ADS1115, MCP4725, durum, log, smbus, sonuc

bus = smbus.SMBus(1)
bulunan = []
log("I2C-1 hattı taranıyor (0x03-0x77)...")
for a in range(0x03, 0x78):
    try:
        if 0x30 <= a <= 0x37 or 0x50 <= a <= 0x5F:
            bus.read_byte(a)
        else:
            bus.write_quick(a)
        bulunan.append(a)
    except OSError:
        pass
durum(i2c=bulunan)
log("Bulunan adresler: " + (", ".join(f"0x{a:02X}" for a in bulunan) or "HİÇBİRİ"))
log(f"  0x48 ADS1115 (ADC) : {'VAR' if ADS1115 in bulunan else 'YOK'}")
log(f"  0x62 MCP4725 (DAC) : {'VAR' if MCP4725 in bulunan else 'YOK'}")

ads_ok = False
if ADS1115 in bulunan:
    yaz = 0x4383                      # AIN0, ±4.096 V, tek atış, 128 SPS, karşılaştırıcı kapalı
    bus.write_i2c_block_data(ADS1115, 1, [yaz >> 8, yaz & 0xFF])
    time.sleep(0.01)
    d = bus.read_i2c_block_data(ADS1115, 1, 2)
    oku = (d[0] << 8) | d[1]
    ads_ok = (oku & 0x7FFF) == (yaz & 0x7FFF)
    log(f"ADS1115 yapılandırma yazmacı: yazılan 0x{yaz:04X}, okunan 0x{oku:04X} -> {'EŞLEŞTİ' if ads_ok else 'EŞLEŞMEDİ'}")

log("Olmayan adrese (0x49) erişim deneniyor...")
try:
    bus.read_byte(0x49)
    log("  0x49 cevap verdi (beklenmiyordu)")
    hata_yakalandi = False
except OSError as e:
    log(f"  Hata yakalandı, program çalışmaya devam ediyor: {e}")
    hata_yakalandi = True

beklenen = {ADS1115, MCP4725}
if set(bulunan) == beklenen and ads_ok and hata_yakalandi:
    sonuc(True, "0x48 ve 0x62 bulundu, ADS1115 yazmacı doğrulandı, hata yakalandı")
else:
    eksik = beklenen - set(bulunan)
    ozet = []
    if eksik:
        ozet.append("eksik: " + ", ".join(f"0x{a:02X}" for a in sorted(eksik)))
    fazla = set(bulunan) - beklenen
    if fazla:
        ozet.append("beklenmeyen: " + ", ".join(f"0x{a:02X}" for a in sorted(fazla)))
    if ADS1115 in bulunan and not ads_ok:
        ozet.append("ADS1115 yazmacı eşleşmedi")
    sonuc(False, "; ".join(ozet) or "hata yakalanmadı")

log("Hat her 3 saniyede yeniden taranıyor; değişiklik olursa yazılır.")
while True:
    time.sleep(3)
    yeni = []
    for a in range(0x03, 0x78):
        try:
            if 0x30 <= a <= 0x37 or 0x50 <= a <= 0x5F:
                bus.read_byte(a)
            else:
                bus.write_quick(a)
            yeni.append(a)
        except OSError:
            pass
    if yeni != bulunan:
        bulunan = yeni
        durum(i2c=bulunan)
        log("Değişti, bulunan adresler: " + (", ".join(f"0x{a:02X}" for a in bulunan) or "HİÇBİRİ"))
