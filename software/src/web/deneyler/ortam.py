#!/usr/bin/env python3
"""Y01: sürüm ve ortam kaydı (donanıma dokunmaz)."""
import glob, hashlib, os, platform, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import SIM, bekle_durdur, log, sonuc, durum


def oku(yol):
    try:
        with open(yol, encoding="utf-8", errors="replace") as f:
            return f.read().replace("\x00", "").strip()
    except OSError:
        return None


def os_adi():
    for satir in (oku("/etc/os-release") or "").splitlines():
        if satir.startswith("PRETTY_NAME="):
            return satir.split("=", 1)[1].strip('"')
    return platform.platform()


log(f"Kart modeli     : {oku('/proc/device-tree/model') or '(Raspberry Pi değil)'}")
log(f"İşletim sistemi : {os_adi()}")
log(f"Çekirdek        : {platform.release()}")
log(f"Python          : {sys.version.split()[0]}")
for mod in ("gpiozero", "spidev", "smbus", "lgpio"):
    try:
        m = __import__(mod)
        log(f"Kütüphane       : {mod} {getattr(m, '__version__', '(sürüm bilgisi yok)')}")
    except ImportError:
        log(f"Kütüphane       : {mod} YOK")

cfg = oku("/boot/firmware/config.txt") or oku("/boot/config.txt") or ""
ayarlar = [s.strip() for s in cfg.splitlines() if s.strip().startswith(("dtparam=i2c", "dtparam=spi", "dtoverlay=pwm", "dtparam=i2c_arm_baudrate"))]
log("config.txt      : " + (", ".join(ayarlar) if ayarlar else "(ilgili satır bulunamadı)"))

i2c = os.path.exists("/dev/i2c-1")
spi = os.path.exists("/dev/spidev0.0")
log(f"/dev/i2c-1      : {'VAR' if i2c else 'YOK'}")
log(f"/dev/spidev0.0  : {'VAR' if spi else 'YOK'}")

kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
log("Betik SHA256 (ilk 12 hane):")
for yol in sorted(glob.glob(os.path.join(kok, "*.py")) + glob.glob(os.path.join(kok, "deneyler", "*.py"))):
    with open(yol, "rb") as f:
        log(f"   {hashlib.sha256(f.read()).hexdigest()[:12]}  {os.path.relpath(yol, kok)}")

if SIM:
    sonuc(None, "Simülasyonda çalıştı; gerçek kayıt Pi üzerinde alınır")
else:
    sonuc(i2c and spi, "I2C ve SPI açık" if i2c and spi else "I2C veya SPI kapalı (raspi-config ile açın)")
bekle_durdur()
