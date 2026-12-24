#!/usr/bin/env python3
"""Y11: J5 harici giriş rölesi (SSR). J5'e gerilim verilir (kolayı: 3V3 deliğinden tek kablo).
Röle 1,5 saniyede bir açılıp kapanır. Açıkken J5 gerilimi okunur, kapalıyken 0 V olmalı.
Rölenin sinyali (HAT_IO_EN) göstergeyi de besler: röle kapalıyken gösterge söner."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, ArkaADC, cubuk, durum, log, volt_desen


def tr(v):
    return f"{v:.2f}".replace(".", ",")


hat = HAT(i2c=True)
adc = ArkaADC(hat, kanallar=(1,), periyot=0.03)
try:
    hat.ac()
    adc.start()
    log("J5'in sol pinine gerilim verin (en kolayı: 3V3 deliğinden bir kablo). J5 = AIN1 x 2")
    i = 0
    while True:
        i += 1
        hat.hat_io_en.on(); durum(enable=[1, 1])
        bitis = time.monotonic() + 1.5
        while time.monotonic() < bitis:
            v = max(0.0, (adc.deger[1] or 0.0) * 2)
            hat.goster(*volt_desen(v), cubuk(v / 5 * 99), 0.05)
        acik = (adc.deger[1] or 0.0) * 2
        durum(adim=f"Röle açık: J5 = {tr(acik)} V" if acik > 0.04 else "Röle açık: J5'te gerilim yok, kabloyu takın")
        time.sleep(0.02)
        for d in hat.dig:
            d.off()
        hat.hat_io_en.off(); durum(enable=[0, 1], ekran=[0, 0, 0]); hat._ekran_gonderilen = (0, 0, 0)
        time.sleep(1.5)
        kapali = (adc.deger[1] or 0.0) * 2
        durum(adim=f"Röle kapalı: okunan {tr(abs(kapali))} V  (açıkken {tr(acik)} V)")
        log(f"{i:2d}. tur: röle açık J5 = {acik:.2f} V | röle kapalı {abs(kapali):.2f} V")
finally:
    adc.calis = False; adc.join(0.5)
    hat.kapat()
