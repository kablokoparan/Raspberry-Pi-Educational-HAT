#!/usr/bin/env python3
"""Y09: ADS1115 AIN0-AIN3 canlı okuma. AIN0 = RV1, J5 = AIN1 x 2, AIN2 = DAC geri ölçüm, AIN3 = GND (sıfır kontrolü).
Gösterge RV1 gerilimini volt olarak (ör. 1.6 = 1,6 V), LED'ler çubuk grafik olarak gösterir."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, ArkaADC, VDD, cubuk, durum, log, sonuc, volt_desen

hat = HAT(i2c=True)
adc = ArkaADC(hat, kanallar=(0, 1, 2, 3), periyot=0.02)
ain3 = []
try:
    hat.ac()
    adc.start()
    log("ADC okunuyor (±4,096 V, tek atış, 128 SPS). Potansiyometreyi çevirin.")
    son_log = son_adim = 0
    while True:
        d = adc.deger
        v0 = d[0]
        yuzde = 0 if v0 is None else max(0, min(99, round(v0 / VDD * 99)))
        hat.tara(*volt_desen(v0 or 0.0), cubuk(yuzde))
        if v0 is not None and time.monotonic() - son_adim > 0.2:
            son_adim = time.monotonic()
            durum(adim=f"Potansiyometre: {max(0.0, v0):.2f} V".replace(".", ","))
        if time.monotonic() - son_log > 1.0 and None not in (d[0], d[1], d[2], d[3]):
            son_log = time.monotonic()
            ain3.append(d[3])
            log(f"AIN0(RV1)={d[0]:.3f} V  J5={d[1] * 2:.3f} V  AIN2(DAC)={d[2]:.3f} V  AIN3(GND)={d[3] * 1000:+.1f} mV")
finally:
    adc.calis = False; adc.join(0.5)       # hat kapanmadan okuma bitsin
    if ain3:
        enb = max(abs(x) for x in ain3) * 1000
        sonuc(enb <= 2.0, f"AIN3 (GND) en büyük sapma {enb:.2f} mV (hedef ±2 mV). Diğer kanallar multimetreyle karşılaştırılır.")
    hat.kapat()
