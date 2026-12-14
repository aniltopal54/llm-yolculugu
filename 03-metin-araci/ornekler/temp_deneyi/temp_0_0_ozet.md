# Sayısal Tasarım / Verilog Lab: Ardışıl Devreler ve Zamanlama

## 1. Özün Özü (2-3 Cümle)
Bu ders, çıkışın hem anlık girişe hem de geçmiş duruma (bellek) bağlı olduğu ardışıl (sequential) devreleri ve Verilog tasarım kurallarını inceler. Tasarımda zamanlama kısıtları, metastability önlemleri ve Latch ile Flip-Flop arasındaki kritik farklar ele alınmaktadır.

## 2. Temel Kavramlar ve Tanımlar
- **Kombinasyonel Devre:** Çıkışın yalnızca o anki girişe bağlı olduğu devre türüdür (Örn: mux, decoder, adder).
- **Ardışıl (Sequential) Devre:** Çıkışın hem şu anki girişe hem de geçmiş duruma (state / bellek) bağlı olduğu devre türüdür.
- **Latch:** Seviye tetiklemeli (level-sensitive) bellek elemanıdır. Enable=1 olduğu sürece giriş değişirse çıkış hemen etkilenir (transparent).
- **Flip-Flop (FF):** Kenar tetiklemeli (edge-triggered) bellek elemanıdır. Sadece saat sinyalinin yükselen (`posedge clk`) veya düşen (`negedge clk`) kenarında girişi örnekler.
- **Metastability:** Setup veya Hold ihlali (timing violation) durumunda FF çıkışının 0 ile 1 arasında kararsız bir gerilimde asılı kalmasıdır.
- **2-FF Synchronizer:** Asenkron dış sinyalleri içeri alırken metastability'yi azaltmak için kullanılan 2 aşamalı Flip-Flop yapısıdır.

## 3. Teknik Detaylar, Formüller ve Karşılaştırmalar

### Latch vs. Flip-Flop Karşılaştırma Tablosu
| Özellik | Latch | Flip-Flop (FF) |
| :--- | :--- | :--- |
| **Tetikleme Tipi** | Seviye tetiklemeli (level-sensitive) | Kenar tetiklemeli (edge-triggered) |
| **Çalışma Prensibi** | Enable=1 süresince şeffaftır (transparent), giriş değiştikçe çıkış etkilenir | Saat sinyalinin kenarında (`posedge` / `negedge`) girişi örnekler |
| **FPGA / Gürültü Durumu** | Gürültüye/glitch'e açıktır, FPGA tasarımında istenmez | Kararlıdır, FPGA tasarımlarında tercih edilir |

### Verilog Atama Kuralları
- **Kombinasyonel Mantık:** `always @(*)` içinde **Blocking (`=`)** atama kullanılır.
- **Ardışıl Mantık (Register / FF):** `always @(posedge clk)` içinde **Non-Blocking (`<=`)** atama kullanılır.
- *Kural:* İkisi aynı always bloğunda karıştırılmamalıdır; aksi takdirde simülasyon ve donanım farklı çalışır (race condition).

### Zamanlama Kısıtları (Timing Constraints) ve Formüller
- **Setup Time ($t_{su}$):** Clock kenarından ÖNCE verinin (D girişinin) en az sabit kalması gereken süre.
- **Hold Time ($t_h$):** Clock kenarından SONRA verinin en az sabit kalması gereken süre.
- **Clock-to-Q Gecikmesi ($t_{cq}$):** Clock kenarından sonra çıkışın Q'ya yansıma süresi.
- **Maksimum Saat Periyodu Hesabı:** $T_{clk} \ge t_{cq} + t_{comb\_max} + t_{su}$

## 4. Hocanın Vurguladığı / Sınav Tuzakları
- Latch vs Flip-Flop farkı sınavda çok sorulur.
- Verilog'da combinational `always @(*)` bloğunda `if` yazıp `else` unutulursa veya `case` içinde `default` konulmazsa sentezleyici istemeden **inferred latch** üretir. Hoca labda latch üreten koddan **20 puan kıracağını** belirtti.
- Blocking (`=`) ve non-blocking (`<=`) atamalar aynı always bloğunda karıştırılırsa race condition oluşur.

## 5. Kendini Sına (3 Tekrar Sorusu ve Kısa Cevabı)
1. **Soru:** FPGA tasarımında Latch neden istenmez ve Verilog'da istem dışı Latch nasıl üretilir?  
   *Cevap:* Gürültüye ve glitch'e açık olduğu için istenmez. `always @(*)` bloğunda `if` kullanıp `else` unutulursa veya `case` içinde `default` konulmazsa sentezleyici istemeden inferred latch üretir.
   
2. **Soru:** Ardışıl mantık (register / FF) tasarlarken Verilog'da hangi atama operatörü kullanılmalıdır?  
   *Cevap:* Non-blocking (`<=`) atama operatörü kullanılmalıdır.

3. **Soru:** Setup veya Hold ihlali (timing violation) durumunda Flip-Flop çıkışında ne tür bir kararsızlık görülür ve adına ne denir?  
   *Cevap:* Çıkış 0 ile 1 arasında kararsız bir gerilimde asılı kalır; bu duruma **metastability** denir.
