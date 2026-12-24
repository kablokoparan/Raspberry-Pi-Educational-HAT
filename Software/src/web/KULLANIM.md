# Raspberry Pi Educational HAT Deney Paneli

Pi açılınca kendiliğinden başlar (systemd servisi `muhtas-web`). Bilgisayar ya da telefon
Pi ile aynı yerel ağda olmalı.

1. Tarayıcıda `http://<Pi'nin IP'si>/` adresini açın. Pi'nin adresi `hostname -I` komutuyla görülür.
2. Soldan deneyi seçin, **Çalıştır**'a basın. Deney **Durdur**'a basana kadar sürer.
   Başka bir deneye tıklamak çalışanı durdurur.
3. **Hepsini kapat**: çalışan deneyi durdurur, karttaki tüm çıkışları kapatır.

Her çalıştırmanın çıktısı Pi'de `~/muhtas/web/kayitlar/` klasörüne kaydedilir; sayfanın altındaki
"Eski kayıtlar"dan açılır (test planındaki "Log / kanıt" alanı için).

| Deney | Test planı | Ne yapar |
|---|---|---|
| Sürüm ve ortam kaydı | Y01 | OS, Python, kütüphane sürümleri, I2C/SPI durumu, betik SHA256 |
| I2C tarama | Y08 | 0x48 ve 0x62 aranır, ADS1115 yazmacı doğrulanır |
| LED testi | Y04 | 8 LED tek tek, sonra hepsi |
| Segment testi | Y04 | iki hanede a-g ve nokta tek tek |
| Sayaç 00-99 | Y05 | saniyede 2 sayar; çoklama, tarama frekansı ölçülür |
| Parlaklık (PWM) | Y06 | LED_EN %0/25/50/100 ve nefes efekti |
| Anahtar ve buton | Y07 | LED'lerde SW/BTN, basış sayacı, göstergede anahtar sayısı 00-15 |
| ADC okuma | Y09 | potansiyometreyi çevirin: göstergede volt, LED'lerde çubuk; 4 kanal sayfada canlı |
| DAC çıkışı | Y10 | 5 gerilim verip kendisi ölçer; sonra BTN3 arttırır, BTN2 azaltır, BTN4 0 V yapar (ya da sayfadaki kaydırıcı). J6 multimetreyle ölçülür |
| J5 giriş rölesi | Y11 | J5 sol pinine 3V3 deliğinden kablo; röle 1,5 s'de bir açılıp kapanır, açıkken volt okunur |
| Elle kontrol | — | sayfadan göstergeye yazı, LED aç/kapat, parlaklık |

Bir deney başlarken terminalden açık kalmış başka bir kart programı varsa panel onu kapatır.

## MUH211 FPGA lab'ları (kartımıza uyarlanmış)

Lab'lardaki devre FPGA yerine Pi'de yazılımla kurulur. Önce lab testbench'inin karşılığı çalışır
(PASSED sayısı yazılır), sonra devre kartın anahtar/buton/LED/göstergesiyle canlı denenir.
Her lab'ın sayfasında deneyin kısa anlatımı ve "Kartta dene" altında iki örnek vardır: anahtarları yazan
konuma getirin (1 = aşağı, 0 = yukarı), göstergeyi ve LED'leri sayfadakiyle karşılaştırın. Anahtarlar
doğru konumdayken örneğin çerçevesi sarı olur. Metinler `ornekler.py` dosyasındadır.
Hangi lab sinyalinin hangi kart elemanına bağlandığı her lab'ın sayfasında tablo olarak görünür.

| Lab | Devre | Kartta |
|---|---|---|
| L0 Intro | 2'ye 1 MUX | a, b, s = SW1-3, c = LED 7 |
| L1 | Kombinasyonel devre (mintermler sayfadan girilir; SOP/POS, en sade ifade, Verilog) | A-D = SW1-4, F = LED 0 |
| L2 | 2 bit toplayıcı/çıkarıcı | A = SW1-2, B = SW3-4, S = BTN1, R/Cout = LED 0-2 |
| L3 | 8 bit öncelik kodlayıcı | in[0-3] = SW1-4, in[4-7] = BTN1-4, code = LED 0-2, z = LED 7 |
| L4 | Yukarı/aşağı sayaç + 7 segment | enable = SW1, upDown = SW2, rst = BTN1 |
| L5 | FSM örneği: yaya butonlu trafik ışığı | yaya = BTN1, gece = SW1, reset = BTN4 |
| L6 | Hakem (Arbiter) HLSM | ra/rb = SW1/SW2, PA/PB = BTN1/BTN2, adım = SW3 + BTN3, rst = BTN4 |

## Kurulum

`Software/src` klasörü Pi'ye `~/muhtas` adıyla kopyalanır. Servis dosyasındaki yol `/home/pi` içindir;
kullanıcı adı farklıysa `muhtas-web.service` içindeki iki satır düzeltilir. Ardından Pi'de:

```
sudo cp ~/muhtas/web/muhtas-web.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now muhtas-web
```

Servis her açılışta SPI'yi `dtparam spi=on` ile açar; I2C `raspi-config` ile açılmalıdır.
Panelde giriş ekranı yoktur, bu yüzden yalnız güvenilen bir yerel ağda kullanılmalıdır.
Bilgisayarda denemek için `python sunucu.py 8000` yeterlidir (kart yoksa donanım taklit edilir).
