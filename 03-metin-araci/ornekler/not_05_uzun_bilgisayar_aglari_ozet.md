# Taşıma ve Uygulama Katmanı Çalışma Kağıdı

## 1. Özün Özü (2-3 Cümle)
Taşıma katmanı port numaraları yardımıyla bilgisayardan bilgisayara iletişim sağlayan ağ katmanının ötesinde, süreçten sürece (process-to-process) güvenilir veya en iyi çaba mantığıyla iletişim kurar. Bu süreçte TCP bağlantı odaklı, sıralı ve akış/tıkanıklık kontrollü bir yapı sunarken; UDP gecikmesiz, bağlantısız ve hızlı bir aktarım alternatifi sağlar. Uygulama katmanında ise HTTP sürümleri ve QUIC protokolü ile iletim performansları optimize edilir.

## 2. Temel Kavramlar ve Tanımlar
- **Taşıma Katmanı Rolü:** Süreçten sürece (process-to-process) iletişim sağlar.
- **Port Numaraları:** 16-bit boyutunda, 0-65535 aralığındadır. 0-1023 arası "well-known" (iyi bilinen) portlardır (Örnekler: HTTP 80, HTTPS 443, DNS 53, SSH 22).
- **Multiplexing (Çoğullama):** Göndericide farklı soketlerden gelen verilere port başlığı eklenerek ağ katmanına indirilmesidir.
- **Demultiplexing:** Alıcıda gelen segmentin port numarasına bakılarak doğru sokete yönlendirilmesidir.
- **UDP Soketi:** Sadece 2'li demet (Hedef IP, Hedef Port) ile tanımlanır.
- **TCP Soketi:** 4'lü demet (Kaynak IP, Kaynak Port, Hedef IP, Hedef Port) ile tanımlanır.
- **Akış Kontrolü (Flow Control):** Göndericinin, alıcının tampon belleğini (receive buffer) taşırmamasını sağlar.
- **`rwnd` (Receive Window):** Alıcının, her segment başlığında tamponunda kalan boş yeri bildirdiği alandır.
- **Tıkanıklık Kontrolü (Congestion Control):** Göndericinin, ağdaki yönlendiricileri (router kuyruklarını) taşırmamasını sağlar.
- **`cwnd` (Congestion Window):** Göndericinin tuttuğu ve ağa aynı anda onaylanmamış en fazla ne kadar veri basılabileceğini belirleyen değişkendir.
- **Head-of-Line (HOL) Blocking:** Öndeki büyük bir yanıtın bitmemesi veya paket kaybı nedeniyle arkadaki akışların bekletilmesi durumudur.

## 3. Teknik Detaylar, Formüller ve Karşılaştırmalar
- **UDP Özellikleri:** Bağlantısızdır (connectionless), el sıkışma yapmaz, paketlerin sırayla/eksiksiz gitmesini garanti etmez, tıkanıklık kontrolü yoktur. Başlık boyutu sadece 8 byte'tır (Kaynak Port 2B, Hedef Port 2B, Uzunluk 2B, Checksum 2B).
- **TCP Özellikleri:** Güvenilir, sıralı, bayt akışı (byte-stream) odaklı, tam çift yönlü (full-duplex) ve noktadan noktaya (point-to-point; multicast desteklemez!) bir protokoldür. Standart başlığı 20 byte'tır (opsiyonlarla 60 byte'a çıkabilir).
- **Gönderim Sınırı Formülü:** Ağa aynı anda basılabilecek maksimum onaylanmamış veri: $\min(cwnd, rwnd)$
- **TCP 3 Aşamalı El Sıkışma (3-Way Handshake) Süreci:**
  - *1. Aşama (İstemci -> Sunucu):* SYN=1, Seq=x (Rastgele seçilen ISN, 0 seçilmez). Veri taşımaz.
  - *2. Aşama (Sunucu -> İstemci):* SYN=1, ACK=1, Seq=y, AckNum=x+1.
  - *3. Aşama (İstemci -> Sunucu):* SYN=0, ACK=1, Seq=x+1, AckNum=y+1 (Uygulama verisi taşıyabilir).
- **TCP Bağlantı Kapatma:** Normalde 4 aşamalıdır (FIN -> ACK ve karşı taraftan FIN -> ACK). Aktif kapatan taraf **TIME_WAIT** durumunda **2*MSL** süresi boyunca bekler.
- **TCP Tıkanıklık Kontrolü Aşamaları (AIMD):**
  1. *Slow Start:* $cwnd = 1\text{ MSS}$ ile başlar, her RTT'de ikiye katlanır ($1 \rightarrow 2 \rightarrow 4 \rightarrow 8\text{ MSS}\dots$). $ssthresh$'e kadar veya kayıp yaşanana kadar sürer.
  2. *Congestion Avoidance:* $cwnd \ge ssthresh$ olduğunda başlar. Her RTT'de $cwnd$ yalnızca $+1\text{ MSS}$ doğrusal (linear) artırılır.
  3. *Kayıp Tepkileri (TCP Reno):* 
     - *3 Duplicate ACK:* $ssthresh = cwnd / 2$, $cwnd$ yarıdan devam eder (Fast Recovery).
     - *Timeout:* $ssthresh = cwnd / 2$, $cwnd = 1\text{ MSS}$ yapılır, Slow Start'a dönülür.
- **HTTP Versiyonları Karşılaştırması:**
  - *HTTP/1.1:* Kalıcı TCP bağlantısı vardır; uygulama katmanı HOL blocking yaşanır.
  - *HTTP/2:* İkili çerçeveleme ve akış çoğullama kullanır; uygulama katmanı HOL sorunu çözülmüştür ancak TCP-level HOL blocking devam eder.
  - *HTTP/3:* QUIC (UDP tabanlı) kullanır; akışlar bağımsızdır, TLS dahil bağlantı kurulumu **1-RTT** (yeniden bağlanmada **0-RTT**) sürer.

## 4. Hocanın Vurguladığı / Sınav Tuzakları
- **UDP Soket Paylaşımı:** Farklı iki istemciden aynı hedef IP ve hedef porta gelen UDP paketleri sunucuda AYNI sokete düşer (UDP soketi sadece 2'li demet ile tanımlanır).
- **TCP Soket Ayrımı:** TCP soketi 4'lü demet ile tanımlandığı için bir web sunucusu 443 portundan binlerce farklı istemciye ayrı TCP soketleri üzerinden aynı anda hizmet verebilir.
- **DNS ve Protokol Değişimi:** DNS sorguları UDP 53 üzerinden hızlıca çalışır; ancak yanıt 512 byte'ı aşarsa veya zone transfer yapılacaksa DNS TCP'ye geçer (Hoca sözlüde sordu).
- **SYN Flood ve SYN Cookies:** Sunucu 2. aşamada kaynak ayırdığı için saldırgan binlerce sahte SYN yollayıp 3. adımı tamamlamazsa **SYN Flood** oluşur. Çözümü **SYN Cookies** kullanmaktır.
- **Akış ve Tıkanıklık Kontrolü Farkı:** Sınavda en çok karıştırılan iki kavramdır, kesin sorulacaktır. Akış kontrolü alıcı tamponunu korurken (`rwnd`), tıkanıklık kontrolü ağ yönlendiricilerini korur (`cwnd`).
- **Slow Start Yanılgısı:** İsmi "yavaş" olmasına rağmen Slow Start aşamasındaki artış **üsteldir**.

## 5. Kendini Sına (3 Tekrar Sorusu ve Kısa Cevabı)
1. **Soru:** UDP soketi hangi parametrelerle tanımlanır ve aynı porta gelen farklı istemci paketleri sunucuda nasıl işlenir?
   **Cevap:** UDP soketi sadece 2'li demet (Hedef IP, Hedef Port) ile tanımlanır; bu nedenle farklı iki istemciden aynı hedef IP ve porta gelen UDP paketleri sunucuda AYNI sokete düşer.
2. **Soru:** TCP Reno tıkanıklık kontrolünde "3 Duplicate ACK" ile "Timeout" durumlarında $cwnd$ ve $ssthresh$ değerleri nasıl güncellenir?
   **Cevap:** 3 Duplicate ACK durumunda $ssthresh = cwnd / 2$ yapılır ve $cwnd$ yarıdan devam eder (Fast Recovery); Timeout durumunda ise $ssthresh = cwnd / 2$ yapılır, $cwnd = 1\text{ MSS}$ değerine düşürülerek Slow Start'a dönülür.
3. **Soru:** HTTP/2 protokolünde uygulama katmanı HOL (Head-of-Line) blocking sorunu çözülmesine rağmen alt katmanda hangi sorun yaşanmaya devam eder?
   **Cevap:** İşletim sistemi seviyesinde tek bir TCP paketi kaybolduğunda tüm TCP akışlarını bekletmeye devam ettiği için **TCP-level HOL blocking** yaşanmaya devam eder.
