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

# 3. AŞAMA: Örnekli / Few-Shot Prompt (Tek değişiklik: Test setinde olmayan 4 örnek eklendi)
_FEW_SHOT_ORNEKLER = """

Örnekler:
E-posta: "Selamlar, az önce test ederken şifresiz olarak admin endpoint'ine erişebildiğimizi fark ettik, bakabilir misiniz? İyi günler."
Kategori: ACIL

E-posta: "Bravo gerçekten, son güncellemeden sonra bildirim sesleri hiç susmuyor, uygulamayı kullanamaz olduk!"
Kategori: SIKAYET

E-posta: "Başta veri aktarımında epey ter döktük ama canlı destekteki Zeynep Hanım adım adım yardımcı oldu, çok sağ olun."
Kategori: TESEKKUR

E-posta: "Acil cevap lütfen: Yıllık abonelikte öğrenci indirimi uyguluyor musunuz?"
Kategori: BILGI"""

P3_FEW_SHOT = _KATEGORI_TANIMLARI + _FEW_SHOT_ORNEKLER + """

E-posta: "{eposta}"
"""

# 4. AŞAMA: Çıktı Formatı Belirlenmiş Prompt (Tek değişiklik: Kesin JSON şeması kuralı eklendi)
_FORMAT_KURALI = """

Çıktı Formatı Kuralı:
Hiçbir açıklama, yorum veya Markdown kod bloğu (```) yazma. Yalnızca aşağıdaki geçerli JSON formatında tek satır yanıt ver:
{"kategori": "<ACIL|SIKAYET|TESEKKUR|BILGI>"}"""

P4_FORMATLI = _KATEGORI_TANIMLARI + _FEW_SHOT_ORNEKLER + _FORMAT_KURALI + """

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
    "p3_few_shot": {
        "baslik": "3. Örnekli (Few-shot) Prompt",
        "degisiklik": "+ Her kategori için nüanslı 4 örnek eklendi",
        "sablon": P3_FEW_SHOT,
    },
    "p4_formatli": {
        "baslik": "4. Çıktı Formatlı Prompt (JSON)",
        "degisiklik": "+ Katı JSON çıktı şeması kısıtı eklendi",
        "sablon": P4_FORMATLI,
    },
}
