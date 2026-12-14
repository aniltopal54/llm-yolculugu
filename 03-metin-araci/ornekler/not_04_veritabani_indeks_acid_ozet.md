# Veritabanı Yönetim Sistemleri - İndeksleme ve ACID

## 1. Özün Özü (2-3 Cümle)
Bu ders, büyük veri tabanlarında arama performansını artırmak için kullanılan indeks türlerini (B+ Tree ve Hash), çok sütunlu indeksleme kurallarını ele almaktadır. Ayrıca veritabanı güvenilirliği sağlayan ACID kurallarını, eşzamanlılık anomalilerini ve izolasyon seviyelerini incelemektedir.

## 2. Temel Kavramlar ve Tanımlar
- **Full Table Scan:** Tabloda indeks olmadığında milyonlarca satırın taranması durumu ($O(N)$ disk sayfası okur, yavaş çalışır).
- **B+ Tree İndeks:** Dengeli ağaç yapısına sahip, arama/ekleme/silme maliyeti $O(\log_b N)$ olan, yaprak düğümleri birbirine bağlı indeks türü.
- **Hash İndeks:** Sadece tam eşitlik (`=`) sorgularında $O(1)$ ortalama erişim sağlayan indeks türü.
- **Composite (Çok Sütunlu) İndeks:** Birden fazla sütunu içeren indekslerde uygulanan soldan sağa kuralı (leftmost prefix).
- **ACID:** Veritabanı işlemlerinin güvenilirliğini sağlayan Atomicity, Consistency, Isolation ve Durability özelliklerinin bütünü.
- **Dirty Read:** Henüz commit edilmemiş değişikliğin okunması.
- **Non-Repeatable Read:** Aynı transaction içinde aynı satırın iki kez okunması sırasında arada başka birinin UPDATE+COMMIT yapmasıyla farklı değer görülmesi.
- **Phantom Read:** Aynı `WHERE` koşuluyla iki kez okuma yapıldığında arada başka birinin INSERT+COMMIT yapmasıyla yeni "hayalet" satırların belirmesi.

## 3. Teknik Detaylar, Formüller ve Karşılaştırmalar

| Özellik | B+ Tree İndeks | Hash İndeks |
| :--- | :--- | :--- |
| **Varsayılan Olduğu Sistemler** | PostgreSQL ve MySQL InnoDB | (notta detay belirtilmemiş) |
| **Maliyet / Erişim** | $O(\log_b N)$ | Tam eşitlik (`=`) için $O(1)$ ortalama erişim |
| **Kayıt Göstericileri** | Sadece yaprak düğümlerde (leaf nodes) tutulur, çift yönlü bağlı liste ile bağlıdır | (notta detay belirtilmemiş) |
| **Desteklenen Sorgular** | Eşitlik (`=`), aralık (`BETWEEN`, `>`, `<`), `ORDER BY`, `LIKE 'ank%'` (önek araması) | Sadece tam eşitlik (`=`) |
| **Desteklenmeyen Sorgular** | `LIKE '%ankara'` (başı jokerli sorgular) | Aralık sorguları (`>`, `<`, `BETWEEN`) ve `ORDER BY` |

- **Çok Sütunlu (Composite) İndeks Kuralı:** `(departman_id, maas)` şeklinde açıldıysa soldan sağa kuralı (leftmost prefix) geçerlidir. Sadece `departman_id` veya `departman_id AND maas` sorgusunda çalışır; tek başına `WHERE maas > 50000` sorgusunda işe yaramaz.
- **İndeks Maliyeti:** Her sütuna gereksiz indeks açmak `INSERT`, `UPDATE`, `DELETE` işlemlerini yavaşlatır ve diskte ekstra yer kaplar.

### ACID Özellikleri:
- **Atomicity (Bölünmezlik):** Ya hep ya hiç (Undo log ile geri alınır).
- **Consistency (Tutarlılık):** Kısıtların (foreign key, check vb.) işlem öncesi ve sonrası korunması.
- **Isolation (Yalıtım):** Eşzamanlı işlemlerin birbirinin ara durumunu bozmaması.
- **Durability (Kalıcılık):** Commit edildikten sonra elektrik kesilse bile verinin kaybolmaması (WAL - Write-Ahead Logging / Redo log sayesinde).

### İzolasyon Seviyeleri (Zayıftan Güçlüye):
1. **Read Uncommitted**
2. **Read Committed:** PostgreSQL varsayılanıdır, Dirty Read'i önler.
3. **Repeatable Read:** MySQL InnoDB varsayılanıdır.
4. **Serializable:** En güvenli ama en düşük eşzamanlı performans.

## 4. Hocanın Vurguladığı / Sınav Tuzakları
- `LIKE '%ankara'` gibi başı jokerli sorgularda B+ Tree indeks KULLANILAMAZ!
- Tek başına `WHERE maas > 50000` koşulu, `(departman_id, maas)` şeklinde oluşturulmuş çok sütunlu indeksi çalıştirmaz (leftmost prefix kuralı).
- Her sütuna gereksiz indeks açılmamalıdır; çünkü bu durum `INSERT`, `UPDATE`, `DELETE` işlemlerini yavaşlatır ve diskte ekstra yer kaplar.

## 5. Kendini Sına (3 Tekrar Sorusu ve Kısa Cevabı)
1. **Soru:** B+ Tree indekslerde veri kayıt göstericileri nerede tutulur ve aralarındaki bağlantı nasıldır?  
   *Cevap:* Sadece yaprak düğümlerde (leaf nodes) tutulur ve yapraklar birbirine çift yönlü bağlı liste (doubly linked list) ile bağlıdır.

2. **Soru:** Hash indeksler `ORDER BY` ve `BETWEEN` gibi aralık sorgularını neden desteklemez?  
   *Cevap:* Çünkü hash fonksiyonu sıralamayı bozar.

3. **Soru:** PostgreSQL ve MySQL InnoDB'nin varsayılan izolasyon seviyeleri sırasıyla hangileridir?  
   *Cevap:* PostgreSQL varsayılanı Read Committed, MySQL InnoDB varsayılanı ise Repeatable Read'dir.
