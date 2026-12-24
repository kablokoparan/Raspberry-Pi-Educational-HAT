#!/usr/bin/env python3
"""Raspberry Pi Educational HAT ortak sürücü: web panelindeki deney betikleri bunu kullanır.

Kart bağlantıları (PCB'den doğrulandı):
  SPI0: ilk gönderilen bayt U5'e (segmentler, aktif-düşük), ikinci bayt U4'e (LED'ler, aktif-yüksek)
  U4 bit0 = QA = LED 0 (D4) ... bit7 = QH = LED 7 (D11)
  U5 bit0 = a ... bit6 = g, bit7 = nokta
  HAT_IO_EN GPIO12, LED_EN GPIO13, DIG1 GPIO24 (sol hane), DIG2 GPIO25 (sağ hane)
  SW1-SW4 GPIO17/27/22/23, BTN1-BTN4 GPIO5/6/16/26 (aktif-düşük, kart üstü pull-up)
  I2C-1: ADS1115 0x48, MCP4725 0x62

Betikler satır satır yazar; "@" ile başlayan satırlar web sayfasına giden durum (JSON) bilgisidir.
Raspberry Pi dışında (ya da MUHTAS_SIM=1 ile) donanım taklit edilir.
"""
import json
import math
import os
import queue
import signal
import sys
import threading
import time

SIM = os.environ.get("MUHTAS_SIM") == "1"
if not SIM:
    try:
        import smbus
        import spidev
        from gpiozero import DigitalInputDevice, DigitalOutputDevice, PWMOutputDevice
    except ImportError:
        SIM = True

try:
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
except Exception:
    pass

signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))      # Durdur: temiz çıkış (finally blokları çalışır)

RAKAM = [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F]
HARF = {
    " ": 0x00, "-": 0x40, "_": 0x08, "A": 0x77, "B": 0x7C, "C": 0x39, "D": 0x5E, "E": 0x79, "F": 0x71,
    "G": 0x3D, "H": 0x76, "I": 0x06, "J": 0x1E, "L": 0x38, "N": 0x54, "O": 0x3F, "P": 0x73, "R": 0x50,
    "S": 0x6D, "T": 0x78, "U": 0x3E, "Y": 0x6E,
}
NOKTA = 0x80
SEGMENT_ADI = ["a", "b", "c", "d", "e", "f", "g", "nokta"]

GPIO = dict(HAT_IO_EN=12, LED_EN=13, DIG1=24, DIG2=25)
SW_GPIO = (17, 27, 22, 23)
BTN_GPIO = (5, 6, 16, 26)
ADS1115, MCP4725 = 0x48, 0x62
VDD = 3.35                       # 24.12.2026 ölçümü: 3V3 hattı J5 üzerinden 3,35 V okundu
SPI_HZ = 500_000


# ---------------------------------------------------------------- çıktı
_yaz_kilit = threading.Lock()


def _satir(metin):
    """Satırı tek parça yazar; iki iş parçacığının çıktısı birbirine karışmaz."""
    with _yaz_kilit:
        sys.stdout.write(metin + "\n"); sys.stdout.flush()


def log(mesaj):
    _satir(f"{time.strftime('%H:%M:%S')}  {mesaj}")


def durum(**alanlar):
    _satir("@" + json.dumps(alanlar, ensure_ascii=False))


def sonuc(_gecti, ozet):
    """Kayda yalnız özet satırı yazar (geçti/kaldı kararı verilmez)."""
    log(f"Özet: {ozet}")


def bekle_durdur():
    """Deney bitse de 'Durdur'a basılana kadar açık kalır."""
    while True:
        time.sleep(1)


def harf_desen(c):
    if c.isdigit():
        return RAKAM[int(c)]
    return HARF.get(c.upper(), 0x00)


def metin_desen(metin):
    """'42', '4.2', 'P1', '-5' gibi en fazla iki karakteri (sol, sag) desene çevirir."""
    hane = []
    for c in str(metin):
        if c == "." and hane:
            hane[-1] |= NOKTA
        else:
            hane.append(harf_desen(c))
    hane = (hane + [0, 0])[:2] if len(hane) < 2 else hane[-2:]
    return hane[0], hane[1]


def sayi_desen(n):
    n = max(0, min(99, int(n)))
    return RAKAM[n // 10], RAKAM[n % 10]


def volt_desen(v):
    """1.68 -> '1.7': gerilimi tek ondalıkla iki haneye çevirir."""
    n = max(0, min(99, round(v * 10)))
    return RAKAM[n // 10] | NOKTA, RAKAM[n % 10]


def cubuk(deger99):
    n = round(max(0, min(99, deger99)) / 99 * 8)
    return (1 << n) - 1


# ---------------------------------------------------------------- simülasyon
class _SimCikis:
    def __init__(self, pin, *a, **k):
        self.pin, self.value = pin, 0

    def on(self):
        self.value = 1

    def off(self):
        self.value = 0

    def close(self):
        pass


class _SimGiris:
    def __init__(self, pin, *a, **k):
        self.pin = pin

    @property
    def value(self):
        t = time.monotonic()
        if self.pin in SW_GPIO:
            return (int(t / 2.5) >> SW_GPIO.index(self.pin)) & 1
        i = BTN_GPIO.index(self.pin)
        return int((t + i * 1.3) % 5.2 < 0.25)

    def close(self):
        pass


class _SimSPI:
    max_speed_hz = 0
    mode = 0

    def open(self, *a):
        pass

    def xfer2(self, veri):
        return veri

    def close(self):
        pass


class _SimI2C:
    def __init__(self, *a):
        self.cfg, self.dac_kod = 0x8583, 0

    def write_quick(self, adres):
        if adres not in (ADS1115, MCP4725):
            raise OSError(121, "Remote I/O error")

    def read_byte(self, adres):
        self.write_quick(adres)
        return 0

    def write_i2c_block_data(self, adres, reg, veri):
        self.write_quick(adres)
        if adres == ADS1115 and reg == 1:
            self.cfg = (veri[0] << 8) | veri[1]
        elif adres == MCP4725:
            self.dac_kod = ((reg & 0x0F) << 8) | veri[0]

    def read_i2c_block_data(self, adres, reg, n):
        self.write_quick(adres)
        if reg == 1:
            v = self.cfg | 0x8000
            return [v >> 8, v & 0xFF]
        kanal = ((self.cfg >> 12) & 7) - 4
        t = time.monotonic()
        volt = [1.65 + 1.4 * math.sin(t / 3), 1.0, self.dac_kod * VDD / 4096, 0.0003][kanal]
        r = max(-32768, min(32767, int(volt / 4.096 * 32768)))
        r &= 0xFFFF
        return [r >> 8, r & 0xFF]

    def close(self):
        pass


if SIM:
    DigitalOutputDevice = PWMOutputDevice = _SimCikis
    DigitalInputDevice = _SimGiris
    spidev = type("spidev", (), {"SpiDev": _SimSPI})
    smbus = type("smbus", (), {"SMBus": _SimI2C})


# ---------------------------------------------------------------- stdin komutları
class Komutlar:
    """Web sayfasından gelen JSON komutlarını (stdin) arka planda okur."""

    def __init__(self):
        self.q = queue.Queue()
        threading.Thread(target=self._oku, daemon=True).start()

    def _oku(self):
        for satir in sys.stdin:
            try:
                self.q.put(json.loads(satir))
            except ValueError:
                pass

    def al(self):
        out = []
        while not self.q.empty():
            out.append(self.q.get_nowait())
        return out


# ---------------------------------------------------------------- kart
class HAT:
    def __init__(self, pwm=False, girisler=False, i2c=False):
        self.pwm = pwm
        self.hat_io_en = DigitalOutputDevice(GPIO["HAT_IO_EN"], initial_value=False)
        if pwm:
            self.led_en = PWMOutputDevice(GPIO["LED_EN"], initial_value=0, frequency=1000)
        else:
            self.led_en = DigitalOutputDevice(GPIO["LED_EN"], initial_value=False)
        self.dig = [DigitalOutputDevice(GPIO["DIG1"], initial_value=False),
                    DigitalOutputDevice(GPIO["DIG2"], initial_value=False)]
        self.spi = spidev.SpiDev()
        self.spi.open(0, 0)
        self.spi.max_speed_hz = SPI_HZ
        self.spi.mode = 0
        self.sw = [DigitalInputDevice(p, pull_up=None, active_state=False) for p in SW_GPIO] if girisler else []
        self.btn = [DigitalInputDevice(p, pull_up=None, active_state=False) for p in BTN_GPIO] if girisler else []
        self.bus = smbus.SMBus(1) if i2c else None
        self.i2c_kilit = threading.Lock()
        self.cerceve = 0
        self._ekran, self._ekran_gonderilen, self._ekran_zaman = None, None, 0.0
        self._giris_gonderilen = None
        self.parlaklik = 100
        if SIM:
            log("(SİMÜLASYON: gerçek kart yok, donanım taklit ediliyor)")
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
        if hasattr(signal, "SIGHUP"):
            signal.signal(signal.SIGHUP, lambda *_: sys.exit(0))

    # --- açılış / kapanış (SR-03 sırası) ---
    def ac(self):
        self.hat_io_en.on()
        self.gonder(0xFF, 0x00)          # "hepsi sönük"
        if self.pwm:
            self.led_en.value = self.parlaklik / 100
        else:
            self.led_en.on()             # LED_EN en son
        durum(enable=[1, 1])

    def kapat(self):
        for d in self.dig:
            d.off()
        try:
            self.gonder(0xFF, 0x00)
        except Exception:
            pass
        if self.pwm:
            self.led_en.value = 0
        else:
            self.led_en.off()
        self.hat_io_en.off()
        self._ekran = (0, 0, 0)
        self._yansit(zorla=True)
        durum(enable=[0, 0])
        for nesne in [self.hat_io_en, self.led_en, *self.dig, *self.sw, *self.btn]:
            try:
                nesne.close()
            except Exception:
                pass
        self.spi.close()
        if self.bus:
            self.bus.close()

    def parlaklik_ayarla(self, yuzde):
        self.parlaklik = max(0, min(100, int(yuzde)))
        if self.pwm:
            self.led_en.value = self.parlaklik / 100
        durum(parlaklik=self.parlaklik)

    # --- SPI ---
    def gonder(self, segment_ham, led):
        self.spi.xfer2([segment_ham & 0xFF, led & 0xFF])
        self.cerceve += 1

    def tara(self, sol, sag, led, hane_suresi=0.004):
        """Tek çoklama turu. sol/sag: pozitif mantık segment deseni (1 = yanar)."""
        d1, d2 = self.dig
        d1.off(); d2.off(); self.gonder(~sol, led); d1.on(); time.sleep(hane_suresi)
        d1.off(); d2.off(); self.gonder(~sag, led); d2.on(); time.sleep(hane_suresi)
        self._ekran = (sol & 0xFF, sag & 0xFF, led & 0xFF)
        self._yansit()

    def goster(self, sol, sag, led, sure):
        bitis = time.monotonic() + sure
        while time.monotonic() < bitis:
            self.tara(sol, sag, led)

    def sabit(self, segment_ham, led, hane=None):
        """Çoklamasız tek çerçeve (sadece LED ya da tek hane testi)."""
        d1, d2 = self.dig
        d1.off(); d2.off(); self.gonder(segment_ham, led)
        if hane == 1:
            d1.on()
        elif hane == 2:
            d2.on()
        seg = (~segment_ham) & 0xFF
        self._ekran = (seg if hane == 1 else 0, seg if hane == 2 else 0, led & 0xFF)
        self._yansit(zorla=True)

    def _yansit(self, zorla=False):
        simdi = time.monotonic()
        if self._ekran != self._ekran_gonderilen and (zorla or simdi - self._ekran_zaman > 0.05):
            durum(ekran=list(self._ekran))
            self._ekran_gonderilen, self._ekran_zaman = self._ekran, simdi

    # --- girişler ---
    def girisler(self):
        sw = [int(s.value) for s in self.sw]
        bt = [int(b.value) for b in self.btn]
        if (sw, bt) != self._giris_gonderilen:
            durum(sw=sw, btn=bt)
            self._giris_gonderilen = (sw, bt)
        return sw, bt

    # --- ADC (ADS1115) ---
    def adc(self, kanal, sps_kodu=4):
        """Tek uçlu, ±4.096 V, tek atış. sps_kodu 4 = 128 SPS. Volt döndürür."""
        cfg = 0x8000 | ((4 + kanal) << 12) | (1 << 9) | (1 << 8) | (sps_kodu << 5) | 3
        with self.i2c_kilit:
            self.bus.write_i2c_block_data(ADS1115, 1, [cfg >> 8, cfg & 0xFF])
        bitis = time.monotonic() + 0.05
        while True:
            time.sleep(0.002)
            with self.i2c_kilit:
                c = self.bus.read_i2c_block_data(ADS1115, 1, 2)
            if c[0] & 0x80:
                break
            if time.monotonic() > bitis:
                raise TimeoutError("ADS1115 dönüşümü zaman aşımına uğradı")
        with self.i2c_kilit:
            d = self.bus.read_i2c_block_data(ADS1115, 0, 2)
        r = (d[0] << 8) | d[1]
        return (r - 65536 if r > 32767 else r) * 4.096 / 32768

    def adc_ort(self, kanal, n=4):
        return sum(self.adc(kanal) for _ in range(n)) / n

    # --- DAC (MCP4725) ---
    def dac_var(self):
        try:
            with self.i2c_kilit:
                self.bus.read_byte(MCP4725)
            return True
        except OSError:
            return False

    def dac(self, kod):
        kod = max(0, min(4095, int(kod)))
        with self.i2c_kilit:
            self.bus.write_i2c_block_data(MCP4725, (kod >> 8) & 0x0F, [kod & 0xFF])   # hızlı mod, EEPROM'a yazmaz
        return kod


class ArkaADC(threading.Thread):
    """ADC'yi arka planda okur; gösterge çoklaması titremez."""

    def __init__(self, hat, kanallar=(0,), periyot=0.05):
        super().__init__(daemon=True)
        self.hat, self.kanallar, self.periyot = hat, kanallar, periyot
        self.deger = {k: None for k in range(4)}
        self.hata = 0
        self.calis = True
        self._son_emit = 0.0

    def run(self):
        while self.calis:
            for k in self.kanallar:
                try:
                    self.deger[k] = self.hat.adc(k)
                except (OSError, TimeoutError) as e:
                    self.hata += 1
                    if self.hata in (1, 10, 100):
                        log(f"ADC okuma hatası ({self.hata}): {e}")
            if time.monotonic() - self._son_emit > 0.2:
                d = [None if self.deger[k] is None else round(self.deger[k], 4) for k in range(4)]
                durum(adc=d)
                self._son_emit = time.monotonic()
            time.sleep(self.periyot)


# ---------------------------------------------------------------- lab yardımcıları
HEX = RAKAM + [0x77, 0x7C, 0x39, 0x5E, 0x79, 0x71]      # 0-9, A b C d E F


class Dugmeler:
    """Butonlar için sıçrama önleme ve basma (yükselen kenar) algılama."""

    def __init__(self, sicrama=0.02):
        self.sicrama = sicrama
        self.kararli, self.aday, self.aday_t = [0] * 4, [0] * 4, [0.0] * 4

    def guncelle(self, bt):
        """bt: ham buton listesi. (kararlı durum, bu turda basılanlar) döndürür."""
        simdi, basilan = time.monotonic(), [False] * 4
        for i in range(4):
            if bt[i] != self.aday[i]:
                self.aday[i], self.aday_t[i] = bt[i], simdi
            elif bt[i] != self.kararli[i] and simdi - self.aday_t[i] >= self.sicrama:
                self.kararli[i] = bt[i]
                basilan[i] = bool(bt[i])
        return list(self.kararli), basilan


class Testbench:
    """Lab testbench'lerindeki PASSED / FAILED raporunun yazılım karşılığı."""

    def __init__(self, ad):
        self.ad, self.gecen, self.toplam, self.hatalar = ad, 0, 0, []

    def kontrol(self, gercek, beklenen, aciklama, yaz=False):
        self.toplam += 1
        if gercek == beklenen:
            self.gecen += 1
            if yaz:
                log(f"   PASSED: {aciklama}")
        else:
            self.hatalar.append(aciklama)
            log(f" ** FAILED: {aciklama}  (çıkan {gercek}, beklenen {beklenen})")

    def bitir(self):
        ok = self.gecen == self.toplam
        log(f"{self.ad} testbench: {self.gecen}/{self.toplam} PASSED" + ("" if ok else f", {len(self.hatalar)} FAILED"))
        return ok
