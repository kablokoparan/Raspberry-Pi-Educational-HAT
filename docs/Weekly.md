# Weekly

Haftalık çalışma özetleri. 22 Kasım'a kadar olan haftalar Trello panosundaki Weekly kartından alınmıştır; sonraki haftalar günlük notlar, test kayıtları ve commit geçmişinden yazılmıştır.

**28.12.2026–03.01.2027**

- Donanım ve yazılım test planlarının sonuç tabloları dolduruldu.
- Gereksinim belgeleri güncellendi. GitLab deposu docs, acceptance-test, hardware ve software klasörlerine ayrıldı.
- Kartın donanımını, kurulumunu ve test sonuçlarını anlatan wiki sayfaları hazırlandı.
- Proje teslim edildi ve hafta-15 etiketi oluşturuldu.

**21.12.2026–27.12.2026**

- ISO1540 (U3) değiştirildi ve ADS1115 ADC I²C hattında görünür hâle geldi. Dört anahtar ve dört buton denendi, hepsinin doğru okunduğu görüldü.
- Karttaki testleri tarayıcıdan başlatan web deney paneli hazırlandı. Panele yedi sayısal tasarım deneyi (Lab 0–6) eklendi.
- Potansiyometre girişindeki lehim sorunu ADS1115'in 4. bacağı yeniden lehimlenerek giderildi. MCP4725 DAC doğru modelle değiştirildi. DAC çıkışında beklenen değere göre en büyük fark 16 mV ölçüldü.
- Harici analog giriş (J5) rölesi dört kez açılıp kapatıldı. Açıkken 3,35 V, kapalıyken 0 V okundu.
- Ana uygulama, test programları ve web paneli GitLab'a eklendi. Projenin adı Raspberry Pi Educational HAT olarak güncellendi ve proje raporu tamamlandı.
- Test planlarındaki sonuç tablolarının doldurulması sonraki haftaya bırakıldı.

**14.12.2026–20.12.2026**

- Şematik, PCB, Gerber, BOM ve gereksinim belgeleri GitLab'a yüklendi. Donanım ve yazılım test planları hazırlandı.
- Kart Raspberry Pi 4'e takılarak ilk kez çalıştırıldı ve 3V3\_HAT hattında 3,3 V ölçüldü.
- LED'lerin ve göstergenin çalışmama nedeni araştırıldı. U7–U4 arasındaki RCLK yolu ile R62–Q7 arasındaki yolun kopuk olduğu bulundu. İki yola tel köprü çekildi, U4 değiştirildi. 18 Aralık'ta sekiz LED ve göstergenin iki hanesi çalıştı.
- I²C hattında ADC ve DAC'ın görünmediği tespit edildi. Ölçümlerde sinyalin ISO1540 (U3) entegresinden geçmediği görüldü.
- Görev takibi GitLab issue ve milestone'larına taşındı, hafta-14 etiketi oluşturuldu.

**07.12.2026–13.12.2026**

- Üretilen PCB'ler teslim alındı ve ilk kartın lehimlenmesine geçildi.
- SMD komponentler lehimlendi. 11 Aralık'ta kartın arka yüzü, 12 Aralık'ta ön yüzü tamamlandı.
- Buton, anahtar, gösterge ve konnektör gibi THT komponentler 13 Aralık'ta lehimlendi. Kartın dizgisi tamamlandı.

**30.11.2026–06.12.2026**

- PCB üretim ve teslim süreci devam etti.

**23.11.2026–29.11.2026**

- PCB üretim süreci devam etti.

**16.11.2026–22.11.2026**
- Raspberry Pi 4/5 uyumlu ek kartın PCB tasarımı son kontrollerin ardından onaylandı.
- PCB üretimi için gerekli Gerber ve delik (Drill) dosyaları hazırlanarak 17 Kasım tarihinde üretici firmaya gönderildi.
- PCB üretim ve teslim süreci devam etmektedir. Kartın teslim alınmasının ardından bileşenlerin lehimlenmesi ve donanım yazılım testlerine geçilecektir.


**09.11.2026–15.11.2026**

- KiCad üzerinde Raspberry Pi ek kartının şematik tasarımındaki son bağlantılar düzenlendi. SN74LVC244A sinyal tamponu ve SN74HC595 kaydırma yazmaçlarının bağlantıları tamamlanarak PCB tasarımına geçildi.
- Şematik için elektriksel kurallar kontrolü (ERC) çalıştırıldı. Kontrol sonucunda 0 hata ve 74 uyarı tespit edildi. Uyarılar incelenerek kontrol edilmesi gereken noktalar belirlendi.
- Şematikte kullanılan bileşenlerin footprint atamaları ve pin eşleşmeleri kontrol edildi. Raspberry Pi 4 ve Raspberry Pi 5'in mekanik ölçüleri dikkate alınarak PCB sınırları, montaj delikleri ve 40 pinli GPIO konnektörünün konumu belirlendi.
- USB-C güç girişi, eFuse, buck regülatör, ADC, DAC ve diğer entegrelerin PCB üzerindeki yerleşimleri yapıldı. LED, buton, anahtar ve iki haneli 7 segment gösterge kullanıcı erişimine uygun şekilde yerleştirildi.
- +5V\_SYS, 3V3\_HAT ve GND hatlarının PCB bağlantıları çizildi. Güç hatlarının genişlikleri düzenlenerek I²C, SPI ve diğer GPIO sinyal bağlantılarının yönlendirilmesi tamamlandı.
- PCB üzerindeki bakır dolgu alanları ve silkscreen yazıları düzenlendi. Tasarım kuralları kontrolü (DRC) çalıştırılarak **PCB çizimi tamamlandı.** Gerber dosyalarının hazırlanması ve üretim aşamasına geçildi.


**02.11.2026–08.11.2026**

- Raspberry Pi 4 ve Raspberry Pi 5 ile uyumlu güç dağıtım devresi üzerinde düzenlemeler yapıldı. Raspberry Pi'nin 5 V hattı ile ek kartın harici USB-C beslemesi arasına jumper eklenerek iki güç kaynağının birbirinden ayrılabilmesi sağlandı.
- Harici güç girişindeki koruma devresi TPS259470A eFuse entegresine göre güncellendi. Entegrenin giriş, çıkış ve koruma bağlantıları düzenlenerek güç devresinin şematik çizimi tamamlandı.
- LDO yerine BUCK regülatör tasarımına geçildi. 5 V girişten 3.3 V elde edilmesi için gerekli direnç, kondansatör ve bobin bağlantıları oluşturuldu.
- MCP4725 DAC entegresinin besleme, I²C haberleşme ve analog çıkış bağlantıları çizildi. ADS1115 ADC entegresinin potansiyometre ve harici analog giriş bağlantıları düzenlendi.
- ISO1540 I²C yalıtım entegresi şematiğe eklenerek analog giriş ve çıkış devrelerinin bağlantıları tamamlandı. Böylece güç ve analog devrelerin şematik tasarımındaki eksik bölümler giderildi.

**26.10.2026–01.11.2026**

- KiCad üzerinde iki haneli 7 segment göstergenin şematik çizimi tamamlandı.
- Güç, GPIO, ADC, LED, buton, anahtar ve gösterge devrelerinin şematik bağlantıları düzenlendi. Tamamlanan bölümler PCB tasarımı öncesindeki kontroller için hazırlandı.
- 27 Ekim–1 Kasım tarihleri arasında proje üzerinde çalışma yapılmadı.

**19.10.2026–25.10.2026**

- KiCad üzerinde Raspberry Pi ek kartının şematik tasarımına başlandı. Harici USB-C güç girişinin VBUS, GND, CC1 ve CC2 bağlantıları, gerekli dirençler ve kondansatörler çizilerek USB-C giriş devresi tamamlandı.
- TPS25940A eFuse entegresinin giriş, çıkış ve kontrol pinleri bağlandı. Aşırı akım koruması ve güç dağıtımı için gerekli devre elemanları eklenerek güç koruma bölümünün şematik çizimi tamamlandı.
- Raspberry Pi'nin 40 pinli GPIO konnektörü şematiğe yerleştirildi. 5 V, 3.3 V, GND ve I²C bağlantıları oluşturuldu. LED, buton, anahtar ve gösterge devrelerinde kullanılacak GPIO hatları isimlendirildi.
- ADC entegresi ve 10 kΩ potansiyometrenin şematik bağlantıları çizildi. Potansiyometreden alınan değişken gerilimin ADC üzerinden okunmasını sağlayan analog giriş devresi tamamlandı.
- Sekiz LED için akım sınırlama dirençleri ve kontrol bağlantıları oluşturuldu. Dört buton ve dört sürgülü anahtarın dijital giriş bağlantıları çizilerek kullanıcı giriş/çıkış devreleri tamamlandı.
- Donanım ve yazılım gereksinimleri dokümanları tamamlandı. Şematik tasarımın ardından yapılacak ERC kontrolü, footprint doğrulaması ve PCB yerleşimi çalışmaları Trello üzerinde ayrı görevler olarak takip edilmeye devam edildi.

**12.10.2026–18.10.2026**

- Harici USB-C güç girişinde kullanılacak TPS25940A eFuse entegresinin aşırı akım sınırlama ve güç hattını koruma özellikleri incelendi.
- Raspberry Pi'nin kendi güç kaynağı ile ek kartın harici güç girişinin birbirini olumsuz etkilememesi için ters akım koruması ve güç dağıtım yöntemleri değerlendirildi.
- Raspberry Pi'de düşük gerilim uyarısı oluşma riskini azaltmak amacıyla 5.1 V besleme hedefi belirlendi. Kablo, konnektör ve PCB yollarındaki gerilim düşümlerinin bu hedef üzerindeki etkileri incelendi.
- Sistemin güç, donanım ve yazılım blok diyagramları gözden geçirilerek Raspberry Pi, güç devresi, kullanıcı girişleri ve göstergelerin sistem içindeki görevleri netleştirildi.
- KiCad üzerinde çizilecek güç devresinin bileşen bağlantıları ve şematik tasarım sırası planlandı.

**05.10.2026–11.10.2026**

- KiCad programında elektronik bileşenlerin şematik sembollerinin seçilmesi, bağlantıların oluşturulması ve devrelerin ayrı bölümler hâlinde çizilmesi için kullanılan araçlar incelendi.
- Ek kartta 8 LED, 4 buton, 4 sürgülü anahtar ve 2 haneli 7 segment gösterge kullanılmasına karar verildi. LED'lerin görsel çıkış, buton ve anahtarların kullanıcı girişi, göstergenin ise sayısal değerleri görüntülemek için kullanılması planlandı.
- Potansiyometreden alınan değişken gerilimi dijital veriye dönüştürmek için ADC, Raspberry Pi tarafından belirlenen sayısal değerlerden analog gerilim üretmek için DAC kullanılması planlandı. Bu entegrelerin I²C üzerinden kontrol edilmesi değerlendirildi.
- Harici besleme için kullanılacak USB-C soketinin VBUS, GND, CC1 ve CC2 bağlantıları incelendi. Güç girişindeki CC dirençleri ve filtreleme kondansatörlerinin devredeki görevleri araştırıldı.

**01.10.2026–04.10.2026**

- Raspberry Pi üzerine takılarak kullanılacak elektronik deney kartının amacı ve temel gereksinimleri belirlendi. Kartın kullanıcı girişlerini okuyabilmesi ve LED ile sayısal gösterge üzerinden çıkış verebilmesi hedeflendi.
- Raspberry Pi'nin 40 pinli GPIO konnektöründeki güç, toprak ve haberleşme pinleri incelendi. Ek kartın Raspberry Pi ile elektriksel bağlantısının bu konnektör üzerinden sağlanması planlandı.
- Ek kartın Raspberry Pi üzerinden veya ayrı bir harici güç kaynağından beslenebilmesi için iki farklı besleme seçeneği belirlendi.
- Projenin şematik tasarım, PCB yerleşimi, üretim, lehimleme ve test aşamalarını içeren genel çalışma planı oluşturuldu.
