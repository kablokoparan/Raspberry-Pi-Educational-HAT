#!/usr/bin/env python3
"""Raspberry Pi Educational HAT: ana uygulama (SRS FR-01..07, NFR-01/05, SR-01..05).

Sayfalar (BTN1 ile sırayla değişir, FR-06):
  P1 ANAHTAR : SW1-SW4'ün oluşturduğu sayı 00-15 (SW1 en düşük bit). LED 0-3 = anahtarlar.
  P2 ADC     : AIN0 (potansiyometre) ya da AIN1 (J5 harici giriş, 0-5 V) 00-99. LED'ler çubuk grafik.
               BTN2: kanal değiştir (AIN1 seçiliyken sağ hanenin noktası yanar).
  P3 DAC     : DAC ayarı 00-99. BTN2 azalt, BTN3 arttır (basılı tutunca hızlı), BTN4 çıkışı aç/kapat (kapatınca ayar da 00 olur).
               Çıkış açıkken sol hanenin noktası yanar. LED'ler ayarın çubuk grafiği.
Yanıt vermeyen birimin sayfası atlanır (SR-02). Ctrl+C ile çıkışta her şey kapatılır, DAC sıfırlanır.

Kullanım:  python3 muhtas_uygulama.py
"""
import logging
import queue
import signal
import threading
import time

import smbus
import spidev
from gpiozero import Button, DigitalInputDevice, DigitalOutputDevice

# ---------------- SR-01: tek yapılandırma ----------------
CFG = {
    "anahtar_gpio": (17, 27, 22, 23),      # SW1..SW4, aktif-düşük
    "buton_gpio": (5, 6, 16, 26),           # BTN1..BTN4, aktif-düşük
    "hane_gpio": (24, 25),                  # DIG1 = sol (onlar), DIG2 = sağ (birler), aktif-yüksek
    "hat_io_en_gpio": 12,                   # tampon + J5 rölesi
    "led_en_gpio": 13,                      # 595 çıkışları
    "spi": (0, 0, 500_000),                 # bus, cihaz (CE0 = LATCH), hız
    "i2c_bus": 1,
    "ads1115": 0x48,
    "mcp4725": 0x62,
    "vref_adc": 4.096,                      # ADS1115 PGA ±4.096 V
    "vdd": 3.3,                             # potansiyometre ve DAC tam ölçeği
    "j5_tam_olcek": 5.0,                    # J5 0-5 V, 1/2 bölücü (AIN1 = J5/2)
    "hane_suresi": 0.0025,                  # çoklama: hane başına süre (s)
    "adc_periyot": 0.08,                    # ADC okuma aralığı (s) -> NFR-01 (<100 ms)
    "tut_bekleme": 0.5,                     # P3: basılı tutunca hızlı değişim bu süreden sonra başlar (s)
    "tut_adim": 0.04,                       # P3: hızlı değişimde adım aralığı (s), 00-99 yaklaşık 4 s
    "hata_esigi": 3,                        # ardışık I2C hatası sonrası birim devre dışı (NFR-05)
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("muhtas")

RAKAM = [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F]
HARF_P, TIRE, NOKTA = 0x73, 0x40, 0x80


def seg(desen):
    """U5 segmentleri aktif-düşük (ortak anot)."""
    return (~desen) & 0xFF


class Donanim:
    def __init__(self):
        c = CFG
        self.hat_io_en = DigitalOutputDevice(c["hat_io_en_gpio"], initial_value=False)
        self.led_en = DigitalOutputDevice(c["led_en_gpio"], initial_value=False)
        self.hane = [DigitalOutputDevice(p, initial_value=False) for p in c["hane_gpio"]]
        self.anahtar = [DigitalInputDevice(p, pull_up=None, active_state=False) for p in c["anahtar_gpio"]]
        self.spi = spidev.SpiDev()
        self.spi.open(c["spi"][0], c["spi"][1]); self.spi.max_speed_hz = c["spi"][2]; self.spi.mode = 0
        self.bus = smbus.SMBus(c["i2c_bus"])
        self.i2c_kilit = threading.Lock()

    # SR-03: 16 bit; ilk bayt U5'e (segmentler), ikinci bayt U4'e (LED'ler)
    def gonder(self, segment, led):
        self.spi.xfer2([segment & 0xFF, led & 0xFF])

    def ac(self):
        self.hat_io_en.on()
        self.gonder(0xFF, 0x00)           # "hepsi sönük"
        self.led_en.on()                  # LED_EN en son

    def kapat(self):
        for h in self.hane:
            h.off()
        try:
            self.gonder(0xFF, 0x00)
        except Exception:
            pass
        self.led_en.off(); self.hat_io_en.off()
        self.spi.close()

    def anahtar_degeri(self):
        return sum(int(s.value) << i for i, s in enumerate(self.anahtar))   # FR-01


class I2CBirim:
    """NFR-05: hata sayar, eşik aşılınca birimi devre dışı bırakır; sonsuz beklemez."""

    def __init__(self, hw, ad, adres):
        self.hw, self.ad, self.adres = hw, ad, adres
        self.var, self.hata = False, 0

    def _islem(self, fn):
        if not self.var:
            return None
        try:
            with self.hw.i2c_kilit:
                r = fn()
            self.hata = 0
            return r
        except OSError as e:
            self.hata += 1
            log.warning("%s I2C hatası (%d/%d): %s", self.ad, self.hata, CFG["hata_esigi"], e)
            if self.hata >= CFG["hata_esigi"]:
                self.var = False
                log.error("%s devre dışı bırakıldı", self.ad)
            return None


class ADC(I2CBirim):
    def yokla(self):
        try:
            with self.hw.i2c_kilit:
                self.hw.bus.read_i2c_block_data(self.adres, 1, 2)
            self.var = True
        except OSError:
            self.var = False
        return self.var

    def oku(self, kanal):
        def f():
            cfg = 0x8000 | ((4 + kanal) << 12) | (1 << 9) | (1 << 8) | (6 << 5) | 3   # tek uçlu, ±4.096 V, 475 SPS
            self.hw.bus.write_i2c_block_data(self.adres, 1, [cfg >> 8, cfg & 0xFF])
            time.sleep(0.004)
            d = self.hw.bus.read_i2c_block_data(self.adres, 0, 2)
            r = (d[0] << 8) | d[1]
            return (r - 65536 if r > 32767 else r) * CFG["vref_adc"] / 32768
        return self._islem(f)


class DAC(I2CBirim):
    def yokla(self):
        try:
            with self.hw.i2c_kilit:
                self.hw.bus.read_byte(self.adres)
            self.var = True
        except OSError:
            self.var = False
        return self.var

    def yaz(self, kod):
        kod = max(0, min(4095, int(kod)))
        return self._islem(lambda: self.hw.bus.write_i2c_block_data(self.adres, (kod >> 8) & 0x0F, [kod & 0xFF]))


class Uygulama:
    SAYFALAR = ("ANAHTAR", "ADC", "DAC")

    def __init__(self):
        self.hw = Donanim()
        self.adc = ADC(self.hw, "ADS1115", CFG["ads1115"])
        self.dac = DAC(self.hw, "MCP4725", CFG["mcp4725"])
        self.olaylar = queue.Queue()
        self.butonlar = [Button(p, pull_up=None, active_state=False, bounce_time=0.03) for p in CFG["buton_gpio"]]
        for i, b in enumerate(self.butonlar):                                   # FR-02: her basış bir olay
            b.when_pressed = (lambda i=i: self.olaylar.put(i))
        self.sayfa = 0
        self.adc_kanal = 0
        self.adc_deger = {0: None, 1: None, 2: None}
        self.dac_ayar, self.dac_acik = 0, False
        self.sayfa_goster_bitis = 0.0
        self.tut_yon, self.tut_sonraki = 0, 0.0
        self.dac_olc = None
        self.calisiyor = True
        self.durum_kilit = threading.Lock()

    # ---------- arka plan ADC okuma (göstergeyi titretmesin) ----------
    def adc_dongu(self):
        while self.calisiyor:
            if self.adc.var:
                kanallar = [self.adc_kanal] + ([2] if self.dac_acik else [])
                for k in kanallar:
                    v = self.adc.oku(k)
                    if v is not None and -0.1 <= v <= CFG["vdd"] + 0.2:     # SR-04: geçersiz veri güncellemez
                        with self.durum_kilit:
                            self.adc_deger[k] = v
                if self.dac_olc and time.monotonic() >= self.dac_olc:
                    self.dac_olc = None
                    v = self.adc.oku(2)
                    if v is not None:
                        log.info("DAC çıkışı ölçüldü (AIN2) = %.2f V", v)
            elif self.sayfa == 1:
                self.sayfa_degistir(ileri=True)
            time.sleep(CFG["adc_periyot"])

    def acik_sayfalar(self):
        return [0] + ([1] if self.adc.var else []) + ([2] if self.dac.var else [])

    def sayfa_degistir(self, ileri=True):
        acik = self.acik_sayfalar()
        if self.sayfa not in acik:
            self.sayfa = acik[0]
        elif ileri:
            self.sayfa = acik[(acik.index(self.sayfa) + 1) % len(acik)]
        self.sayfa_goster_bitis = time.monotonic() + 0.6
        log.info("sayfa: %s", self.SAYFALAR[self.sayfa])

    def dac_guncelle(self):
        kod = round(self.dac_ayar / 99 * 4095) if self.dac_acik else 0      # SR-05
        self.dac.yaz(kod)
        log.info("DAC ayar=%02d çıkış=%s kod=%d", self.dac_ayar, "açık" if self.dac_acik else "kapalı", kod)

    def olay_isle(self, b):
        if b == 0:
            self.sayfa_degistir()
        elif self.sayfa == 1 and b == 1:
            self.adc_kanal = 1 - self.adc_kanal
            log.info("ADC kanalı: AIN%d", self.adc_kanal)
        elif self.sayfa == 2 and b in (1, 2):
            self.dac_ayar = max(0, min(99, self.dac_ayar + (-1 if b == 1 else 1)))
            self.dac_guncelle()
        elif self.sayfa == 2 and b == 3:
            self.dac_acik = not self.dac_acik
            if not self.dac_acik:
                self.dac_ayar = 0                       # ekrandaki sayı gerçek çıkışla aynı kalsın
            self.dac_guncelle()
            self.dac_olc = time.monotonic() + 0.2       # SR-05: çıkışı AIN2 ile geri ölç

    def basili_tut(self):
        """P3'te BTN2/BTN3 basılı tutulunca ayarı hızlı değiştirir; ilk basış olay_isle'de tek adımdır (FR-02)."""
        azalt, arttir = self.butonlar[1].is_pressed, self.butonlar[2].is_pressed
        yon = arttir - azalt if self.sayfa == 2 and self.dac.var else 0
        simdi = time.monotonic()
        if yon != self.tut_yon:
            if self.tut_yon and not yon and self.sayfa == 2:
                log.info("DAC ayar=%02d", self.dac_ayar)
            self.tut_yon, self.tut_sonraki = yon, simdi + CFG["tut_bekleme"]
        elif yon and simdi >= self.tut_sonraki:
            self.tut_sonraki = simdi + CFG["tut_adim"]
            yeni = max(0, min(99, self.dac_ayar + yon))
            if yeni != self.dac_ayar:
                self.dac_ayar = yeni
                if self.dac_acik:
                    self.dac.yaz(round(yeni / 99 * 4095))

    @staticmethod
    def cubuk(deger99):
        n = round(max(0, min(99, deger99)) / 99 * 8)
        return (1 << n) - 1

    def ekran(self):
        """(sol, sag, led) desenlerini döndürür."""
        if time.monotonic() < self.sayfa_goster_bitis:
            return HARF_P, RAKAM[self.sayfa + 1], 0x00
        if self.sayfa == 0:
            v = self.hw.anahtar_degeri()
            return RAKAM[v // 10], RAKAM[v % 10], v
        if self.sayfa == 1:
            with self.durum_kilit:
                v = self.adc_deger[self.adc_kanal]
            if v is None:
                return TIRE, TIRE, 0x00
            tam = CFG["vdd"] if self.adc_kanal == 0 else CFG["j5_tam_olcek"] / 2
            d = max(0, min(99, round(v / tam * 99)))
            return RAKAM[d // 10], RAKAM[d % 10] | (NOKTA if self.adc_kanal == 1 else 0), self.cubuk(d)
        d = self.dac_ayar
        return RAKAM[d // 10] | (NOKTA if self.dac_acik else 0), RAKAM[d % 10], self.cubuk(d)

    def calis(self):
        self.hw.ac()
        log.info("ADS1115 %s, MCP4725 %s", "var" if self.adc.yokla() else "YOK", "var" if self.dac.yokla() else "YOK")
        if self.dac.var:
            self.dac_guncelle()
        threading.Thread(target=self.adc_dongu, daemon=True).start()
        self.sayfa_degistir(ileri=False)
        h1, h2 = self.hw.hane
        while self.calisiyor:
            while not self.olaylar.empty():
                self.olay_isle(self.olaylar.get_nowait())
            self.basili_tut()
            sol, sag, led = self.ekran()
            h1.off(); h2.off(); self.hw.gonder(seg(sol), led); h1.on(); time.sleep(CFG["hane_suresi"])
            h1.off(); h2.off(); self.hw.gonder(seg(sag), led); h2.on(); time.sleep(CFG["hane_suresi"])

    def dur(self, *_):
        self.calisiyor = False

    def temizle(self):
        self.calisiyor = False
        if self.dac.var:
            self.dac_acik = False
            self.dac.yaz(0)
        self.hw.kapat()
        log.info("kapatıldı")


if __name__ == "__main__":
    app = Uygulama()
    signal.signal(signal.SIGTERM, lambda *_: app.dur())
    signal.signal(signal.SIGHUP, lambda *_: app.dur())
    try:
        app.calis()
    except KeyboardInterrupt:
        pass
    finally:
        app.temizle()
