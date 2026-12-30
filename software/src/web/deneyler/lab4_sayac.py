#!/usr/bin/env python3
"""Lab 4: 4 bitlik yukarı/aşağı sayaç ve 7 segment (Top = ClkDiv + Count4 + Seg7Decode).
Kartta: enable = SW1, upDown = SW2 (1 = yukarı), rst = BTN1 (basılı tutulur).
Gösterge sol hane (digit1) = sayaç (0-F), LED 0-3 = count[3:0], LED 7 = bölünmüş saat (clkCounter)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ortak import HAT, Testbench, durum, log, sonuc

hz = 2.0
hz = max(0.2, min(20.0, hz))

# testbench'teki beklenen seg7 kodları: seg7[6:0] = {a,b,c,d,e,f,g}, aktif-düşük (ortak anot)
TB_SEG7 = ["0000001", "1001111", "0010010", "0000110", "1001100", "0100100", "0100000", "0001111",
           "0000000", "0000100", "0001000", "1100000", "0110001", "1000010", "0110000", "0111000"]


def seg7_decode(bin4):
    """case(bin) ... endcase: aktif-düşük 7 bit kod."""
    tablo = {0: 0x7E, 1: 0x30, 2: 0x6D, 3: 0x79, 4: 0x33, 5: 0x5B, 6: 0x5F, 7: 0x70,
             8: 0x7F, 9: 0x7B, 10: 0x77, 11: 0x1F, 12: 0x4E, 13: 0x3D, 14: 0x4F, 15: 0x47}   # {a..g}, 1 = yanar
    return (~tablo[bin4]) & 0x7F


def count4(count, rst, enable, up):
    if rst:
        return 0
    if enable:
        return (count + 1) & 0xF if up else (count - 1) & 0xF
    return count


def seg7_kart(seg7):
    """{a..g} aktif-düşük kodu kartın desenine (bit0 = a, 1 = yanar) çevirir."""
    return sum((1 - (seg7 >> (6 - i) & 1)) << i for i in range(7))


tb = Testbench("Lab4")
c = count4(0, 1, 1, 1)
for adim in range(16):                         # yukarı sayma 0..F
    tb.kontrol(f"{seg7_decode(c):07b}", TB_SEG7[c], f"yukarı, count={c:X}: seg7={seg7_decode(c):07b}")
    c = count4(c, 0, 1, 1)
tb.kontrol(c, 0, "F'den sonra 0'a sarma")
c = 0xF
for _ in range(16):                            # aşağı sayma F..0
    tb.kontrol(f"{seg7_decode(c):07b}", TB_SEG7[c], f"aşağı, count={c:X}")
    c = count4(c, 0, 1, 0)
tb.kontrol(count4(5, 0, 0, 1), 5, "enable=0 iken sayaç durur")
tb.kontrol(count4(9, 1, 1, 1), 0, "rst=1 iken sayaç 0")
ok = tb.bitir()
log("Seg7Decode tablosu (testbench sırası a b c d e f g, 0 = yanar):")
for i in range(16):
    log(f"   {i:X} -> {seg7_decode(i):07b}")
sonuc(ok, f"Testbench {tb.gecen}/{tb.toplam} PASSED. Saat {hz} Hz.")

hat = HAT(girisler=True)
count, clk_out = 0, 0
yarim = 1 / (2 * hz)                            # ClkDiv: her yarım periyotta clkOut ters döner
try:
    hat.ac()
    log(f"Canlı: SW1 = enable, SW2 = upDown, BTN1 = rst. Bölünmüş saat {hz} Hz. Durdur ile çıkılır.")
    sonraki = time.monotonic() + yarim
    while True:
        sw, bt = hat.girisler()
        enable, up, rst = sw[0], sw[1], bt[0]
        if time.monotonic() >= sonraki:
            sonraki = max(sonraki + yarim, time.monotonic() + yarim / 2)
            clk_out ^= 1
            if clk_out:                          # posedge clkCounter
                yeni = count4(count, rst, enable, up)
                if yeni != count:
                    count = yeni
                    durum(adim=f"count = {count:X}  (enable={enable}, upDown={up}, rst={rst})  seg7 = {seg7_decode(count):07b}")
        hat.tara(seg7_kart(seg7_decode(count)), 0, count | clk_out << 7)
finally:
    hat.kapat()
