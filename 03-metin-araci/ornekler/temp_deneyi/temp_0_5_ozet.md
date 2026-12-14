# Sayısal Tasarım / Verilog Lab: Ardışıl Devreler ve Zamanlama

## 1. Özün Özü (2-3 Cümle)
Bu derste, çıkışın yalnızca anlık girişlere değil geçmiş duruma (belleğe) da bağlı olduğu ardışıl (sequential) devreler, Latch ve Flip-Flop yapıları incelenmiştir. Ayrıca Verilog'da doğru atama operatörleri seçimi ve devre kararlılığını etkileyen zamanlama kısıtları ile metastability problemleri ele alınmıştır.

## 2. Temel Kavramlar ve Tanımlar
- **Kombinasyonel Devre:** Çıkışın yalnızca o anki girişe bağlı olduğu devre tipi (Örn: mux, decoder, adder).
- **Ardışıl (Sequential) Devre:** Çıkışın hem şu anki girişe hem de geçmiş duruma (state / bellek) bağlı olduğu devre tipi.
- **Latch:** Seviye tetiklemeli (level-sensitive) bellek elemanı; enable=1 iken şeffaftır (transparent) ve gürültüye/glitch'e açıktır.
- **Flip-Flop (FF):** Kenar tetiklemeli (edge-triggered) bellek elemanı; sadece saat sinyalinin kenarlarında (`posedge clk` veya `negedge clk`) girişi örnekler.
- **Metastability:** Setup veya Hold ihlali (timing violation) durumunda FF çıkışının 0 ile 1 arasında kararsız bir gerilimde asılı kalması durumu.
- **2-FF Synchronizer:** Asenkron dış sinyalleri içeri alırken metastability'yi azaltmak için kullanılan 2 aşamalı Flip-Flop yapısı.

## 3. Teknik Detaylar, Formüller ve Karşılaştırmalar

### Latch ve Flip-Flop Karşılaştırması
| Özellik | Latch | Flip-Flop (FF) |
| :--- | :--- | :--- |
| **Tetikleme Tipi** | Seviye tetiklemeli (level-sensitive) | Kenar tetiklemeli (edge-triggered) |
| **Çalışma Prensibi** | Enable=1 süresince giriş değişirse çıkış hemen etkilenir (şeffaf). | Sadece saat kenarında (`posedge` / `negedge`) girişi örnekler. |
| **FPGA Durumu** | Gürültüye/glitch'e açık olduğu için FPGA tasarımında istenmez. | Güvenli ve tercih edilen yapı. |

### Zamanlama Kısıtları (Timing Constraints) ve Formüller
- **Setup Time ($t_{su}$):** Clock kenarı gelmeden ÖNCE verinin (D girişinin) en az ne kadar süre sabit kalması gerektiği.
- **Hold Time ($t_h$):** Clock kenarı geldikten SONRA verinin en az ne kadar süre sabit kalması gerektiği.
- **Clock-to-Q Gecikmesi ($t_{cq}$):** Clock kenarından sonra çıkışın Q'ya yansıma süresi.
- **Maksimum Saat Periyodu Hesabı:** $T_{clk} \ge t_{cq} + t_{comb\_max} + t_{su}$

### Verilog Atama Kuralları
- **Blocking (`=`):** Kombinasyonel mantık yazarken `always @(*)` içinde kullanılır.
- **Non-Blocking (`<=`):** Ardışıl mantık (register / FF) yazarken `always @(posedge clk)` içinde kullanılır.
- **Kural:** İkisi aynı always bloğunda karıştırılmamalıdır (aksi takdirde race condition oluşur ve simülasyon ile donanım farklı çalışır).

## 4. Hocanın Vurguladığı / Sınav Tuzakları
- Latch vs Flip-Flop farkı sınavda çok sorulur.
- Verilog'da kombinasyonel `always @(*)` bloğunda `if` yazıp `else` unutulursa veya `case` içinde `default` konulmazsa sentezleyici istemeden **inferred latch** üretir.
- Hoca labda latch üreten koddan **20 puan kırarım** dedi.
- Blocking (`=`) ve non-blocking (`<=`) atamaları aynı always bloğunda sakın karıştırma (race condition yaratır).

## 5. Kendini Sına (3 Tekrar Sorusu ve Kısa Cevabı)
1. **Soru:** Verilog'da kombinasyonel mantık yazarken hangi atama operatörü kullanılmalıdır ve ardışıl mantıkta bu kural nasıl değişir?  
   *Cevap:* Kombinasyonel mantıkta (`always @(*)`) blocking (`=`), ardışıl mantıkta (`always @(posedge clk)`) ise non-blocking (`<=`) atama kullanılmalıdır.
   
2. **Soru:** Latch devreleri neden FPGA tasarımlarında istenmez ve istemeden Latch oluşması Verilog kodunda nasıl tetiklenir?  
   *Cevap:* Seviye tetiklemeli ve şeffaf oldukları için gürültüye/glitch'e açıktırlar. `always @(*)` bloğunda `else` unutulması veya `case` içinde `default` konulmaması durumunda istemeden (inferred) latch üretilir.

3. **Soru:** Setup time ($t_{su}$) ve Hold time ($t_h$) ihlali durumunda FF çıkışında hangi problem meydana gelir?  
   *Cevap:* FF çıkışı 0 ile 1 arasında kararsız bir gerilimde asılı kalır, bu duruma **metastability** denir.
