# Daily

Günlük çalışma kayıtları. 13 Aralık'a kadar olan kayıtlar Trello panosundaki Daily kartından alınmıştır; sonraki günler test kayıtları ve commit geçmişinden yazılmıştır.

**26.12.2026–27.12.2026**

- Kayıtlı çalışma yok.

**25.12.2026**

- Proje raporu tamamlanarak GitLab'a eklendi ve görev listesi güncellendi.

**24.12.2026**

- ADS1115'in 4. bacağı yeniden lehimlendi, potansiyometre 0,04–3,35 V arasında okundu.
- MCP4725 doğru modelle değiştirildi. DAC çıkışında beklenen değere göre en büyük fark 16 mV ölçüldü.
- J5 girişinin rölesi dört kez açılıp kapatıldı. Açıkken 3,35 V, kapalıyken 0 V okundu.
- Ana uygulama, test programları ve web paneli GitLab'a eklendi. Proje adı Raspberry Pi Educational HAT oldu, belgeler buna göre güncellendi.

**23.12.2026**

- Web panelinde sayacın bazı sayıları atlayarak göstermesi düzeltildi.
- DAC'ın yanıt vermeme nedeni araştırıldı. Karttaki MCP4725'in malzeme listesindekinden farklı bir model olduğu anlaşıldı.

**22.12.2026**

- Karttaki testleri tarayıcıdan başlatan web deney paneli hazırlandı ve Raspberry Pi açılışında kendiliğinden başlayacak şekilde ayarlandı.
- Panele Lab 0–6 sayısal tasarım deneyleri eklendi. Deneylerin yazılım denetimleri hatasız tamamlandı.

**21.12.2026**

- ISO1540 (U3) değiştirildi ve ADS1115 ADC 0x48 adresinde görüldü.
- Dört anahtar ve dört buton denendi, hepsi doğru okundu.
- Ana uygulama kart üzerinde ilk kez çalıştırıldı.

**20.12.2026**

- Kayıtlı çalışma yok.

**19.12.2026**

- GitLab deposu ders kurallarına göre düzenlendi. Görevler issue ve milestone olarak eklendi, hafta-14 etiketi oluşturuldu.

**18.12.2026**

- U4 (SN74HC595) yedeğiyle değiştirildi. RCLK yolunun kopuk olduğu bulundu ve U7 ile U4 arasına tel köprü çekildi. Sekiz LED sırayla yandı.
- Göstergenin ikinci hanesi için R62 ile Q7 arasındaki kopuk yola da tel çekildi. İki hanede sayılar doğru görüldü.
- I²C hattında ADC ve DAC bulunamadı. Ölçümlerde sinyalin ISO1540 (U3) entegresinden geçmediği görüldü.

**17.12.2026**

- Raspberry Pi OS kuruldu ve bilgisayardan SSH bağlantısı sağlandı.
- LED ve gösterge test programı çalıştırıldı. LED'ler yanmadı, göstergede yalnızca "8." görüldü. U4 bacaklarındaki gerilimler ölçülerek arıza aranmaya başlandı.

**16.12.2026**

- TP3 noktasından 3V3\_HAT hattı ölçüldü ve 3,3 V görüldü.
- Donanım ve yazılım test planları hazırlandı.
- GitLab deposu Hardware ve Software klasörlerine ayrıldı. Blok diyagramları, günlük ve haftalık kayıtlar eklendi.

**15.12.2026**

- Kayıtlı çalışma yok.

**14.12.2026**

- Şematik, PCB, Gerber, BOM, donanım gereksinimleri ve SRS belgeleri GitLab'a yüklendi.
- Lehimlenen kart ilk kez Raspberry Pi 4'e takıldı. J4 jumper'ları yerleştirildikten sonra yeşil güç LED'i yandı.

**13.12.2026**

- THT komponentlerin lehimi tamamlandı.

**12.12.2026**

- SMD komponentlerin lehimine tamamlandı. Ön yüz lehimlendi.

**11.12.2026**

- SMD komponentlerin lehimine başlandı. Arka yüz lehimlendi.

**18.11.2026-10.12.2026**

- PCB üretim ve teslim süreci devam etmektedir.

**17.11.2026**

- KiCad üzerinde tamamlanan PCB tasarımının üretim dosyaları hazırlandı. Gerber ve delik (Drill) dosyaları oluşturularak üretim için gerekli dosyalar düzenlendi.
- Raspberry Pi 4/5 uyumlu ek kartın PCB üretim dosyaları üretici firmaya gönderilerek kartın üretim süreci başlatıldı.

**16.11.2026**

- Tamamlanan PCB tasarımının bileşen yerleşimleri, güç dağıtım hatları, bağlantı yolları ve genel kart düzeni incelendi.
- PCB tasarımı son kontrollerin ardından danışman hocamız tarafından onaylanarak üretim aşamasına geçilmesine karar verildi.

**15.11.2026**

- KiCad üzerinde PCB'nin kalan bağlantı yolları tamamlandı. Güç ve sinyal hatlarının yerleşimi düzenlenerek tüm bileşenler arasındaki PCB bağlantıları çizildi.
- Kartın bakır dolgu alanları, silkscreen yazıları ve bileşen yerleşimleri son kez gözden geçirildi. Tasarım kuralları kontrolü (DRC) çalıştırılarak Raspberry Pi 4/5 eğitim kartının PCB çizimi tamamlandı.

**14.11.2026**

- KiCad PCB Editor üzerinde +5V\_SYS, 3V3\_HAT ve GND hatlarının bağlantı yolları çizildi. Güç devresinde daha yüksek akım taşıyacak hatların genişlikleri düzenlendi.
- ADC, DAC, I²C ve SPI haberleşme hatlarının PCB üzerindeki bağlantıları çizilmeye başlandı. Sinyal yollarının birbirini kesmemesi için bazı bileşenlerin yerleşimleri yeniden düzenlendi.

**13.11.2026**

- Raspberry Pi'nin 40 pinli GPIO konnektörü, USB-C soketi, güç devresi ve diğer entegrelerin PCB üzerindeki yerleşimleri yapıldı. Güç devresindeki bileşenler birbirine yakın yerleştirilerek bağlantı mesafeleri kısaltıldı.
- LED, buton, anahtar ve iki haneli 7 segment göstergenin kart üzerindeki konumları belirlendi. Kullanıcı tarafından erişilecek bileşenlerin yerleşimi düzenlenerek PCB yerleşim aşaması tamamlandı.

**12.11.2026**

- Proje üzerinde çalışma yapılmadı.

**11.11.2026**

- KiCad üzerinde şematikte kullanılan bileşenlerin footprint atamaları ve pin eşleşmeleri kontrol edildi. USB-C, eFuse, buck regülatör, ADC, DAC ve diğer bileşenlerin PCB kılıfları gözden geçirildi.
- Raspberry Pi 4 ve Raspberry Pi 5'in mekanik ölçüleri dikkate alınarak PCB'nin dış sınırları çizildi. Montaj delikleri ve 40 pinli GPIO konnektörünün kart üzerindeki konumu belirlendi.

**10.11.2026**

- KiCad üzerinde tamamlanan şematik sayfaları kontrol edilerek PCB tasarımına geçiş için hazırlık yapıldı. Güç, GPIO, ADC, DAC ve gösterge devrelerinin bağlantıları gözden geçirildi.
- Şematik için elektriksel kurallar kontrolü (ERC) çalıştırıldı. Kontrol sonucunda 0 hata ve 74 uyarı görüldü. Uyarılar incelenerek PCB tasarımına geçmeden önce kontrol edilmesi gereken noktalar belirlendi.

**09.11.2026**

- KiCad üzerinde SN74LVC244A sinyal tamponu ve iki adet SN74HC595 kaydırma yazmacının bağlantıları düzenlendi. Raspberry Pi'den gelen kontrol sinyallerinin LED ve iki haneli 7 segment gösterge devrelerine aktarılmasını sağlayan bağlantılar oluşturuldu.
- Şematik sayfaları arasındaki güç ve haberleşme hatları kontrol edilerek eksik bağlantılar düzenlendi. Donanım ve yazılım blok diyagramları güncel devre yapısına uygun şekilde yeniden hazırlandı.

**08.11.2026**

- Proje üzerinde çalışma yapılmadı.

**07.11.2026**

- KiCad üzerinde MCP4725 DAC entegresinin 3.3 V besleme, GND, SDA, SCL ve analog çıkış bağlantıları tamamlandı. DAC çıkışına analog gerilimin dışarı aktarılmasını sağlayan bağlantı eklendi.
- ADS1115 ADC entegresinin potansiyometre ve harici analog giriş bağlantıları düzenlendi. I²C haberleşmesi için ISO1540 entegresi şematiğe eklenerek analog giriş ve çıkış devrelerinin bağlantıları tamamlandı.

**06.11.2026**

- Harici güç girişindeki eFuse devresi TPS259470A entegresine göre güncellendi. Entegrenin giriş, çıkış ve koruma bağlantıları düzenlenerek USB-C üzerinden gelen 5 V beslemenin koruma devresinden geçirilmesi sağlandı.
- Hocanın LDO kullanılmaması yönündeki isteğine uygun olarak TPS562201 anahtarlamalı regülatörün şematik çizimi tamamlandı. 5 V girişten 3.3 V elde etmek için gerekli direnç, kondansatör ve bobin bağlantıları oluşturuldu.

**05.11.2026**

- Proje üzerinde çalışma yapılmadı.

**04.11.2026**

- TPS25940A eFuse entegresinin aşırı akım ve aşırı gerilim koruması için kullanılan ILIM ve OVP pinlerinin bağlantıları yeniden düzenlendi. Akım sınırlama direnci ve aşırı gerilim eşiğini belirleyen direnç bölücüsü üzerinde çalışıldı.
- Güç devresindeki giriş ve çıkış hatları ayrı isimlendirilerek USB-C giriş gerilimi ile koruma devresinden sonraki 5 V besleme hattının şematikte birbirinden ayrılması sağlandı.

**03.11.2026**

- Raspberry Pi 4 ve Raspberry Pi 5 ile kullanılabilecek ortak güç bağlantısı üzerinde çalışıldı. Raspberry Pi'nin 40 pinli konnektöründeki 5 V pinleri ile ek kartın harici USB-C beslemesi arasına jumper bağlantısı eklendi.
- Raspberry Pi ve ek kartın ayrı adaptörlerle beslendiği durumda 5 V hatlarının birbirine doğrudan bağlanmaması için jumper ile ayrılabilecek güç dağıtım yapısı oluşturuldu.

**02.11.2026**

- Proje üzerinde çalışma yapılmadı.

**01.11.2026**

- Proje üzerinde çalışma yapılmadı.

**31.10.2026**

- Proje üzerinde çalışma yapılmadı.

**30.10.2026**

- Proje üzerinde çalışma yapılmadı.

**29.10.2026**

- Proje üzerinde çalışma yapılmadı.

**28.10.2026**

- Proje üzerinde çalışma yapılmadı.

**27.10.2026**

- Proje üzerinde çalışma yapılmadı.

**26.10.2026**

- KiCad üzerinde iki haneli 7 segment göstergenin şematik çizimi tamamlandı. Segment bağlantıları, akım sınırlama dirençleri, basamak seçim hatları ve göstergeyi kontrol etmek için gerekli sürücü bağlantıları oluşturuldu.
- Güç, GPIO, ADC, LED, buton, anahtar ve gösterge devrelerinin bağlantıları düzenlenerek Raspberry Pi ek kartının tüm şematik tasarımı tamamlandı.

**25.10.2026**

- KiCad üzerinde 8 LED'in akım sınırlama dirençleri ve kontrol hatlarıyla birlikte şematik çizimi tamamlandı. LED'lerin Raspberry Pi üzerinden kontrol edilmesini sağlayan bağlantılar oluşturuldu.
- Dört buton ve dört sürgülü anahtarın şematik çizimi tamamlandı. Dijital giriş hatları ve gerekli pull-up/pull-down bağlantıları oluşturularak kullanıcı giriş devreleri tamamlandı.

**24.10.2026**

- Proje üzerinde çalışma yapılmadı.

**23.10.2026**

- KiCad üzerinde ADC entegresi ve 10 kΩ potansiyometrenin bağlantıları çizildi. Potansiyometreden alınan değişken gerilimin ADC girişine aktarılmasını sağlayan analog giriş devresi tamamlandı.

**22.10.2026**

- Proje üzerinde çalışma yapılmadı.

**21.10.2026**

- KiCad üzerinde Raspberry Pi'nin 40 pinli GPIO konnektörü şematiğe eklendi. 5 V, 3.3 V ve GND pinleri ilgili güç hatlarına bağlanarak Raspberry Pi ile ek kart arasındaki besleme bağlantıları oluşturuldu.
- Raspberry Pi'nin I²C haberleşme pinleri ile LED, buton, anahtar ve gösterge devrelerinde kullanılacak GPIO hatları belirlendi. İlgili pinler şematik üzerinde isimlendirilerek GPIO bağlantı bölümü tamamlandı.

**20.10.2026**

- KiCad üzerinde harici USB-C güç giriş devresinin şematik çizimi tamamlandı. USB-C soketinin VBUS, GND, CC1 ve CC2 pinleri ile gerekli direnç ve kondansatör bağlantıları oluşturuldu.
- TPS25940A eFuse entegresinin şematik çizimi tamamlandı. Entegrenin giriş, çıkış ve kontrol pinleri bağlanarak aşırı akım koruması ve güç dağıtımı için gerekli devre elemanları şematiğe eklendi.

**19.10.2026**

- KiCad üzerinde ek kartın şematik tasarımına başlandı. İlk olarak USB-C güç girişi, 5.1 V besleme ve koruma devresinde kullanılacak bileşenlerin bağlantıları üzerinde çalışıldı.
- Trello panosu yeniden düzenlenerek güç, GPIO, ADC, DAC, LED, buton, anahtar ve 7 segment gösterge devrelerinin şematik tasarım süreçleri ayrı görev kartlarına ayrıldı.

**18.10.2026**

- Proje üzerinde çalışma yapılmadı.

**17.10.2026**

- Proje üzerinde çalışma yapılmadı.

**16.10.2026**

- Raspberry Pi'nin hem kendi güç bağlantısından hem de ek kart üzerindeki USB-C girişinden beslenebilmesi için planlanan güç dağıtım yapısı incelendi.
- İki besleme kaynağı arasında ters akım oluşmasını önlemek amacıyla kullanılacak koruma devresinin bağlantı gereksinimleri değerlendirildi.

**15.10.2026**

- Raspberry Pi ve ek kartın beslenmesi için hedeflenen 5.1 V gerilim değeri üzerinde çalışıldı.
- Güç kablosu ve PCB yollarındaki gerilim düşümlerinin Raspberry Pi'de düşük gerilim uyarısına neden olmaması için besleme hattında dikkat edilmesi gereken noktalar incelendi.

**14.10.2026**

- Proje üzerinde çalışma yapılmadı.

**13.10.2026**

- Projenin sistem, donanım ve yazılım blok diyagramları gözden geçirildi.
- Güç girişi, Raspberry Pi bağlantısı, kullanıcı girişleri ve göstergelerin sistem içerisindeki görevleri diyagramlarda açıkça gösterildi.

**12.10.2026**

- Harici USB-C güç kaynağından gelen enerjinin Raspberry Pi ve ek karta dağıtılması için planlanan güç devresi incelendi.
- TPS25940A eFuse entegresinin aşırı akım sınırlama ve güç hattını koruma özellikleri araştırıldı.

**11.10.2026**

- Harici güç bağlantısı için kullanılacak USB-C soketinin pin yapısı incelendi.
- USB-C girişindeki CC1 ve CC2 pinlerine bağlanacak dirençlerin ve giriş kondansatörlerinin görevleri değerlendirildi.

**10.10.2026**

- Proje üzerinde çalışma yapılmadı.

**09.10.2026**

- Potansiyometreden alınacak analog gerilimin Raspberry Pi tarafından okunabilmesi için ADC kullanılmasına karar verildi.
- Raspberry Pi üzerinden analog çıkış üretmek amacıyla DAC kullanımı ve bu entegrelerle I²C üzerinden haberleşme yöntemi incelendi.

**08.10.2026**

- Ek kartta 8 LED, 4 buton, 4 anahtar ve 2 haneli 7 segment gösterge kullanılması kararlaştırıldı.
- Potansiyometre üzerinden analog giriş ve DAC üzerinden analog çıkış özellikleri tasarım kapsamına eklendi.
- Raspberry Pi ve ek kartın harici USB-C güç girişi üzerinden beslenebilmesi için güç devresi tasarımına öncelik verildi.

**07.10.2026**

- LED'lerin Raspberry Pi tarafından kontrol edilerek farklı yanma ve PWM parlaklık uygulamalarında kullanılması planlandı.
- Butonların kullanıcı komutlarını almak, anahtarların ise farklı çalışma seçeneklerini belirlemek için kullanılması değerlendirildi.
- İki haneli 7 segment göstergenin sayısal değerleri göstermek amacıyla kullanılması planlandı.

**06.10.2026**

- KiCad programında şematik çizim için kullanılan sembol kütüphaneleri ve bağlantı araçları incelendi.
- Güç devresi, Raspberry Pi GPIO bağlantıları ve giriş/çıkış devrelerinin şematikte ayrı bölümlerde çizilmesine karar verildi.

**05.10.2026**

- Proje üzerinde çalışma yapılmadı.

**04.10.2026**

- Proje üzerinde çalışma yapılmadı.

**03.10.2026**

- Proje üzerinde çalışma yapılmadı.

**02.10.2026**

- Raspberry Pi'nin 40 pinli GPIO konnektöründeki 5 V, 3.3 V, GND ve I²C bağlantıları incelendi.
- Ek kartın Raspberry Pi ile güç ve veri alışverişini sağlayacak bağlantıları için başlangıç pin planı oluşturuldu.

**01.10.2026**

- Raspberry Pi üzerine takılarak kullanılacak elektronik deney kartının amacı ve temel özellikleri belirlendi.
- LED, buton, anahtar ve 7 segment gösterge içeren bir ek kart tasarlanması planlandı.
- Projenin şematik tasarım, PCB üretimi ve test aşamalarından oluşacak genel çalışma planı hazırlandı.
