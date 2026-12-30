#!/usr/bin/env python3
"""Raspberry Pi Educational HAT: DAC (MCP4725) testi. Kod yazar, DAC'tan geri okur, çıkışı ADC'nin AIN2 girişiyle ölçer.

Kullanım: python3 test_dac.py [VDD]     VDD = 3V3 deliğinde ölçülen gerilim (varsayılan 3.35)
EEPROM'a yazmaz; sonunda çıkışı 0 V'a çeker. Yazılım test planı Y10'a karşılık gelir.
"""
import subprocess
import sys
import time

import smbus

VDD = float(sys.argv[1]) if len(sys.argv) > 1 else 3.35
b = smbus.SMBus(1)


def ain2():
    c = 0x8000 | (6 << 12) | (1 << 9) | (1 << 8) | (4 << 5) | 3      # AIN2, ±4.096 V, tek ölçüm, 128 SPS
    b.write_i2c_block_data(0x48, 1, [c >> 8, c & 0xFF]); time.sleep(0.010)
    d = b.read_i2c_block_data(0x48, 0, 2); r = d[0] << 8 | d[1]
    return (r - 65536 if r > 32767 else r) * 4.096 / 32768


def cevap(adr):
    try:
        b.read_byte(adr); return True
    except OSError:
        return False


print("ADC 0x48:", "var" if cevap(0x48) else "YOK")
adres = next((a for a in range(0x60, 0x68) if cevap(a)), None)
if adres is None:
    print("DAC: 0x60-0x67 arasında CEVAP YOK"); sys.exit(1)
print(f"DAC bulundu: 0x{adres:02X}")


def yaz(kod):
    b.write_i2c_block_data(adres, kod >> 8, [kod & 0xFF])            # hızlı yazma, EEPROM'a dokunmaz


def geri():
    """DAC yazmacındaki kodu ham okur; i2ctransfer yoksa None döner."""
    try:
        c = subprocess.run(["/usr/sbin/i2ctransfer", "-y", "1", f"r3@0x{adres:02x}"], capture_output=True, text=True, check=True)
        d = [int(x, 16) for x in c.stdout.split()]
        return d[1] << 4 | d[2] >> 4
    except (OSError, subprocess.CalledProcessError, IndexError):
        return None


hata = 0
try:
    print(f"{'kod':>5} {'geri okunan':>12} {'beklenen':>9} {'AIN2':>7} {'fark':>8}")
    for kod in (0, 1024, 2048, 3072, 4095):
        yaz(kod); time.sleep(0.15)
        g = geri()
        v = sum(ain2() for _ in range(8)) / 8; bek = kod * VDD / 4096; fark = (v - bek) * 1000
        iyi = abs(fark) <= 20 and (g is None or g == kod); hata += not iyi
        print(f"{kod:5d} {'-' if g is None else g:>12} {bek:8.3f}V {v:6.3f}V {fark:+6.0f}mV  {'OK' if iyi else 'FARKLI'}")
    onceki, dusus, olcum = -1.0, 0, []
    for kod in range(0, 4096, 65):                                    # 64 adımlı tarama: hiç azalmamalı
        yaz(kod); time.sleep(0.01); v = ain2(); olcum.append(v)
        dusus += v < onceki - 0.002; onceki = v
    print(f"64 adımlı tarama: {olcum[0]:.3f} V -> {olcum[-1]:.3f} V, azalan adım: {dusus}")
    print("SONUÇ:", "DAC ÇALIŞIYOR" if not hata and not dusus else "SORUN VAR")
finally:
    yaz(0)
