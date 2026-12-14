# Proje 2: Prompt Mühendisliği Atölyesi — Bulgular ve Proje Özeti

## 1. Proje Amacı ve Görev Tanımı
Bu çalışmada **Türkçe müşteri destek e-postalarının tonunu ve öncelik amacını** dört sınıftan birine (`ACIL`, `SIKAYET`, `TESEKKUR`, `BILGI`) ayırma görevi seçilmiştir. Tahmin yerine kontrollü deneme alışkanlığı kazanmak amacıyla, her aşamada **yalnızca tek bir değişken** değiştirilerek dört farklı prompt tasarlanmış ve 10 örneklik sabit bir doğruluk seti (`veri_seti.json`) üzerinde **`gemini-3.5-flash-lite`** modeli (`temperature=0.0`) ile canlı olarak ölçülmüştür.

Veri seti; doğrudan mesajların yanı sıra **iğneleyici/ironik şikayet**, **çok kibar dille yazılmış kritik veri sızıntısı**, **geçmişteki sorundan bahsedip teşekkürle biten mesaj** ve **"çok acil" ifadesi içeren sıradan özellik sorusu** gibi sınır durumlarını (edge cases) kapsayacak şekilde hazırlanmıştır.

---

## 2. Dosya Yapısı ve Çalıştırma Rehberi

```text
02-prompt-atolyesi/
├── veri_seti.json     # Elle etiketlenmiş 10 örneklik Türkçe e-posta test seti
├── prompts.py         # Her adımda tek değişkenin değiştiği 4 farklı prompt şablonu
├── test_prompts.py    # Gemini API ile otomatik test, ayrıştırma ve CSV üretim scripti
├── sonuclar.csv       # 4 promptun 10 örnekteki canlı Gemini tahmin, format ve doğruluk tablosu
├── bulgular.md        # Ölçüm özeti, 5 cümlelik sonuç yorumu ve değerlendirme soruları
├── .env.example       # Gemini API anahtarı için örnek ortam dosyası
└── requirements.txt   # İsteğe bağlı paket listesi (script standart kütüphaneyle çalışır)
```

### Kurulum ve Çalıştırma
1. `.env.example` dosyasını `.env` olarak kopyalayın ve Google AI Studio'dan aldığınız `GEMINI_API_KEY` değerini girin:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Tüm promptları gerçek Gemini API üzerinde çalıştırıp `sonuclar.csv` tablosunu güncelleyin:
   ```powershell
   python test_prompts.py
   ```
3. *(İsteğe Bağlı - Temperature Deneyi)* Belirli bir promptu yüksek `temperature` ile 2 kez çalıştırıp cevapların değişip değişmediğini gözlemleyin:
   ```powershell
   python test_prompts.py --prompt p1_kisa --temperature 0.9 --repeat 2
   ```

---

## 3. Kontrollü Prompt Tasarımı ve Canlı Ölçüm Özeti (`gemini-3.5-flash-lite`)

Her adımda yalnızca **tek bir mühendislik iyileştirmesi** eklenerek `temperature=0.0` ile elde edilen gerçek API sonuçları:

| Prompt Kodu | Strateji | Önceki Adıma Göre Tek Değişiklik | Doğru Tahmin | Temiz Çıktı Formatı |
| :--- | :--- | :--- | :---: | :---: |
| `p1_kisa` | 1. Kısa (Zero-shot) | Başlangıç: Yalnızca görev ve 4 etiket adı | **4 / 10** | **0 / 10** |
| `p2_ayrintili` | 2. Ayrıntılı | `+` Kategori tanımları ve sınır kuralları eklendi | **8 / 10** | **1 / 10** |
| `p3_few_shot` | 3. Örnekli (Few-shot) | `+` Her kategori için nüanslı 4 örnek eklendi | **10 / 10** | **8 / 10** |
| `p4_formatli` | 4. Çıktı Formatlı | `+` Katı JSON (`{"kategori": "..."}`) kısıtı eklendi | **10 / 10** | **10 / 10** |

---

## 4. Neden Böyle Oldu? (5 Cümlelik Sonuç Değerlendirmesi)

1. Kısa zero-shot prompt (`p1_kisa`) yalnızca kategori adlarını verdiği için model sınır durumlarında kararsız kalarak *"ACIL (veya SIKAYET)"* ya da *"ACIL veya BILGI"* şeklinde iki etiketi birden yazmış ve otomatik değerlendirmede `4/10` başarıda kalmıştır.
2. İkinci aşamada (`p2_ayrintili`) kategori sınırlarının tanımlanması kararsızlığı büyük ölçüde çözerek doğruluğu `8/10`'a çıkarmış, ancak çıktı kısıtı olmadığı için modelin uzun gerekçe paragraflarında *"ACIL değil, SIKAYET değil, BILGI"* diyerek diğer etiket adlarını da geçirmesi iki örnekte otomatik ayrıştırıcıyı yanıltmıştır.
3. Üçüncü aşamada (`p3_few_shot`) eklenen dört somut örnek, hem kuralların sınır durumlarında nasıl uygulanacağını hem de kısa yanıt kalıbını (`Kategori: <ETIKET>`) modele doğrudan öğreterek sınıflandırma doğruluğunu `10/10`'a taşımıştır.
4. Buna rağmen kesin bir format yasağı bulunmadığında model, few-shot örneklerine rağmen iki mesajda (veri sızıntısı ve destek kaydı sorgusu) fazladan gerekçe veya e-posta tekrarı ekleyerek `8/10` temiz formatta kalmıştır.
5. Dördüncü aşamada (`p4_formatli`) eklenen katı JSON şeması kuralı gereksiz açıklama metinlerini tamamen kesmiş ve hem içerik doğruluğunda hem de makine tarafından doğrudan okunabilirlikte `10/10` tam uyum sağlamıştır.

---

## 5. Sohbet Soruları (Proje Sonu Değerlendirme)

### 1) Few-shot örnekler neden bazen sonucu iyileştirir?
Sözel kurallar insanlara net görünse de dil modelleri için sınır durumlarında (örneğin ironi, örtük aciliyet veya çift duygu içeren cümlelerde) yoruma açık kalabilir ve model kararını açıklamak için gereksiz paragraflar üretebilir. Few-shot örnekler modele hem karar sınırlarını hem de beklenen çıktı uzunluğunu/kalıbını somut örüntüler (in-context learning) üzerinden göstererek belirsizliği ortadan kaldırır.

### 2) Neden aynı anda tek değişiklik yapıyoruz?
Aynı anda hem kategori tanımlarını hem few-shot örnekleri hem de JSON şemasını eklersek doğruluk arttığında bu etkinin hangi değişiklikten kaynaklandığını bilemeyiz (kontrollü deney / ablasyon prensibi). Örneğin bu deneyde tek tek ilerlediğimiz için; kategori tanımlarının kararsızlığı çözdüğünü (`4/10 -> 8/10`), few-shot örneklerin gereksiz gerekçe kalabalığını azalttığını (`8/10 -> 10/10`), JSON kuralının ise format güvenilirliğini `%100`'e tamamladığını (`8/10 -> 10/10` temiz format) ayrı ayrı kanıtlayabildik.

### 3) 10 örnek bir sonuç için yeterli mi, neden?
10 örnek hızlı prototipleme, bariz prompt zaaflarını görme ve boru hattını (pipeline) doğrulama için iyi bir başlangıçtır ancak istatistiksel olarak güvenilir bir genelleme yapmak için **yeterli değildir**. Tek bir örneğin `%10` puan farkı yarattığı bu ölçekte örneklem yanlılığı yüksektir; gerçek üretim ortamlarında farklı yazım tarzlarını, yazım hatalarını ve nadir sınır durumlarını kapsayan en az 50–200+ örneklik dengeli test setleri kullanılmalıdır.
