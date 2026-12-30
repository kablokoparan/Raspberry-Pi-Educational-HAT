#!/usr/bin/env python3
"""Kartı güvenli duruma alır: haneler kapalı, hepsi sönük, LED_EN ve HAT_IO_EN LOW."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, log

hat = HAT()
hat.kapat()
log("Kart güvenli duruma alındı (tüm çıkışlar kapalı).")
