# 02 — Prompt Mühendisliği Atölyesi

Bu klasör, **LLM Proje Yol Haritası (Seviye 1 - Proje 2)** kapsamında aynı sınıflandırma görevini 4 farklı prompt stratejisiyle kontrollü biçimde ölçmek için hazırlanmıştır.

- Detaylı proje açıklaması, çalıştırma adımları, ölçüm özeti ve 5 cümlelik sonuç değerlendirmesi için: **[bulgular.md](./bulgular.md)**
- Karşılaştırmalı test sonuçları tablosu için: **[sonuclar.csv](./sonuclar.csv)**

## Hızlı Başlangıç

```powershell
Copy-Item .env.example .env
# .env içine GEMINI_API_KEY değerinizi yazdıktan sonra:
python test_prompts.py
```
