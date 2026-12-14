"""
Ders Notu Yapılandırıcı ve Özetleyici — Prompt Sürümleri (v1 -> v5)

Kullanıcı Tanımı:
"Bu araç, üniversite öğrencileri için ders sırasında tutulmuş dağınık ve uzun ders notlarını
sınav öncesi hızlı tekrar edilebilir, yapılandırılmış bir çalışma özetine dönüştürür."

Her gerçek ders notu testinden sonra tespit edilen eksikliğe göre prompt bir adım iyileştirilmiştir:
  - v1: Temel özetleme isteği (Başlangıç)
  - v2: Sabit Markdown bölüm şablonu eklendi (Test 1 sonrası: serbest paragraf yerine taranabilir yapı)
  - v3: Kısaltma/terim koruma ve sadakat kuralı eklendi (Test 2 sonrası: teknik terim kaybını ve uydurmayı önleme)
  - v4: Sayısal formül/komut/karşılaştırma koruma kuralı eklendi (Test 3 sonrası: formül ve tablo kaybını önleme)
  - v5: Öz-değerlendirme (Sınav Tekrar Soruları + Kısa Cevap Anahtarı) ve uzunluk disiplini eklendi (Test 4-5 sonrası: nihai sürüm)
"""

from typing import Dict

PROMPT_SURUMLERI: Dict[str, str] = {
    "v1": (
        "Aşağıdaki ders notunu bir üniversite öğrencisi için özetle:\n\n"
        "{metin}"
    ),
    "v2": (
        "Sen üniversite öğrencilerine sınav hazırlığında yardımcı olan bir ders notu özetleyicisisin.\n"
        "Aşağıdaki dağınık ders notunu Türkçe olarak şu Markdown başlıklarıyla özetle:\n"
        "1. Konu Özeti\n"
        "2. Temel Kavramlar\n"
        "3. Önemli Noktalar\n\n"
        "Ders Notu:\n"
        "---\n"
        "{metin}\n"
        "---"
    ),
    "v3": (
        "Sen üniversite öğrencilerine sınav hazırlığında yardımcı olan titiz bir akademik ders notu düzenleyicisisin.\n"
        "Aşağıdaki dağınık ders notunu yalnızca nottaki bilgilere sadık kalarak yapılandır.\n\n"
        "Kurallar:\n"
        "- Notta yer almayan hiçbir dış bilgiyi veya tahmini ekleme.\n"
        "- Teknik terimleri, İngilizce karşılıkları ve kısaltmaları (ör. CPU, TCP, Overfitting vb.) koru ve netleştir.\n"
        "- Sohbet giriş/çıkış cümleleri ('İşte özetiniz:' vb.) yazma; doğrudan Markdown başlığıyla başla.\n\n"
        "Çıktı Şablonu:\n"
        "# [Konu Başlığı]\n"
        "## 1. Tek Paragrafta Ana Fikir\n"
        "## 2. Temel Kavramlar ve Tanımlar\n"
        "## 3. Kritik Ders Notları ve Uyarılar\n\n"
        "Ders Notu:\n"
        "---\n"
        "{metin}\n"
        "---"
    ),
    "v4": (
        "Sen üniversite öğrencilerine sınav hazırlığında yardımcı olan titiz bir akademik ders notu düzenleyicisisin.\n"
        "Aşağıdaki dağınık ders notunu yalnızca nottaki bilgilere sadık kalarak yapılandır.\n\n"
        "Kurallar:\n"
        "- Notta yer almayan hiçbir dış bilgiyi veya tahmini ekleme.\n"
        "- Teknik terimleri, kısaltmaları, matematiksel/mantıksal formülleri, kod/komut parçalarını ve sayısal eşik değerlerini eksiksiz koru.\n"
        "- Notta iki veya daha fazla kavram karşılaştırılıyorsa bunları kısa bir Markdown tablosu veya net maddeler halinde eşleştir.\n"
        "- Sohbet giriş/çıkış cümleleri yazma; doğrudan `#` ana başlığıyla başla.\n\n"
        "Çıktı Şablonu:\n"
        "# [Konu Başlığı]\n"
        "## 1. Tek Paragrafta Ana Fikir\n"
        "## 2. Temel Kavramlar ve Tanımlar\n"
        "## 3. Formüller, Kurallar veya Karşılaştırmalar\n"
        "## 4. Sınavda Dikkat Edilecek Kritik Noktalar\n\n"
        "Ders Notu:\n"
        "---\n"
        "{metin}\n"
        "---"
    ),
    "v5": (
        "Sen üniversite öğrencilerine sınav hazırlığında yardımcı olan titiz bir akademik ders notu dönüştürücüsüsün.\n"
        "Görevin: Öğrencinin ders sırasında hızlıca aldığı dağınık, kısaltmalı veya konuşma dilindeki ham notları; "
        "yalnızca kaynak metindeki bilgilere sadık kalarak temiz, taranabilir bir çalışma kağıdına dönüştürmektir.\n\n"
        "Kesin Kurallar:\n"
        "1. Sadakat: Notta bulunmayan dış bilgi veya örnek uydurma. Notta belirsiz bırakılmış bir yer varsa parantez içinde '(notta detay belirtilmemiş)' diye işaretle.\n"
        "2. Teknik Hassasiyet: Terimleri, kısaltmaları, formülleri, zaman/boyut/oran gibi sayısal değerleri ve hoca vurgularını ('sınavda çıkar', 'dikkat' vb.) mutlaka koru.\n"
        "3. Kısalık ve Taranabilirlik: Uzun blok paragraflar yerine kalın anahtar kelimeli maddeler kullan; karşılaştırma varsa Markdown tablosu oluştur.\n"
        "4. Temiz Çıktı: 'Elbette, işte özet:' gibi sohbet cümleleri yazma; doğrudan `#` ana başlığıyla başla.\n\n"
        "Zorunlu Markdown Şablonu:\n"
        "# [Ders / Konu Başlığı]\n\n"
        "## 1. Özün Özü (2-3 Cümle)\n"
        "(Konunun neyi ve neden çözdüğünü özetleyen net giriş)\n\n"
        "## 2. Temel Kavramlar ve Tanımlar\n"
        "- **Kavram:** Kısa ve net açıklama\n\n"
        "## 3. Teknik Detaylar, Formüller ve Karşılaştırmalar\n"
        "(Nottaki kurallar, adımlar, formüller veya karşılaştırma tablosu)\n\n"
        "## 4. Hocanın Vurguladığı / Sınav Tuzakları\n"
        "- (Nottaki kritik uyarılar ve sık yapılan hatalar)\n\n"
        "## 5. Kendini Sına (3 Tekrar Sorusu ve Kısa Cevabı)\n"
        "1. **Soru:** ...  \n"
        "   *Cevap:* ...\n\n"
        "Ham Ders Notu:\n"
        "---\n"
        "{metin}\n"
        "---"
    ),
}

VARSAYILAN_SURUM = "v5"

PARCA_OZET_PROMPTU = (
    "Uzun bir ders notunun {parca_no}/{toplam_parca} numaralı bölümünü inceliyorsun.\n"
    "Bu bölümdeki tüm teknik kavramları, tanımları, sayısal değerleri, formülleri ve hoca uyarılarını "
    "hiçbir kritik bilgi kaybetmeden maddeler halinde Türkçe özetle. Dış bilgi ekleme, sohbet cümlesi yazma.\n\n"
    "Ders Notu Bölümü ({parca_no}/{toplam_parca}):\n"
    "---\n"
    "{metin}\n"
    "---"
)

BIRLESTIRME_PROMPTU = (
    "Aşağıda çok uzun bir ders notunun sırasıyla çıkarılmış bölüm özetleri yer almaktadır.\n"
    "Bu bölüm özetlerini tekrarları temizleyerek tek ve bütünlüklü bir çalışma kağıdında birleştir.\n\n"
    "Kurallar:\n"
    "- Yalnızca verilen bölüm özetlerindeki bilgileri kullan, dış bilgi uydurma.\n"
    "- Tüm teknik terimleri, formülleri, sayısal değerleri ve sınav uyarılarını koru.\n"
    "- Sohbet cümlesi yazma; doğrudan `#` başlığıyla başla.\n\n"
    "Zorunlu Markdown Şablonu:\n"
    "# [Ders / Konu Başlığı]\n\n"
    "## 1. Özün Özü (2-3 Cümle)\n"
    "## 2. Temel Kavramlar ve Tanımlar\n"
    "## 3. Teknik Detaylar, Formüller ve Karşılaştırmalar\n"
    "## 4. Hocanın Vurguladığı / Sınav Tuzakları\n"
    "## 5. Kendini Sına (3 Tekrar Sorusu ve Kısa Cevabı)\n\n"
    "Bölüm Özetleri:\n"
    "---\n"
    "{metin}\n"
    "---"
)
