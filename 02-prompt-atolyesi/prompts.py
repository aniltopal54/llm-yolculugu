"""
Proje 2: Prompt Mühendisliği Atölyesi — 4 Aşamalı Prompt Tasarımı

Temel Mühendislik Prensibi:
Her adımda YALNIZCA TEK BİR DEĞİŞKEN değiştirilmiştir:
1. p1_kisa       : Yalnızca temel görev tanımı (Zero-shot, tanımsız, formatsız).
2. p2_ayrintili  : p1 üzerine YALNIZCA kategori tanımları ve sınır kuralları eklendi.
3. p3_few_shot   : p2 üzerine YALNIZCA 4 adet etiketli örnek (few-shot) eklendi.
4. p4_formatli   : p3 üzerine YALNIZCA kesin JSON çıktı formatı kısıtı eklendi.
"""

GECERLI_ETIKETLER = ("ACIL", "SIKAYET", "TESEKKUR", "BILGI")

# 1. AŞAMA: Kısa Prompt (Zero-shot, kategori açıklaması ve çıktı kısıtı yok)
P1_KISA = """Aşağıdaki müşteri e-postasının tonunu ve amacını sınıflandır (Kategoriler: ACIL, SIKAYET, TESEKKUR, BILGI).

E-posta: "{eposta}"
"""

PROMPTLAR = {
    "p1_kisa": {
        "baslik": "1. Kısa Prompt (Zero-shot)",
        "degisiklik": "Başlangıç noktası: Yalnızca görev ve etiket isimleri",
        "sablon": P1_KISA,
    },
}
