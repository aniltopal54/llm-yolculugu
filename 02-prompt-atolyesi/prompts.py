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

# 2. AŞAMA: Ayrıntılı Prompt (Tek değişiklik: Kategori tanımları ve sınır kuralları eklendi)
_KATEGORI_TANIMLARI = """Aşağıdaki müşteri e-postasının tonunu ve amacını verilen kategori kurallarına göre sınıflandır:

Kategori Tanımları:
- ACIL: Yalnızca canlı sistemin/üretim ortamının durması, kritik zaman aşımı (timeout) veya veri sızıntısı/güvenlik ihlali durumları. Mesaj çok kibar yazılmış olsa bile güvenlik veya canlı kesinti varsa ACIL seçilmelidir.
- SIKAYET: Hizmet gecikmesi, çalışmayan yan özellikler, fatura hatası veya memnuniyetsizlik bildirimleri. İronik/iğneleyici övgü ("harika bozmuşsunuz" vb.) içeren mesajlar SIKAYET'tir.
- TESEKKUR: Sorunun çözülmesinden veya hizmet kalitesinden duyulan memnuniyet. Mesajın başında geçmişte yaşanan bir zorluk anlatılsa bile sonuçta memnuniyet bildiriliyorsa TESEKKUR seçilmelidir.
- BILGI: Fiyat, paket kapsamı, özellik takvimi veya mevcut destek kaydının durumunu sitem etmeden öğrenme talepleri. Mesajda "çok acil merak ediyorum" gibi ifadeler geçse bile gerçek bir kesinti/güvenlik riski yoksa BILGI seçilmelidir."""

P2_AYRINTILI = _KATEGORI_TANIMLARI + """

E-posta: "{eposta}"
"""

PROMPTLAR = {
    "p1_kisa": {
        "baslik": "1. Kısa Prompt (Zero-shot)",
        "degisiklik": "Başlangıç noktası: Yalnızca görev ve etiket isimleri",
        "sablon": P1_KISA,
    },
    "p2_ayrintili": {
        "baslik": "2. Ayrıntılı Prompt",
        "degisiklik": "+ Kategori tanımları ve sınır kuralları eklendi",
        "sablon": P2_AYRINTILI,
    },
}
