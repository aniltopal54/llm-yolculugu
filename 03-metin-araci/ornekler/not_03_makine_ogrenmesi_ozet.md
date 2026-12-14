# Makine Öğrenmesine Giriş - Ders 5: Overfitting, Bias-Variance Dengesi ve Regularization

## 1. Özün Özü (2-3 Cümle)
Bu ders, makine öğrenmesi modellerinin eğitim verisini ezberlemesi (overfitting) veya yetersiz kalması (underfitting) problemlerini incelemektedir. Bias-variance dengesini kurarak ve regularization teknikleri uygulayarak model genelleme yeteneğinin nasıl artırılacağı ele alınmıştır.

## 2. Temel Kavramlar ve Tanımlar
- **Overfitting (Aşırı Öğrenme):** Modelin eğitim verisini anlamak yerine ezberlemesi. Eğitim hatası düşükken test/validation hatasının yüksek olmasıyla anlaşılır (örn. train loss %1, test/val loss %28).
- **Underfitting (Eksik Öğrenme):** Modelin çok basit kalması (örn. doğrusal olmayan veriye düz çizgi uydurmak); hem eğitim hem test hatasının yüksek olması.
- **Yüksek Bias (Yanlılık):** Modelin varsayımlarının fazla katı/basit olması (Underfitting'e yol açar).
- **Yüksek Variance (Varyans):** Modelin eğitim setindeki en ufak gürültüye bile aşırı duyarlı olması (Overfitting'e yol açar).
- **Irreducible Error (İndirgenemez Gürültü):** Modelden bağımsız, toplam hatayı oluşturan temel gürültü bileşeni.
- **Regularization (Düzenlileştirme):** Kayıp fonksiyonuna (Loss) ağırlıkların büyüklüğünü cezalandıran bir terim eklenerek overfitting'in önlenmesi yöntemi.
- **Data Leakage (Veri Sızıntısı):** Hiperparametre seçerken test setine dokunulması durumunda oluşan hata.

## 3. Teknik Detaylar, Formüller ve Karşılaştırmalar
* **Toplam Beklenen Hata Formülü:** 
  $$\text{Bias}^2 + \text{Variance} + \text{Irreducible Error}$$

* **Overfitting'i Önleme Yöntemleri:**
  1. Daha fazla ve çeşitli eğitim verisi toplamak ((notta detay belirtilmemiş)).
  2. Regularization (λ hiperparametresi ceza şiddetini belirler).
  3. Cross-Validation (k-Katlı Çapraz Doğrulama): Veri k=5 veya k=10 parçaya bölünür; her seferinde 1 parça doğrulama, k-1 parça eğitim için kullanılır ve ortalaması alınır. Küçük veri setlerinde tek train/val ayrımına güvenmemek için şarttır.
  4. Early Stopping 
  5. Dropout (Derin öğrenmede rastgele nöron kapatma, örn. p=0.5).

| Özellik / Parametre | L1 Regularization (Lasso) | L2 Regularization (Ridge) |
| :--- | :--- | :--- |
| **Ceza Terimi (Formül)** | $\lambda * \Sigma|w_i|$ | $\lambda * \Sigma(w_i^2)$ |
| **Ağırlıklara Etkisi** | Bazı ağırlıkları **tamamen sıfır** yapar | Sıfıra çok yaklaştırır ama tam sıfırlamaz |
| **Özellik Seçimi** | Otomatik özellik seçimi (feature selection) için süperdir | Büyük ağırlıkları karesiyle orantılı sert cezalandırır |
| **Model Tipi** | Seyrek (sparse) model üretir | (notta detay belirtilmemiş) |

## 4. Hocanın Vurguladığı / Sınav Tuzakları
- Daha fazla özellik (feature) veya polinom derecesi eklemek bias'ı düşürür ama variance'ı artırır!
- **λ (Lambda) Sınav Sorusu Adayı:** λ çok büyük seçilirse ağırlıklar aşırı küçülür ve model underfitting'e düşer.
- Test setine hiperparametre seçerken **ASLA** dokunulmaz (data leakage / veri sızıntısı olur!).

## 5. Kendini Sına (3 Tekrar Sorusu ve Kısa Cevabı)
1. **Soru:** Eğitim hatası %1 iken test/validation hatasının %28 çıkması hangi probleme işaret eder?  
   *Cevap:* Overfitting (Aşırı öğrenme).

2. **Soru:** L1 (Lasso) Regularization ağırlıklar üzerinde nasıl bir etki yaratır ve hangi amaçla kullanılır?  
   *Cevap:* Bazı ağırlıkları tamamen sıfır yaparak seyrek (sparse) model üretir ve otomatik özellik seçimi (feature selection) için kullanılır.

3. **Soru:** λ (lambda) hiperparametresi çok büyük seçilirse model hangi duruma düşer?  
   *Cevap:* Ağırlıklar aşırı küçülür ve model underfitting'e (eksik öğrenme) düşer.
