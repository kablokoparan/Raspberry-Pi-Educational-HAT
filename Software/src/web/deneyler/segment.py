#!/usr/bin/env python3
"""Y04 (segment kısmı): her hanede a-g ve nokta tek tek (yürüyen 0), sonra iki hanede 8."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, RAKAM, NOKTA, SEGMENT_ADI, durum, log, sonuc

hat = HAT()
try:
    hat.ac()
    while True:
        for hane, ad in ((1, "SOL (DIG1)"), (2, "SAĞ (DIG2)")):
            log(f"{ad} hane: segmentler tek tek")
            for b in range(8):
                durum(adim=f"{ad} hane, segment {SEGMENT_ADI[b]}  (U5 bayt 0x{(~(1 << b)) & 0xFF:02X})")
                hat.sabit((~(1 << b)) & 0xFF, 0x00, hane)
                time.sleep(0.6)
        log("İki hanede 8. (tüm segmentler)")
        durum(adim="İki hanede 8.")
        hat.goster(RAKAM[8] | NOKTA, RAKAM[8] | NOKTA, 0x00, 2.5)
finally:
    hat.kapat()
