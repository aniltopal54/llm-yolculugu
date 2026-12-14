# Ders Notu Özetleyici ve Yapılandırıcı (CLI)

Dağınık düz metin ders notlarını yapılandırılmış, taranabilir Markdown çalışma kağıtlarına dönüştüren komut satırı (CLI) aracı.

## 1. Kullanıcı ve Amaç Tanımı

> **"Bu araç, üniversite öğrencileri için ders sırasında tutulmuş dağınık ve uzun ders notlarını sınav öncesi hızlı tekrar edilebilir, yapılandırılmış bir çalışma özetine dönüştürür."**

- **Kim kullanacak?** Ders esnasında hızlı, kısaltmalı ve dağınık düz metin (`.txt` / `.md`) not alan üniversite öğrencileri.
- **Ne girecek?** UTF-8 kodlamalı ham ders notu dosyası (ör. `ornekler/not_01_isletim_sistemleri.txt`).
- **Ne çıkacak?** Sabit 5 bölümlü (`Özün Özü`, `Temel Kavramlar`, `Teknik Detaylar / Tablolar / Formüller`, `Hocanın Vurguladığı Sınav Tuzakları`, `Kendini Sına: 3 Tekrar Sorusu ve Cevabı`) temiz bir Markdown çalışma kağıdı (`*_ozet.md`).

---

## 2. Klasör Yapısı

```text
03-metin-araci/
├── arac.py                 # argparse tabanlı ana CLI aracı (UTF-8, boş dosya koruması, uzun metin parçalama)
├── prompts.py              # 5 gerçek test boyunca adım adım iyileştirilen prompt sürümleri (v1 -> v5)
├── .env.example            # Gemini API anahtarı şablonu
├── requirements.txt        # Bağımlılık bilgisi (standart kütüphane ile ek paketsiz çalışır)
├── README.md               # Kullanım rehberi, örnek çıktılar, temperature deneyi ve teknik notlar
└── ornekler/               # 5 gerçek ders notu girdisi, üretilen özetler ve deney çıktıları
    ├── not_01_isletim_sistemleri.txt
    ├── not_01_isletim_sistemleri_ozet.md
    ├── not_02_sayisal_tasarim_verilog.txt
    ├── not_02_sayisal_tasarim_verilog_ozet.md
    ├── not_03_makine_ogrenmesi.txt
    ├── not_03_makine_ogrenmesi_ozet.md
    ├── not_04_veritabani_indeks_acid.txt
    ├── not_04_veritabani_indeks_acid_ozet.md
    ├── not_05_uzun_bilgisayar_aglari.txt
    ├── not_05_uzun_bilgisayar_aglari_ozet.md
    ├── bos_not.txt         # Boş girdi kenar durumu (edge case) test dosyası
    └── temp_deneyi/        # Aynı girdi için temperature 0.0, 0.5 ve 1.0 karşılaştırma çıktıları
        ├── temp_0_0_ozet.md
        ├── temp_0_5_ozet.md
        └── temp_1_0_ozet.md
```

---

## 3. Nasıl Kullanılır?

### Kurulum

Araç Python standart kütüphanesi (`argparse`, `pathlib`, `urllib`) ile sıfır dış bağımlılıkla doğrudan çalışır:

```powershell
cd 03-metin-araci
Copy-Item .env.example .env
# .env dosyasına Google AI Studio'dan aldığınız GEMINI_API_KEY değerini yazın
```

### Temel Komut Satırı Kullanımı

```powershell
# 1) Varsayılan kullanım (temperature=0.0, prompt=v5 -> aynı klasöre <dosya>_ozet.md yazar)
python arac.py ornekler/not_01_isletim_sistemleri.txt

# 2) Özel çıktı dosyası ve farklı temperature değeri belirleme
python arac.py ornekler/not_02_sayisal_tasarim_verilog.txt -o ornekler/ozel_cikti.md -t 0.5

# 3) Özeti hem dosyaya kaydetme hem de terminale yazdırma
python arac.py ornekler/not_03_makine_ogrenmesi.txt --ekrana-yaz

# 4) Çok uzun ders notlarını özel parça sınırı ile bölerek (Map-Reduce) özetleme
python arac.py ornekler/not_05_uzun_bilgisayar_aglari.txt --max-karakter 3000

# 5) Boş dosya kenar durumunu (edge case) test etme
python arac.py ornekler/bos_not.txt
```

---

## 4. Örnek Çıktılar (Canlı `gemini-3.5-flash-lite` Çıktıları)

### Örnek Çıktı 1: İşletim Sistemleri — Deadlock Ders Notu (`not_01_isletim_sistemleri.txt` -> `not_01_isletim_sistemleri_ozet.md`)

**Komut:**
```powershell
python arac.py ornekler/not_01_isletim_sistemleri.txt
```

**Girdi Özeti (Dağınık Öğrenci Notu - 362 kelime):**
> *"geçen hafta mutex ve semaphore konuşmuştuk, bugün kilitlenme yani deadlock konusuna girdik... Deadlock oluşması için 4 şartın AYNI ANDA sağlanması lazımmış (Coffman koşulları dedi hoca, sınavda 4'ünü de saymanızı isterim biri bile eksikse deadlock olmaz dedi!!)... RAG'da eğer her kaynak tipinden tek örnek varsa döngü olması = kesin deadlock! AMA çoklu örnek varsa döngü olması deadlock için gerekli ama yeterli değil!! (hoca burayı yıldızladı vizede doğru-yanlış sorusu olarak tuzak kurarmış)..."*

**Üretilen Çıktı (`ornekler/not_01_isletim_sistemleri_ozet.md`):**
```markdown
# İşletim Sistemleri - Deadlock (Kilitlenme) ve Senkronizasyon

## 1. Özün Özü (2-3 Cümle)
İki veya daha fazla process'in birbirlerinin elindeki kaynakları beklemesi ve hiçbir biçimde bırakamaması sonucu sistemin donup kalması durumu **Deadlock (Kilitlenme)** olarak adlandırılır. Bu ders, deadlock'un ortaya çıkması için gereken 4 zorunlu şartı ve bu durumla başa çıkmak için kullanılan stratejileri ele almaktadır.

## 2. Temel Kavramlar ve Tanımlar
- **Deadlock (Kilitlenme):** İki veya daha fazla process'in birbirinin elindeki kaynağı bekleyip hiçbiri bırakamaması ve sistemin donması durumu.
- **Mutual Exclusion (Karşılıklı Dışlama):** Kaynağın aynı anda yalnızca tek bir process tarafından kullanılabilmesi (salt okunur dosyalar hariç).
- **Hold and Wait (Tut ve Bekle):** Process'in elinde en az bir kaynak tutarken, başka bir process'in elindeki kaynağı istemesi.
- **No Preemption (Zorla Geri Alamama):** Kaynağın, onu tutan process kendi rızasıyla bırakmadan işletim sistemi tarafından zorla alınamaması.
- **Circular Wait (Döngüsel Bekleme):** Process'lerin halka şeklinde birbirlerinin kaynaklarını beklemesi (Örn: P0 -> P1'i, P1 -> P2'yi, P2 -> P0'ı bekler).
- **Banker's Algorithm (Bankacı Algoritması):** Dijkstra tarafından geliştirilen, kaynak vermeden önce sistemin "Safe State" (güvenli durum) içinde kalıp kalmayacağını kontrol eden kaçınma yöntemi.

## 3. Teknik Detaylar, Formüller ve Karşılaştırmalar
| Örnek Tipi | Şart | Sonuç |
| :--- | :--- | :--- |
| **Tek Örnek (Single Instance)** | Grafikte döngü olması | Kesin Deadlock |
| **Çoklu Örnek (Multiple Instance)** | Grafikte döngü olması | Deadlock için gerekli ama yeterli değil |

## 4. Hocanın Vurguladığı / Sınav Tuzakları
- **Coffman Koşulları:** Sınavda 4'ünün de eksiksiz sayılması istenir; biri bile eksikse deadlock oluşmaz!
- **RAG Döngü Tuzakları (Hocanın Yıldızladığı Yer):** Çoklu örnek (multiple instance) durumunda döngü olması deadlock için *gerekli ama yeterli değildir*. Hoca bunu vizede doğru-yanlış sorusu olarak tuzak kurmaktadır.
- **Recovery Aşamasındaki Risk:** Starvation (açlık) riskine dikkat edilmelidir; hep aynı process kurban seçilmemelidir.

## 5. Kendini Sına (3 Tekrar Sorusu ve Kısa Cevabı)
1. **Soru:** Deadlock oluşması için Coffman koşullarının kaç tanesinin aynı anda sağlanması gerekir ve bunlar nelerdir?  
   *Cevap:* 4'ünün de aynı anda sağlanması gerekir: Mutual Exclusion, Hold and Wait, No Preemption ve Circular Wait.
2. **Soru:** RAG üzerinde tek örnek durumunda döngü olması ne anlama gelir? Çoklu örnekte durum nedir?  
   *Cevap:* Tek örnekte döngü kesin deadlock demektir; çoklu örnekte ise gerekli ama yeterli değildir.
3. **Soru:** Banker's Algorithm hangi amaçla kullanılır ve en büyük dezavantajı nedir?  
   *Cevap:* Safe State kontrolüyle Deadlock Avoidance için kullanılır; her process'in baştan maksimum kaynak ihtiyacını bilmeyi gerektirmesi pratikte zordur.
```

---

### Örnek Çıktı 2: Sayısal Tasarım / Verilog — Ardışıl Devreler (`not_02_sayisal_tasarim_verilog.txt` -> `not_02_sayisal_tasarim_verilog_ozet.md`)

**Komut:**
```powershell
python arac.py ornekler/not_02_sayisal_tasarim_verilog.txt
```

**Üretilen Çıktıdan Kesit (`ornekler/not_02_sayisal_tasarim_verilog_ozet.md`):**
```markdown
# Sayısal Tasarım / Verilog Lab: Ardışıl Devreler ve Zamanlama

## 1. Özün Özü (2-3 Cümle)
Bu ders, çıkışın hem anlık girişe hem de geçmiş duruma (bellek) bağlı olduğu ardışıl (sequential) devreleri ve Verilog tasarım kurallarını inceler. Tasarımda zamanlama kısıtları, metastability önlemleri ve Latch ile Flip-Flop arasındaki kritik farklar ele alınmaktadır.

## 3. Teknik Detaylar, Formüller ve Karşılaştırmalar
### Latch vs. Flip-Flop Karşılaştırma Tablosu
| Özellik | Latch | Flip-Flop (FF) |
| :--- | :--- | :--- |
| **Tetikleme Tipi** | Seviye tetiklemeli (level-sensitive) | Kenar tetiklemeli (edge-triggered) |
| **Çalışma Prensibi** | Enable=1 süresince şeffaftır (transparent), giriş değiştikçe çıkış etkilenir | Saat sinyalinin kenarında (`posedge` / `negedge`) girişi örnekler |
| **FPGA / Gürültü Durumu** | Gürültüye/glitch'e açıktır, FPGA tasarımında istenmez | Kararlıdır, FPGA tasarımlarında tercih edilir |

### Zamanlama Kısıtları (Timing Constraints) ve Formüller
- **Setup Time ($t_{su}$):** Clock kenarından ÖNCE verinin (D girişinin) en az sabit kalması gereken süre.
- **Hold Time ($t_h$):** Clock kenarından SONRA verinin en az sabit kalması gereken süre.
- **Maksimum Saat Periyodu Hesabı:** $T_{clk} \ge t_{cq} + t_{comb\_max} + t_{su}$

## 4. Hocanın Vurguladığı / Sınav Tuzakları
- Verilog'da combinational `always @(*)` bloğunda `if` yazıp `else` unutulursa veya `case` içinde `default` konulmazsa sentezleyici istemeden **inferred latch** üretir. Hoca labda latch üreten koddan **20 puan kıracağını** belirtti.
- Blocking (`=`) ve non-blocking (`<=`) atamalar aynı always bloğunda karıştırılırsa race condition oluşur.
```
*(5 ders notunun tam girdi ve çıktılarının tamamı `ornekler/` klasöründe yer almaktadır.)*

---

## 5. Beş Gerçek Metin Üzerinde Adım Adım Prompt İyileştirme Günlüğü

Araç 5 farklı mühendislik ders notuyla test edilmiş ve her çıktı incelendikten sonra `prompts.py` içinde tek bir hedefli iyileştirme yapılmıştır:

| Sürüm | Test Edilen Metin | Çıktıda Gözlenen Eksiklik | Eklenen Prompt İyileştirmesi |
| :---: | :--- | :--- | :--- |
| `v1` | `not_01_isletim_sistemleri.txt` | Başta *"İşletim Sistemleri notları maddeler halinde özetlenmiştir:"* gibi sohbet cümlesi yazdı; rastgele emojiler ve her çalışmada değişen başlık yapısı kullandı. | `v2`: Sabit Markdown bölüm şablonu ve akademik özetleyici rolü eklendi. |
| `v2` | `not_02_sayisal_tasarim_verilog.txt` | Sohbet girişi azaldı ancak model İngilizce/Türkçe teknik terimleri fazlaca sadeleştirme veya dışarıdan genel ansiklopedik bilgi katma eğilimi gösterdi. | `v3`: Yalnızca kaynağa sadık kalma yasağı, kısaltma/terim koruma kuralı ve doğrudan `#` başlığıyla başlama kısıtı eklendi. |
| `v3` | `not_03_makine_ogrenmesi.txt` | `L1` vs `L2` ceza formülleri düz metin içinde sıkıştı; karşılaştırmalı kavramlar ilk bakışta taranabilir değildi. | `v4`: Formül/kod/sayısal eşik koruma kuralı ve karşılaştırmalar için otomatik Markdown tablosu kuralı eklendi. |
| `v4` | `not_04_veritabani_indeks_acid.txt` | Tablolar (`B+ Tree` vs `Hash`) çok net oluştu; fakat öğrencinin sınava çalışırken kendini aktif test edebileceği soru-cevap bölümü ve eksik bilgi işareti yoktu. | `v5`: `(notta detay belirtilmemiş)` halüsinasyon kilidi ve 5. bölüm olarak **"Kendini Sına (3 Tekrar Sorusu ve Kısa Cevabı)"** eklendi. |
| `v5` | `not_05_uzun_bilgisayar_aglari.txt` | 5852 karakterlik uzun ağlar notu `4000` karakter sınırını aştığı için 2 parçaya bölündü; parça özetleme ve birleştirme promptları `v5` şablonuyla hizalanarak tek parça kalitesinde çıktı alındı. | Uzun metinler için `PARCA_OZET_PROMPTU` ve `BIRLESTIRME_PROMPTU` `v5` standardına sabitlendi. |

---

## 6. Temperature Deneyi (`0.0`, `0.5`, `1.0`) ve Seçim Gerekçesi

Aynı ders notu (`not_02_sayisal_tasarim_verilog.txt`) `v5` promptu ile `0.0`, `0.5` ve `1.0` temperature değerlerinde çalıştırılmış ve çıktılar `ornekler/temp_deneyi/` altına kaydedilmiştir:

| Temperature | Çıktı Boyutu | Gözlem ve Uygun Kullanım Alanı |
| :---: | :---: | :--- |
| **`0.0` (Varsayılan)** | `3798` karakter | En özlü, tutarlı ve kaynağa birebir sadık çıktı. Tanımlar tekrar etmedi, formül ($T_{clk} \ge t_{cq} + t_{comb\_max} + t_{su}$) ve `20 puan` uyarısı hatasız aktarıldı. **Ders notu özetleme, teknik dokümantasyon ve veri çıkarımı için en uygun değer.** |
| **`0.5`** | `3965` karakter | Yapıyı korudu ancak cümleleri biraz daha açarak yeniden ifade etti. **E-posta düzeltme, blog yazısı düzenleme veya akıcı açıklama üretimi için dengeli.** |
| **`1.0`** | `4265` karakter | Kelime çeşitliliği arttı fakat gereksiz tekrarlar oluştu (`Setup/Hold` tanımları hem 2. hem 3. bölümde tekrarlandı) ve tabloda kaynak notta bulunmayan *"(istenmeyenler hariç)"* gibi muğlak parantez içi yorumlar belirdi. **Hikâye, beyin fırtınası ve yaratıcı yazım için uygun; teknik ders özetleri için riskli.** |

**Neden `temperature=0.0` seçildi?**
Bir öğrencinin sınav hazırlığında kullandığı özet aracında öncelik güzel edebî cümleler değil, hocanın derste verdiği formülün, sınır koşulunun ve teknik terimin hiç çarpıtılmadan aktarılmasıdır. Deneyimizde `temperature=1.0` değerine çıkıldığında modelin kaynakta olmayan parantez içi yorumlar eklediği ve metni gereksiz uzattığı görüldüğü için aracın varsayılan değeri **`0.0`** olarak belirlenmiştir.

---

## 7. Kenar Durumları (Edge Cases)

1. **UTF-8 Kodlama Güvencesi:** Türkçe karakterlerin (`ş, ğ, ı, İ, ö, ü, ç`) Windows veya Linux fark etmeksizin bozulmaması için tüm dosya okuma/yazma işlemleri açıkça `encoding="utf-8"` ile yapılır; UTF-8 olmayan ikili (binary) veya bozuk kodlamalı dosyalarda kullanıcıya anlaşılır Türkçe hata mesajı döner.
2. **Boş Girdi Koruması (`ornekler/bos_not.txt`):** Boş veya yalnızca boşluk/sekme içeren dosyalar modele gönderilirse LLM kendi kendine rastgele ders özeti uydurabilir. `arac.py`, `not ham_metin.strip()` kontrolüyle bunu yakalar, **hiç API çağrısı yapmadan** kullanıcıyı uyarır ve çıkış kodu `2` ile güvenli şekilde durur.
3. **Çok Uzun Metin Parçalama (`--max-karakter`):** `--max-karakter` (varsayılan `4000`) eşiğini aşan uzun ders notları (`not_05_uzun_bilgisayar_aglari.txt` — `5852` karakter) kelime ortasından kesilmek yerine önce paragraf, gerekirse cümle sınırlarından bölünür; her parça ayrı özetlendikten sonra tek bir bütünlüklü çalışma kağıdında birleştirilir.

---

## 8. Ne Öğrendim?

1. Bir LLM aracını kodlamaya başlamadan önce *"kim kullanacak, ne girecek ve ne çıkacak"* sorusunu tek cümleyle netleştirmenin, hem komut satırı argümanlarını hem de çıktı şablonunu gereksiz karmaşıklıktan kurtardığını öğrendim.
2. Python'da dosyaları `encoding="utf-8"` parametresiyle okuyup yazmanın Türkçe karakter kayıplarını önlediğini ve `argparse` ile kurulan sade bir CLI yapısının aracı tekrar tekrar test etmeyi çok hızlandırdığını deneyimledim.
3. Gerçek ders notları üzerinde her çıktıdan sonra promptu tek bir hedefle iyileştirmenin (`v1` -> `v5`), modelin sohbet kalabalığını kesip tablo, formül ve sınav sorularından oluşan güvenilir bir çalışma kağıdı üretmesini sağladığını gördüm.
4. Aynı ders notunu `0`, `0.5` ve `1.0` temperature değerleriyle denediğimde, yükselen temperature'ın yaratıcı yazım için kelime çeşitliliği sağlasa da teknik özetlemede tekrarları ve kaynakta olmayan muğlak yorumları artırdığını gözlemledim.
5. Boş dosyada API çağrısını engelleyen ön kontrol ve çok uzun metinleri paragraf sınırlarından bölüp birleştiren (Map-Reduce) parçalama mantığı eklemenin, basit bir betiği gerçek dünyada güvenle kullanılabilecek sağlam bir araca dönüştürdüğünü kavradım.

---

## 9. Teknik Tasarım Notları (SSS)

### 1) Dosyadan metin okuyup yeni dosyaya nasıl yazarsın?
Python'da `pathlib.Path` (veya `with open(..., encoding="utf-8")`) kullanarak kaynak dosyayı `metin = Path("girdi.txt").read_text(encoding="utf-8")` şeklinde okur, dönüştürülen metni ise `Path("cikti.md").write_text(ozet, encoding="utf-8")` ile yeni dosyaya yazarız. `encoding="utf-8"` parametresini açıkça belirtmek kritik önem taşır; aksi halde Windows gibi sistemlerde varsayılan yerel kodlama (`cp1254` / `cp1252`) devreye girerek `ş, ğ, ı, İ` gibi Türkçe karakterlerin bozulmasına veya `UnicodeDecodeError` hatasına yol açar.

### 2) Temperature yükselince ne değişir?
Model bir sonraki token'ı seçerken olası kelimelerin olasılık dağılımını kullanır; `temperature=0` iken her adımda en yüksek olasılıklı (en deterministik ve güvenli) token seçilirken, temperature yükseldikçe (`0.5` -> `1.0`) olasılık dağılımı düzleşir ve daha düşük olasılıklı kelimelerin seçilme şansı artar. Bunun sonucunda metin daha çeşitli ve yaratıcı hale gelir ancak teknik özetleme gibi olgusal görevlerde gereksiz uzama, tutarsızlık ve kaynakta bulunmayan ifadelerin (halüsinasyon) eklenme riski yükselir.

### 3) Araç boş dosyayla ne yapıyor?
Araç dosyayı okuduktan hemen sonra `if not ham_metin.strip():` kontrolüyle dosyanın tamamen boş olduğunu veya yalnızca boşluk/satır sonu karakterleri içerdiğini tespit eder. Gereksiz token maliyeti yaratmamak ve modelin boş şablona uydurma ders notu yazmasını (halüsinasyon) engellemek için **Gemini API çağrısı yapmaz**, standart hata akışına (`stderr`) açıklayıcı bir uyarı mesajı basar ve çıktı dosyası oluşturmadan `2` çıkış koduyla güvenli biçimde sonlanır.
