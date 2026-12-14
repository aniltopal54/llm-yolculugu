# İşletim Sistemleri - Deadlock (Kilitlenme) ve Senkronizasyon

## 1. Özün Özü (2-3 Cümle)
İki veya daha fazla process'in birbirlerinin elindeki kaynakları beklemesi ve hiçbiçimde bırakamaması sonucu sistemin donup kalması durumu **Deadlock (Kilitlenme)** olarak adlandırılır. Bu ders, deadlock'un ortaya çıkması için gereken 4 zorunlu şartı ve bu durumla başa çıkmak için kullanılan stratejileri ele almaktadır.

## 2. Temel Kavramlar ve Tanımlar
- **Deadlock (Kilitlenme):** İki veya daha fazla process'in birbirinin elindeki kaynağı bekleyip hiçbiri bırakamaması ve sistemin donması durumu.
- **Mutual Exclusion (Karşılıklı Dışlama):** Kaynağın aynı anda yalnızca tek bir process tarafından kullanılabilmesi (salt okunur dosyalar hariç).
- **Hold and Wait (Tut ve Bekle):** Process'in elinde en az bir kaynak tutarken, başka bir process'in elindeki kaynağı istemesi.
- **No Preemption (Zorla Geri Alamama):** Kaynağın, onu tutan process kendi rızasıyla bırakmadan işletim sistemi tarafından zorla alınamaması.
- **Circular Wait (Döngüsel Bekleme):** Process'lerin halka şeklinde birbirlerinin kaynaklarını beklemesi (Örn: P0 -> P1'i, P1 -> P2'yi, P2 -> P0'ı bekler).
- **Resource Allocation Graph - RAG (Kaynak Tahsis Grafiği):** Kaynak ve process'ler arasındaki ilişkileri gösteren grafik.
- **Ostrich Algorithm (Devekuşu Algoritması):** Deadlock'u görmezden gelme stratejisi.
- **Banker's Algorithm (Bankacı Algoritması):** Dijkstra tarafından geliştirilen, kaynak vermeden önce sistemin "Safe State" (güvenli durum) içinde kalıp kalmayacağını kontrol eden kaçınma yöntemi.
- **Starvation (Açlık):** Recovery (kurtarma) aşamasında sürekli aynı process'in kurban seçilmesi riski.

## 3. Teknik Detaylar, Formüller ve Karşılaştırmalar

### Coffman Koşulları (Deadlock'un 4 Şartı - *Aynı anda sağlanmalıdır*)
1. Mutual Exclusion
2. Hold and Wait
3. No Preemption
4. Circular Wait

### RAG (Kaynak Tahsis Grafiği) Kuralları
| Örnek Tipi | Şart | Sonuç |
| :--- | :--- | :--- |
| **Tek Örnek (Single Instance)** | Grafikte döngü olması | Kesin Deadlock |
| **Çoklu Örnek (Multiple Instance)** | Grafikte döngü olması | Deadlock için gerekli ama yeterli değil |

### Deadlock ile Başa Çıkma Yöntemleri
- **Ostrich Algorithm:** Windows ve Linux son kullanıcı sistemlerinde performans kaybını önlemek için kullanılır.
- **Deadlock Prevention (Önleme):** 4 Coffman şartından en az birini yapısal olarak imkansız kılmak.
  - *En pratik yöntem:* Circular Wait'i kırmak (Tüm kaynaklara global numara verilir, process'ler kaynakları yalnızca artan sırada isteyebilir).
- **Deadlock Avoidance (Kaçınma):** Banker's Algorithm kullanılır. 
  - *Dezavantajı:* Her process'in baştan maksimum kaç kaynak isteyeceğinin bilinmesi gerekir (pratikte çok zordur).
- **Detection & Recovery:** Deadlock'a izin verilir, periyodik kontrol yapılır. Yakalandığında process öldürülür (kill) veya kaynak geri alınır (rollback).

## 4. Hocanın Vurguladığı / Sınav Tuzakları
- **Coffman Koşulları:** Sınavda 4'ünün de eksiksiz sayılması istenir; biri bile eksikse deadlock oluşmaz!
- **RAG Döngü Tuzakları (Hocanın Yıldızladığı Yer):** Çoklu örnek (multiple instance) durumunda döngü olması deadlock için *gerekli ama yeterli değildir*. Hoca bunu vizede doğru-yanlış sorusu olarak tuzak kurmaktadır.
- **Recovery Aşamasındaki Risk:** Starvation (açlık) riskine dikkat edilmelidir; hep aynı process kurban seçilmemelidir.

## 5. Kendini Sına (3 Tekrar Sorusu ve Kısa Cevabı)
1. **Soru:** Deadlock oluşması için Coffman koşullarının kaç tanesinin aynı anda sağlanması gerekir ve bunlar nelerdir?  
   *Cevap:* 4'ünün de aynı anda sağlanması gerekir. Bunlar: Mutual Exclusion, Hold and Wait, No Preemption ve Circular Wait'tir.

2. **Soru:** RAG üzerinde tek örnek (single instance) durumunda döngü olması ne anlama gelir? Çoklu örnekte durum nedir?  
   *Cevap:* Tek örnekte döngü olması kesin deadlock demektir. Çoklu örnekte ise döngü olması deadlock için gerekli ama yeterli değildir.

3. **Soru:** Banker's Algorithm (Bankacı Algoritması) hangi amaçla kullanılır ve en büyük dezavantajı nedir?  
   *Cevap:* Sistem kaynak vermeden önce "Safe State" (güvenli durum) içinde kalıp kalmayacağını kontrol etmek (Deadlock Avoidance) için kullanılır. Dezavantajı, her process'in baştan maksimum kaç kaynak isteyeceğinin bilinmesi gerekliliğidir ve bu pratikte çok zordur.
