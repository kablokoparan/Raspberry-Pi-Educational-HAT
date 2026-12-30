#!/usr/bin/env python3
"""Raspberry Pi Educational HAT deney paneli: Raspberry Pi üzerinde çalışan küçük web sunucusu.

Tarayıcıdan http://<pi-ip>/ açılır; her deney bir düğmeyle başlatılır/durdurulur.
Sadece Python standart kütüphanesi kullanılır (kurulum gerekmez).
Aynı anda tek deney çalışır; her çalıştırmanın çıktısı kayitlar/ klasörüne yazılır.

Kullanım:  sudo python3 sunucu.py            (port 80)
           python3 sunucu.py 8000             (port 8000)
"""
import json
import os
import signal
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import ornekler

KOK = os.path.dirname(os.path.abspath(__file__))
KAYIT = os.path.join(KOK, "kayitlar")
os.makedirs(KAYIT, exist_ok=True)
SIM = os.environ.get("MUHTAS_SIM") == "1" or not os.path.exists("/dev/i2c-1")      # gerçek kart yok

# tur: sayfada gösterilecek ek kontrol paneli
DENEYLER = [
    dict(id="ortam", kod="Y01", grup="Hazırlık", ad="Sürüm ve ortam kaydı", betik="ortam.py",
         aciklama="İşletim sistemi, Python ve kütüphane sürümleri, config.txt'de I2C/SPI ayarları ve betiklerin SHA256 değerleri."),
    dict(id="i2c", kod="Y08", grup="Hazırlık", ad="I2C tarama", betik="i2c_tarama.py",
         aciklama="I2C-1 hattı taranır. Beklenen: yalnız 0x48 (ADS1115) ve 0x62 (MCP4725). ADS1115 yazmacı yazılıp geri okunur, olmayan 0x49 adresine erişim hatası yakalanır."),
    dict(id="led", kod="Y04", grup="Çıkışlar", ad="LED testi", betik="led.py",
         aciklama="8 LED (0-7) sırayla tek tek yanar (yürüyen 1), sonra hepsi birden. Her LED doğru sırada ve tek başına yanmalı."),
    dict(id="segment", kod="Y04", grup="Çıkışlar", ad="Segment testi", betik="segment.py",
         aciklama="Önce sol, sonra sağ hanede a, b, c, d, e, f, g ve nokta tek tek yanar (yürüyen 0). Sonunda iki hanede 8."),
    dict(id="sayac", kod="Y05", grup="Çıkışlar", ad="Sayaç 00-99", betik="sayac.py",
         aciklama="Göstergede 00'dan 99'a sayaç, LED'lerde ileri-geri yürüyen ışık. İki hane sırayla taranır (çoklama); tarama frekansı ölçülür."),
    dict(id="pwm", kod="Y06", grup="Çıkışlar", ad="Parlaklık (PWM)", betik="pwm.py",
         aciklama="LED_EN (GPIO13) 1 kHz PWM ile sürülür: %0, %25, %50, %100 ve nefes efekti. Tüm LED'ler ve '8.8.' yanar."),
    dict(id="girisler", kod="Y07", grup="Girişler", ad="Anahtar ve buton", betik="girisler.py",
         aciklama="LED 0-3 = SW1-SW4, LED 4-7 = BTN1-BTN4, gösterge = anahtarların oluşturduğu sayı (00-15, SW1 en düşük bit). Her buton basışı 20 ms sıçrama önlemeyle sayılır."),
    dict(id="adc", kod="Y09", grup="Analog", ad="ADC okuma", betik="adc.py",
         aciklama="ADC, gerilimi sayıya çevirir. Potansiyometreyi çevirdikçe gösterge gerilimi volt olarak yazar, LED'ler çubuk gibi dolar.",
         isaret="pot",
         adimlar=["Çalıştır'a basın.", "Potansiyometreyi bir uçtan öbür uca yavaşça çevirin.", "Gösterge 0.0 ile 3.3 (en fazla 3.4) arasında değişir, 8 LED sırayla dolar.", "Aşağıdaki çubuklar aynı değeri virgülden sonra 3 basamakla gösterir."]),
    dict(id="dac", kod="Y10", grup="Analog", ad="DAC çıkışı", betik="dac.py", tur="dac",
         aciklama="DAC, sayıyı gerilime çevirir: seçtiğiniz gerilimi kart J6 ucundan verir. Önce 5 farklı gerilimi kendisi verip ölçer (birkaç saniye), sonra sıra size geçer.",
         isaret="j6",
         adimlar=["Multimetreyi DC volta alın. Kırmızı prob J6'nın sol pinine, siyah prob sağ pinine (resimde + ve −).", "Çalıştır'a basın ve 5 saniye bekleyin. Kart resminin altında 'J6 çıkışı: 0,00 V' yazınca sıra sizde.", "Kartta BTN3'e basılı tutun: gerilim artar. BTN2 azaltır, BTN4 hemen 0 V yapar.", "Göstergedeki volt ile multimetre aynı olmalı. Aynısını aşağıdaki kaydırıcıyla da yapabilirsiniz."]),
    dict(id="role", kod="Y11", grup="Analog", ad="J5 giriş rölesi", betik="role.py",
         aciklama="J5, karta dışarıdan gerilim verilen giriştir. Arada bir röle var: açıkken gerilim ADC'ye ulaşır, kapalıyken kesilir. Röle 1,5 saniyede bir açılıp kapanır.",
         isaret="j5",
         adimlar=["Çalıştır'a basın.", "Kablonun bir ucunu önce J5'in sol pinine (resimde 1), sonra öbür ucunu 3V3 deliğine takın (resimde 2). Sağ pin GND'dir, ona değdirmeyin.", "Röle açıkken gösterge 3.3 ya da 3.4 yazar. Kapanınca gösterge söner ve okunan değer 0 olur.", "Çıkarırken önce 3V3 deliğindeki ucu çekin."]),
    dict(id="kontrol", kod="—", grup="Serbest", ad="Elle kontrol", betik="kontrol.py", tur="kontrol",
         aciklama="Göstergeye istediğiniz sayıyı/yazıyı yazın, LED'leri tek tek açıp kapatın, parlaklığı ayarlayın. Karttaki anahtar ve butonlar canlı görünür."),
    # ---- MUH211 FPGA lab'ları: devre Pi'de yazılımla kurulur, HAT'in anahtar/buton/LED/göstergesiyle denenir
    dict(id="lab0", kod="L0", grup="MUH211 lab'ları", ad="Intro · 2'ye 1 MUX", betik="lab0_mux.py",
         aciklama="Mux2x1: s = 0 iken c = a, s = 1 iken c = b. Önce testbench'in 8 durumu denetlenir, sonra kartta anahtarlarla denenir.",
         eslesme=[["a", "SW1"], ["b", "SW2"], ["s", "SW3"], ["c", "LED 7"], ["seçilen giriş", "sol hane (A / b)"], ["c", "sağ hane"]]),
    dict(id="lab1", kod="L1", grup="MUH211 lab'ları", ad="Lab 1 · Kombinasyonel devre", betik="lab1_kombinasyonel.py",
         aciklama="Laboratuvarda verilen F = 1 mintermlerini yazın. Doğruluk tablosu, kanonik SOP/POS, en sade SOP/POS (Quine-McCluskey) ve Verilog ifadesi çıkarılır; devre kartta çalışır.",
         parametre=[dict(ad="minterm", etiket="F = 1 mintermler (8 ve üstü varsa 4 giriş)", varsayilan="1,3,5,6,7", metin=True)],
         eslesme=[["A (en anlamlı)", "SW1"], ["B", "SW2"], ["C", "SW3"], ["D (4 girişte)", "SW4"], ["F", "LED 0"], ["kombinasyon / F", "sol hane / sağ hane"]]),
    dict(id="lab2", kod="L2", grup="MUH211 lab'ları", ad="Lab 2 · Toplayıcı / çıkarıcı", betik="lab2_toplayici.py",
         aciklama="addsub2_top: iki hücre (tam toplayıcı + tam çıkarıcı + 2'ye 1 MUX). Önce tb_addsub2'nin 32 satırlık tablosu, sonra kartta canlı. Kartta 5. anahtar olmadığından S, BTN1 ile değiştirilir.",
         eslesme=[["sw[0] A0, sw[1] A1", "SW1, SW2"], ["sw[2] B0, sw[3] B1", "SW3, SW4"], ["sw[4] S", "BTN1 (bas: + / −)"],
                  ["led[0] R0, led[1] R1", "LED 0, LED 1"], ["led[2] Cout / Borç", "LED 2"], ["led[7] mod", "LED 7"], ["sonuç", "gösterge"]]),
    dict(id="lab3", kod="L3", grup="MUH211 lab'ları", ad="Lab 3 · Öncelik kodlayıcı", betik="lab3_oncelik.py",
         aciklama="PriorityEncode8: code = 1 olan en anlamlı girişin numarası, z = hiç giriş yok. 256 girişin hepsi denetlenir; kartta 4 anahtar + 4 buton = 8 giriş.",
         eslesme=[["in[0..3]", "SW1..SW4"], ["in[4..7]", "BTN1..BTN4 (basılı tut)"], ["code[2:0]", "LED 0-2"], ["z", "LED 7"], ["code", "sağ hane ('--' = z)"]]),
    dict(id="lab4", kod="L4", grup="MUH211 lab'ları", ad="Lab 4 · Sayaç ve 7 segment", betik="lab4_sayac.py",
         aciklama="Top = ClkDiv + Count4 + Seg7Decode. 4 bit yukarı/aşağı sayaç, değeri onaltılık (0-F) gösterir. Seg7Decode kodları testbench'teki beklenen değerlerle karşılaştırılır.",
         eslesme=[["enable", "SW1"], ["upDown (1 = yukarı)", "SW2"], ["rst", "BTN1 (basılı tut)"], ["seg7 / digit1", "sol hane"], ["count[3:0]", "LED 0-3"], ["clkCounter", "LED 7"]]),
    dict(id="lab5", kod="L5", grup="MUH211 lab'ları", ad="Lab 5 · Durum makinesi (FSM)", betik="lab5_fsm.py",
         aciklama="Örnek senaryo, yaya butonlu trafik ışığı (Moore FSM, 6 durum). Durum kodlaması ve geçiş tablosu kayda yazılır. Laboratuvarda verilen senaryo farklı olabilir.",
         eslesme=[["yaya butonu", "BTN1"], ["gece modu", "SW1"], ["reset", "BTN4"], ["araç kırmızı / sarı / yeşil", "LED 0 / 1 / 2"],
                  ["yaya bekliyor", "LED 5"], ["yaya kırmızı / yeşil", "LED 6 / 7"], ["durum / kalan s", "sol / sağ hane"]]),
    dict(id="lab6", kod="L6", grup="MUH211 lab'ları", ad="Lab 6 · Hakem (Arbiter) HLSM", betik="lab6_hakem.py",
         aciklama="İki kullanıcı tek kaynağı paylaşır; kurallar 1-7. Önce 10 yönlendirilmiş + 5000 rastgele çevrimlik test, sonra kartta (saat 2 Hz). Adım modunda (SW3) saat BTN3 ile tek tek ilerler: iki isteği aynı saatte vermek kolaylaşır.",
         eslesme=[["ra / rb", "SW1 / SW2"], ["PA / PB (0-3)", "BTN1 / BTN2 (bas: arttır)"], ["clk", "otomatik ya da BTN3 (SW3 = adım modu)"],
                  ["rst", "BTN4 (basılı tut)"], ["ga / gb", "LED 0 / LED 1"], ["ra / rb", "LED 4 / LED 5"], ["clk", "LED 7"], ["PA / PB", "sol / sağ hane"]]),
]
for _d in DENEYLER:
    _d.update(ornekler.LAB.get(_d["id"], {}))        # lab anlatımı ve örnekler
DENEY = {d["id"]: d for d in DENEYLER}


class Yonetici:
    def __init__(self):
        self.kilit = threading.Lock()
        self.islem = threading.Lock()   # başlat / durdur sırayla yapılsın
        self.surec = None
        self.deney = None
        self.satirlar = []          # (sıra, metin)
        self.sira = 0
        self.durum = {}
        self.kareler = []           # (sıra, ms, değişen alanlar): sayfa hiçbir değişikliği kaçırmadan oynatır
        self.kare_no = 0
        self.basladi = None
        self.bitti = None
        self.cikis_kodu = None
        self.kayit_adi = None
        self._kayit = None

    def _kare(self, veri):
        """Kartta görünen bir değişikliği sıraya ekler (kilit altında çağrılır)."""
        k = {a: veri[a] for a in ("ekran", "adim", "sw", "btn") if a in veri}
        if k:
            self.kare_no += 1
            self.kareler.append((self.kare_no, int(time.monotonic() * 1000), k))
            if len(self.kareler) > 400:
                del self.kareler[:100]

    def _ekle(self, metin):
        with self.kilit:
            self.sira += 1
            self.satirlar.append((self.sira, metin))
            if len(self.satirlar) > 2000:
                del self.satirlar[:500]
        if self._kayit:
            try:
                self._kayit.write(metin + "\n"); self._kayit.flush()
            except ValueError:
                pass

    def _oku(self, surec, kayit):
        for satir in surec.stdout:
            satir = satir.rstrip("\r\n")
            if satir.startswith("@"):
                try:
                    veri = json.loads(satir[1:])
                    with self.kilit:
                        self.durum.update(veri)
                        self._kare(veri)
                    continue
                except ValueError:
                    pass
            self._ekle(satir)
        kod = surec.wait()
        with self.kilit:
            if surec is self.surec:
                self.cikis_kodu = kod
                self.bitti = time.monotonic()
        self._ekle("--- durdu ---" if kod == 0 else f"--- durdu (çıkış kodu {kod}) ---")
        kayit.close()
        if self._kayit is kayit:
            self._kayit = None

    def calisiyor(self):
        return self.surec is not None and self.surec.poll() is None

    def durdur(self, bekle=4.0):
        s = self.surec
        if s is None or s.poll() is not None:
            return
        self._ekle("--- durduruluyor ---")
        try:
            if os.name == "posix":
                s.send_signal(signal.SIGTERM)
            else:
                s.terminate()
            s.wait(bekle)
        except subprocess.TimeoutExpired:
            s.kill(); s.wait(2)
        time.sleep(0.2)

    def pinleri_bosalt(self):
        """Terminalden açık kalmış bir MühTas betiği pinleri tutuyorsa kapatır ('GPIO busy' olmasın)."""
        if os.name != "posix":
            return
        desen = r"^(/usr/bin/)?python3 (-u )?([^ ]*/)?(muhtas_uygulama|demo_sayac|test_[a-z_]+|hat_[a-z]+)\.py"
        if subprocess.run(["pkill", "-TERM", "-f", desen]).returncode == 0:
            for _ in range(20):
                time.sleep(0.1)
                if subprocess.run(["pgrep", "-f", desen], stdout=subprocess.DEVNULL).returncode:
                    break
            self._ekle("Açık kalmış başka bir kart programı kapatıldı.")

    def baslat(self, did, param):
        d = DENEY[did]
        self.durdur()
        self.pinleri_bosalt()
        betik = os.path.join(KOK, "deneyler", d["betik"])
        args = []
        for p in d.get("parametre", []):
            v = param.get(p["ad"], p["varsayilan"])
            if p.get("metin"):
                args.append(str(v)[:80])
                continue
            try:
                v = max(p["min"], min(p["max"], float(v)))
            except (TypeError, ValueError):
                v = p["varsayilan"]
            args.append(str(int(v)) if float(v).is_integer() and isinstance(p["varsayilan"], int) else str(v))
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
        damga = time.strftime("%Y%m%d_%H%M%S")
        self.kayit_adi = f"{damga}_{d['kod'].replace('—', 'X')}_{did}.log"
        self._kayit = open(os.path.join(KAYIT, self.kayit_adi), "w", encoding="utf-8")
        self._kayit.write(f"# {d['kod']} {d['ad']}  {time.strftime('%d.%m.%Y %H:%M:%S')}  parametre: {' '.join(args) or '-'}\n")
        with self.kilit:
            self.deney = did
            self.durum = {}
            self._kare(dict(ekran=[0, 0, 0], adim=""))
            self.basladi, self.bitti, self.cikis_kodu = time.monotonic(), None, None
        self._ekle(f"=== {d['kod']} {d['ad']} başladı {time.strftime('%H:%M:%S')} ===")
        self.surec = subprocess.Popen([sys.executable, "-u", betik, *args], cwd=KOK, env=env,
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      text=True, encoding="utf-8", errors="replace", bufsize=1)
        threading.Thread(target=self._oku, args=(self.surec, self._kayit), daemon=True).start()

    def komut(self, veri):
        s = self.surec
        if s and s.poll() is None:
            try:
                s.stdin.write(json.dumps(veri) + "\n"); s.stdin.flush()
                return True
            except (BrokenPipeError, OSError):
                pass
        return False

    def guvenli_kapat(self):
        self.durdur()
        r = subprocess.run([sys.executable, os.path.join(KOK, "deneyler", "kapat.py")], cwd=KOK,
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15)
        self._ekle((r.stdout + r.stderr).strip() or "kapat.py çalıştı")
        with self.kilit:
            self.durum.update(ekran=[0, 0, 0], enable=[0, 0])
            self._kare(dict(ekran=[0, 0, 0]))

    def anlik(self, son, kson=None):
        with self.kilit:
            return dict(
                deney=self.deney, calisiyor=self.calisiyor(), cikis_kodu=self.cikis_kodu,
                sure=(self.bitti or time.monotonic()) - self.basladi if self.basladi else 0, sim=SIM, kayit=self.kayit_adi,
                durum=self.durum, satirlar=[t for n, t in self.satirlar if n > son], sira=self.sira,
                ilk=self.satirlar[0][0] if self.satirlar else 0,
                kareler=[k for k in self.kareler if k[0] > kson] if kson is not None else [],
                kno=self.kare_no, simdi=int(time.monotonic() * 1000),
            )


Y = Yonetici()


class Isleyici(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _gonder(self, kod, govde, tur="application/json; charset=utf-8"):
        if isinstance(govde, (dict, list)):
            govde = json.dumps(govde, ensure_ascii=False)
        if isinstance(govde, str):
            govde = govde.encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(govde)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(govde)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            with open(os.path.join(KOK, "static", "index.html"), "rb") as f:
                return self._gonder(200, f.read(), "text/html; charset=utf-8")
        if u.path == "/kart.webp":
            with open(os.path.join(KOK, "static", "kart.webp"), "rb") as f:
                return self._gonder(200, f.read(), "image/webp")
        if u.path == "/api/deneyler":
            return self._gonder(200, DENEYLER)
        if u.path == "/api/durum":
            q = parse_qs(u.query)
            son = int(q.get("son", ["0"])[0] or 0)
            return self._gonder(200, Y.anlik(son, int(q["kson"][0]) if "kson" in q else None))
        if u.path == "/api/kayitlar":
            adlar = sorted(os.listdir(KAYIT), reverse=True)[:100]
            return self._gonder(200, adlar)
        if u.path.startswith("/kayitlar/"):
            ad = os.path.basename(u.path)
            yol = os.path.join(KAYIT, ad)
            if ad.endswith(".log") and os.path.isfile(yol):
                with open(yol, "rb") as f:
                    return self._gonder(200, f.read(), "text/plain; charset=utf-8")
        return self._gonder(404, {"hata": "bulunamadı"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        try:
            veri = json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            veri = {}
        p = urlparse(self.path).path
        try:
            if p == "/api/baslat":
                if veri.get("id") not in DENEY:
                    return self._gonder(400, {"hata": "bilinmeyen deney"})
                with Y.islem:
                    Y.baslat(veri["id"], veri.get("param") or {})
            elif p == "/api/durdur":
                with Y.islem:
                    Y.durdur()
            elif p == "/api/komut":
                return self._gonder(200, {"tamam": Y.komut(veri)})
            elif p == "/api/kapat":
                with Y.islem:
                    Y.guvenli_kapat()
            else:
                return self._gonder(404, {"hata": "bulunamadı"})
        except Exception as e:
            return self._gonder(500, {"hata": str(e)})
        return self._gonder(200, {"tamam": True})


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else (80 if os.name == "posix" and os.geteuid() == 0 else 8000)
    sunucu = ThreadingHTTPServer(("0.0.0.0", port), Isleyici)
    print(f"Raspberry Pi Educational HAT deney paneli: http://0.0.0.0:{port}/", flush=True)

    def bitir(*_):
        threading.Thread(target=sunucu.shutdown, daemon=True).start()
    signal.signal(signal.SIGTERM, bitir)
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        Y.durdur()


if __name__ == "__main__":
    main()
