# Sayısal Tasarım / Verilog Lab Öncesi: Ardışıl Devreler ve Zamanlama

## 1. Özün Özü (2-3 Cümle)
Bu ders, çıkışın hem anlık girişe hem de geçmiş duruma (bellek) bağlı olduğu ardışıl (sequential) devrelerin temellerini, Latch ve Flip-Flop farklarını ele almaktadır. Verilog tasarımında doğru atama operatörlerinin (`=` ve `<=`) seçimi ve zamanlama kısıtları, donanımın kararlı çalışması için kritik önem taşır.

## 2. Temel Kavramlar ve Tanımlar
- **Kombinasyonel Devre:** Çıkışın sadece o anki girişe bağlı olduğu devrelerdir (Örn: mux, decoder, adder).
- **Ardışıl Devre (Sequential):** Çıkışın hem şu anki girişe hem de geçmiş duruma (state / bellek) bağlı olduğu devrelerdir.
- **Latch:** Seviye tetiklemeli (level-sensitive) devre elemanıdır. `enable=1` olduğu sürece giriş değişirse çıkış hemen etkilenir (transparent).
- **Flip-Flop (FF):** Kenar tetiklemeli (edge-triggered) devre elemanıdır. Sadece saat sinyalinin yükselen (`posedge clk`) veya düşen (`negedge clk`) kenarında girişi örnekler.
- **Setup Time ($t_{su}$):** Clock kenarı gelmeden *önce* verinin (D girişinin) en az ne kadar süre sabit kalması gerektiği.
- **Hold Time ($t_h$):** Clock kenarı geldikten *sonra* verinin en az ne kadar süre sabit kalması gerektiği.
- **Clock-to-Q Gecikmesi ($t_{cq}$):** Clock kenarından sonra çıkışın Q'ya yansıma süresi.
- **Metastability:** Setup veya Hold ihlali (timing violation) durumunda FF çıkışının 0 ile 1 arasında kararsız bir gerilimde asılı kalması durumu.
- **2-FF Synchronizer:** Asenkron dış sinyalleri içeri alırken metastability'yi azaltmak için kullanılan 2 aşamalı Flip-Flop yapısı.

## 3. Teknik Detaylar, Formüller ve Karşılaştırmalar

### Latch ve Flip-Flop Karşılaştırması
| Özellik | Latch | Flip-Flop (FF) |
| :--- | :--- | :--- |
| **Tetikleme Tipi** | Seviye tetiklemeli (Level-sensitive) | Kenar tetiklemeli (Edge-triggered) |
| **Çalışma Prensibi** | `enable=1` iken şeffaftır (transparent), giriş değişirse çıkış etkilenir. | Sadece `posedge clk` veya `negedge clk` anında girişi örnekler. |
| **Gürültü Durumu** | Gürültüye / glitch'e açıktır. | Kenar tetiklemeli olduğu için gürültüye karşı daha güvenlidir. |
| **FPGA / Sentez** | FPGA tasarımında istenmez (istenmeyenler hariç). | Tasarımlarda tercih edilir. |

### Verilog Atama Kuralları
- **Kombinasyonel Mantık:** `always @(*)` içinde **BLOCKING (`=`)** kullanılır.
- **Ardışıl Mantık (Register / FF):** `always @(posedge clk)` içinde **NON-BLOCKING (`<=`)** kullanılır.
- *Kural:* İkisi aynı always bloğunda karıştırılmamalıdır, aksi takdirde simülasyon ile FPGA üzerindeki donanım farklı çalışır (**race condition**).

### Zamanlama Formülü
- **Maksimum Saat Periyodu Hesabı:** $T_{clk} \ge t_{cq} + t_{comb\_max} + t_{su}$

## 4. Hocanın Vurguladığı / Sınav Tuzakları
- Latch vs Flip-Flop farkı sınavda çok sorulur.
- Latch gürültüye/glitch'e açık olduğu için FPGA tasarımında **istenmez**.
- Verilog'da kombinasyonel `always @(*)` bloğunda `if` yazıp `else` unutulursa veya `case` içinde `default` konulmazsa sentezleyici istemeden **inferred latch** üretir. Hoca labda latch üreten koddan **20 puan kıracağını** belirtti.
- Blocking (`=`) ve non-blocking (`<=`) atamalar aynı always bloğunda **asla karıştırılmamalıdır** (race condition yaratır).

## 5. Kendini Sına (3 Tekrar Sorusu ve Kısa Cevabı)
1. **Soru:** Latch elemanları neden FPGA tasarımında istenmez ve Verilog'da istem dışı latch oluşmasına ne sebep olur?  
   *Cevap:* Gürültüye/glitch'e açık oldukları için istenmezler. Verilog'da `always @(*)` bloğunda `if` kullanılıp `else` unutulduğunda veya `case` içinde `default` konulmadığında sentezleyici istem dışı (inferred) latch üretir.

2. **Soru:** Kombinasyonel ve ardışıl mantık bloklarında hangi Verilog atama operatörleri kullanılmalıdır?  
   *Cevap:* Kombinasyonel mantıkta blocking (`=`), ardışıl mantıkta (register/FF) non-blocking (`<=`) kullanılmalıdır.

3. **Soru:** Setup time ($t_{su}$) ve Hold time ($t_h$) ihlal edilirse devrede hangi durum ortaya çıkar ve bu durumun çözümü nedir?  
   *Cevap:* Setup veya Hold ihlali (timing violation) durumunda FF çıkışı 0 ile 1 arasında kararsız bir gerilimde asılı kalır; buna **metastability** denir. Çözüm olarak asenkron dış sinyalleri içeri alırken 2 aşamalı FF (2-FF synchronizer) kullanılır.
