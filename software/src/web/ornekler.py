#!/usr/bin/env python3
"""MUH211 lab'larının sayfadaki kısa anlatımı ve elle denenecek örnekleri.

sw     : SW1..SW4 konumu ("1" = aşağı, "0" = yukarı, "-" = fark etmez)
btn    : buton işlemi (yoksa boş)
adim   : sırayla yapılacaklar (yalnız gereken örneklerde)
ekran  : göstergede beklenen iki hane, led: yanan LED'ler, yanip: yanıp sönen LED'ler
sonuc  : beklenen sonucun açıklaması
"""
LAB = {
    "lab0": dict(
        anlatim="MUX bir seçicidir: iki girişten (a ve b) birini çıkışa (c) bağlar. Hangisinin geçeceğini s belirler; "
                "s = 0 ise a, s = 1 ise b geçer. Göstergenin sol hanesi seçilen girişi, sağ hanesi çıkışı gösterir.",
        ornekler=[
            dict(ad="a seçili", sw="100-", ekran="A1", led=[7], sonuc="s = 0 olduğu için a geçer. a = 1, yani c = 1."),
            dict(ad="b seçili", sw="101-", ekran="b0", led=[], sonuc="Yalnız SW3 değişti. Artık b geçer; b = 0, yani c = 0."),
        ]),
    "lab1": dict(
        anlatim="Üç anahtar A, B, C girişleridir ve 0'dan 7'ye bir sayı oluşturur. Bu sayı yukarıdaki kutuda yazılı "
                "mintermlerden biriyse F = 1 olur ve LED 0 yanar. Program en sade ifadeyi ve Verilog satırını da kayda yazar.",
        ornekler=[
            dict(ad="F = 1 olan durum", sw="110-", ekran="61", led=[0], sonuc="A B C = 110, yani 6. Listede 6 var: F = 1."),
            dict(ad="F = 0 olan durum", sw="100-", ekran="40", led=[], sonuc="A B C = 100, yani 4. Listede 4 yok: F = 0."),
        ],
        not_="Örnekler kutudaki 1,3,5,6,7 listesi içindir (F = C + AB)."),
    "lab2": dict(
        anlatim="0 ile 3 arasında iki sayıyı toplar ya da çıkarır. A'yı SW1-SW2, B'yi SW3-SW4 verir; SW1 ve SW3 birler basamağıdır. "
                "BTN1'e her basışta toplama ile çıkarma arasında geçilir, çıkarmada LED 7 yanar.",
        ornekler=[
            dict(ad="Toplama: 2 + 3", sw="0111", btn="LED 7 yanıyorsa BTN1'e bir kez basın", ekran=" 5", led=[0, 2],
                 sonuc="Sonuç 5 = 101. R = 01 (LED 0), elde = 1 (LED 2)."),
            dict(ad="Çıkarma: 1 − 3", sw="1011", btn="LED 7 yanana kadar BTN1'e basın", ekran="-2", led=[1, 2, 7],
                 sonuc="Sonuç eksi çıktığı için borç oluşur (LED 2). LED 7 çıkarma modunu gösterir."),
        ]),
    "lab3": dict(
        anlatim="Sekiz girişten 1 olanların en büyüğünün numarasını verir. İlk dört giriş (0-3) anahtarlarda, son dördü (4-7) butonlardadır. "
                "Hiç giriş yoksa göstergede -- çıkar ve LED 7 yanar.",
        ornekler=[
            dict(ad="İki anahtar birden", sw="1010", ekran="C2", led=[1], sonuc="0 ve 2 numaralı girişler 1. Büyük olan 2 kazanır; 2 = 010."),
            dict(ad="Buton öne geçer", sw="1010", btn="BTN2'yi basılı tutun", ekran="C5", led=[0, 2],
                 sonuc="BTN2 = 5 numaralı giriş. 5, 2'den büyük olduğu için kazanır; 5 = 101. Bırakınca 2'ye döner."),
        ]),
    "lab4": dict(
        anlatim="Sol hanede 0'dan F'ye (onaltılık, 0-15) sayan bir sayaçtır; saniyede 2 sayar. SW1 sayacı çalıştırır, SW2 yönü seçer, "
                "BTN1'i basılı tutunca 0'a döner. LED 0-3 aynı sayının ikilik halidir, LED 7 saatle birlikte yanıp söner.",
        ornekler=[
            dict(ad="Yukarı say", sw="11--", ekran="0→F", led=[], yanip=[7], sonuc="0, 1, 2 … 9, A, b, C, d, E, F diye artar, sonra 0'a döner."),
            dict(ad="Aşağı say", sw="10--", ekran="F→0", led=[], yanip=[7], sonuc="Aynı sayılar geriye gider. SW1'i 0 yaparsanız olduğu yerde durur."),
        ]),
    "lab5": dict(
        anlatim="Yaya butonlu bir trafik ışığıdır. Araçlara yeşil yanarken yaya BTN1'e basarsa ışıklar sırayla değişip yayaya yol verir. "
                "Sol hane kaçıncı durumda olduğunu, sağ hane kalan saniyeyi gösterir. BTN4 basılı tutulursa başa döner.",
        ornekler=[
            dict(ad="Yaya geçişi", sw="0---", btn="BTN1'e bir kez basın", ekran="0→4", led=[],
                 adim=["Araç yeşil: LED 2 ve 6", "Araç sarı, 2 s: LED 1 ve 6", "Yaya yeşil, 5 s: LED 0 ve 7",
                       "Yaya bitiyor, 3 s: LED 7 yanıp söner", "Kırmızı-sarı, 1 s: LED 0, 1 ve 6, sonra başa döner"],
                 sonuc="LED 5, yaya beklerken yanar."),
            dict(ad="Gece modu", sw="1---", ekran="5-", led=[], yanip=[1], sonuc="Bütün düzen durur, yalnız sarı (LED 1) yanıp söner. SW1'i 0 yapınca normale döner."),
        ]),
    "lab6": dict(
        anlatim="A ve B aynı kaynağı ister, hakem yalnız birine verir. SW1 = A istiyor, SW2 = B istiyor; izin alanın LED'i yanar (A: LED 0, B: LED 1). "
                "İkisi aynı anda isterse önceliği büyük olan alır. Göstergenin sol hanesi A'nın, sağ hanesi B'nin önceliğidir.",
        ornekler=[
            dict(ad="Yalnız A istiyor", sw="100-", ekran="00", led=[0, 4], yanip=[7],
                 sonuc="Rakip yok, izin A'nın (LED 0). LED 4, A'nın isteğidir. SW2'yi de 1 yapsanız A bırakmadan B alamaz."),
            dict(ad="İkisi birden, B öncelikli", sw="111-", ekran="02", led=[1, 4, 5],
                 adim=["Üç anahtarı da 1 yapın (SW3 saati durdurur)", "BTN2'ye iki kez basın: göstergede 0 2 yazar",
                       "BTN4'e bir kez basın: LED 0 ve LED 1 söner, izin kimsede değil",
                       "BTN3'e bir kez basın: saat ilerler, LED 1 yanar"],
                 sonuc="B'nin önceliği 2, A'nınki 0: izin B'nin (LED 1). LED 4 ve 5 iki isteği gösterir."),
        ],
        not_="Göstergede 0 0 yoksa: BTN1 A'nın, BTN2 B'nin önceliğini değiştirir (0-3 arasında döner)."),
}
