"""
Proje 2: Prompt Mühendisliği Atölyesi — Otomatik Test ve Ölçüm Scripti

Kullanım:
  1) Gerçek Gemini API ile çalıştırma (.env içinde GEMINI_API_KEY tanımlıysa):
     python test_prompts.py

  2) Temperature (rastgelelik) etkisini görmek için aynı promptu 2 kez çalıştırma (İsteğe bağlı görev):
     python test_prompts.py --temperature 0.9 --repeat 2

  3) API anahtarı olmadan örnek akışı ve CSV üretimini test etme (Simülasyon modu):
     python test_prompts.py --simulate
"""

import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from prompts import GECERLI_ETIKETLER, PROMPTLAR

BASE_DIR = Path(__file__).resolve().parent
VERI_SETI_YOLU = BASE_DIR / "veri_seti.json"
CSV_CIKTI_YOLU = BASE_DIR / "sonuclar.csv"
DETAY_CIKTI_YOLU = BASE_DIR / "sonuclar_detay.json"


def yukle_env(env_yolu: Path) -> None:
    """Harici paket gerektirmeden .env dosyasındaki değişkenleri yükler."""
    if not env_yolu.exists():
        return
    for satir in env_yolu.read_text(encoding="utf-8").splitlines():
        satir = satir.strip()
        if not satir or satir.startswith("#") or "=" not in satir:
            continue
        anahtar, deger = satir.split("=", 1)
        anahtar = anahtar.strip()
        deger = deger.strip().strip('"').strip("'")
        if anahtar and anahtar not in os.environ:
            os.environ[anahtar] = deger


def normallestir_etiket(metin: str) -> str:
    """Türkçe karakterleri ASCII karşılıklarına çevirerek etiketi standartlaştırır."""
    tablo = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    return metin.translate(tablo).upper().strip()


def ayristir_tahmin(ham_yanit: str) -> Tuple[str, str]:
    """
    Modelin ham çıktısından tahmin edilen etiketi ve format kalitesini ayrıştırır.

    Dönüş:
      (tahmin_etiketi, format_durumu)
      - Kesin JSON {"kategori": "ETIKET"} -> (ETIKET, "JSON_TAM")
      - Tek satır temiz etiket / 'Kategori: ETIKET' -> (ETIKET, "ETIKET_TEMIZ")
      - Uzun açıklama içinde tek bir etiket geçmişse -> (ETIKET, "SERBEST_METIN")
      - Uzun açıklamada birden fazla etiket geçmişse -> ("BELIRSIZ_COKLU", "BOZUK_FORMAT")
      - Hiçbir geçerli etiket yoksa -> ("TANIMSIZ", "BOZUK_FORMAT")
    """
    temiz = ham_yanit.strip()
    if not temiz:
        return "BOS_YANIT", "BOZUK_FORMAT"

    # 1. Geçerli JSON kontrolü
    try:
        veri = json.loads(temiz)
        if isinstance(veri, dict) and "kategori" in veri:
            aday = normallestir_etiket(str(veri["kategori"]))
            if aday in GECERLI_ETIKETLER:
                return aday, "JSON_TAM"
    except json.JSONDecodeError:
        pass

    # Markdown ```json ... ``` bloğu içine yazılmışsa JSON ama format kuralı kısmen ihlal edilmiştir
    kod_blogu = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", temiz, flags=re.DOTALL)
    if kod_blogu:
        try:
            veri = json.loads(kod_blogu.group(1))
            if isinstance(veri, dict) and "kategori" in veri:
                aday = normallestir_etiket(str(veri["kategori"]))
                if aday in GECERLI_ETIKETLER:
                    return aday, "JSON_MARKDOWN"
        except json.JSONDecodeError:
            pass

    # 2. Tek kelimelik veya 'Kategori: X' formatında temiz yanıt kontrolü
    tek_satir = normallestir_etiket(temiz.strip("*_` \n\r\t."))
    if tek_satir in GECERLI_ETIKETLER:
        return tek_satir, "ETIKET_TEMIZ"

    kategori_satiri = re.fullmatch(
        r"(?:KATEGORI|SINIF|TON|CEVAP)\s*[:\-]\s*\*?\*?(ACIL|SIKAYET|TESEKKUR|BILGI)\*?\*?\.?",
        normallestir_etiket(temiz),
    )
    if kategori_satiri:
        return kategori_satiri.group(1), "ETIKET_TEMIZ"

    # 3. Serbest metin taraması: Eğer açıklamada birden fazla farklı etiket geçiyorsa belirsizdir
    norm_metin = normallestir_etiket(temiz)
    bulunanlar = [
        etiket
        for etiket in GECERLI_ETIKETLER
        if re.search(rf"\b{etiket}\b", norm_metin)
    ]

    if len(bulunanlar) == 1:
        return bulunanlar[0], "SERBEST_METIN"
    if len(bulunanlar) > 1:
        return "BELIRSIZ_COKLU", "BOZUK_FORMAT"
    return "TANIMSIZ", "BOZUK_FORMAT"


def cagir_gemini_api(
    prompt_metni: str,
    api_key: str,
    model: str = "gemini-3.5-flash-lite",
    temperature: float = 0.0,
    max_deneme: int = 6,
) -> str:
    """Standart kütüphane (urllib) ile Gemini AI Studio veya Vertex AI Express uç noktasını çağırır."""
    uc_noktalar = [
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}",
        f"https://aiplatform.googleapis.com/v1/publishers/google/models/{model}:generateContent?key={api_key}",
    ]
    if api_key.startswith("AQ."):
        # AQ. anahtarları hem yeni nesil AI Studio hem Vertex Express'te kullanılabiliyor;
        # önce generativelanguage, 400/403 olursa aiplatform denenir (veya tam tersi).
        uc_noktalar = [uc_noktalar[0], uc_noktalar[1]]

    govde = {
        "contents": [{"role": "user", "parts": [{"text": prompt_metni}]}],
        "generationConfig": {
            "temperature": temperature,
        },
    }
    veri_bytes = json.dumps(govde).encode("utf-8")
    son_hata = ""

    for url in uc_noktalar:
        for deneme in range(1, max_deneme + 1):
            istek = urllib.request.Request(
                url,
                data=veri_bytes,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(istek, timeout=30) as yanit:
                    ham_json = json.loads(yanit.read().decode("utf-8"))
                    adaylar = ham_json.get("candidates", [])
                    if not adaylar:
                        return ""
                    parcalar = adaylar[0].get("content", {}).get("parts", [])
                    return "".join(p.get("text", "") for p in parcalar).strip()
            except urllib.error.HTTPError as hata:
                hata_detay = hata.read().decode("utf-8", errors="replace")
                if hata.code == 429 and deneme < max_deneme:
                    # Free-tier (15 RPM) retryDelay bilgisini oku veya en az 25 sn bekle
                    ipucu = re.search(r'"retryDelay"\s*:\s*"(\d+)s"', hata_detay)
                    bekleme = (int(ipucu.group(1)) + 3) if ipucu else (20 * deneme)
                    print(f"  [Uyarı] Hız sınırı (429 - Free Tier 15 RPM), {bekleme} sn bekleniyor...")
                    time.sleep(bekleme)
                    continue
                son_hata = f"HTTP {hata.code} ({url.split('/')[2]}): {hata_detay}"
                # 400/401/403 ise diğer uç noktayı dene
                if hata.code in (400, 401, 403):
                    break
                raise RuntimeError(f"Gemini API Hatası: {son_hata}") from hata
            except urllib.error.URLError as hata:
                raise RuntimeError(f"Ağ bağlantı hatası: {hata}") from hata

    raise RuntimeError(f"Gemini API Hatası (tüm uç noktalar denendi): {son_hata}")


def simule_et_yanit(prompt_kodu: str, ornek_id: int, beklenen: str, temperature: float) -> str:
    """
    API anahtarı henüz girilmediğinde script akışını ve tipik LLM davranış farklarını
    göstermek için kullanılan gerçekçi çevrimdışı simülasyon yanıtları.
    """
    if prompt_kodu == "p1_kisa":
        # Kısa zero-shot prompt: Uzun açıklama yazar, bazı nüanslarda (5, 6, 7, 9, 10) şaşırır veya çoklu etiket geçirir
        ozel_yanitlar = {
            5: "Bu e-postada 'harika, tebrikler' gibi TESEKKUR ifadeleri kullanılsa da aslında SIKAYET içermektedir.",
            6: "Müşteri oldukça nazik bir dille durumu sormuş ve teşekkür etmiş, kategori: BILGI.",
            7: "Müşteri API hızının yavaşlamasından memnuniyetsizliğini dile getiriyor: SIKAYET.",
            9: "Başta kurulum zorluğundan (SIKAYET) bahsedilmiş ancak sonunda TESEKKUR edilmiş.",
            10: "Mesajda 'Çok acil' belirtildiği için kategori: ACIL.",
        }
        if temperature > 0.5 and ornek_id == 8:
            return "Destek kaydının gecikmesiyle ilgili dolaylı bir SIKAYET veya BILGI talebi."
        return ozel_yanitlar.get(ornek_id, f"Bu e-postanın kategorisi {beklenen} olarak değerlendirilmiştir.")

    if prompt_kodu == "p2_ayrintili":
        # Ayrıntılı prompt: Güvenlik ihlalini (6) ve timeout'u (7) yakalar ama hâlâ serbest metin yazar,
        # bazı örneklerde (5 ve 9) açıklama içinde iki etiketi birden geçirip otomatik ayrıştırıcıyı bozar.
        ozel_yanitlar = {
            5: "İğneleyici bir TESEKKUR tonu olsa da kurallara göre bu bir SIKAYET mesajıdır.",
            9: "Önce zorluk (SIKAYET) anlatılsa da sonuçta memnuniyet bildirildiği için TESEKKUR seçilmelidir.",
            10: "Mesajda 'çok acil' ifadesi geçse de ACIL bir kesinti yoktur, bu nedenle kategori BILGI'dir.",
        }
        return ozel_yanitlar.get(ornek_id, f"Kategori: {beklenen}")

    if prompt_kodu == "p3_few_shot":
        # Few-shot prompt: Örneklerin yapısını taklit ederek çok daha isabetli yanıt verir;
        # ancak kesin JSON/tek-satır kuralı olmadığı için 1 örnekte parantez içi ek açıklama ekleyebilir.
        if ornek_id == 6:
            return "Kategori: ACIL (Kibar dille yazılmış veri sızıntısı ve güvenlik riski)"
        if ornek_id == 10 and temperature >= 0.7:
            return "Kategori: BILGI (Acil kelimesi geçse de ACIL değil, özellik sorusu)"
        return f"Kategori: {beklenen}"

    # p4_formatli: Hem kurallar hem few-shot hem kesin JSON şeması -> Tam ve temiz çıktı
    return json.dumps({"kategori": beklenen}, ensure_ascii=False)


def degerlendir_dogruluk(tahmin: str, format_durumu: str, beklenen: str, prompt_kodu: str) -> int:
    """
    Tahminin doğruluğunu ölçer.
    - p4_formatli için hem etiketin doğru olması hem de geçerli JSON dönmesi beklenir.
    - Diğer promptlarda ayrıştırıcı tek ve net doğru etiketi bulabildiyse 1,
      yanlış etiket veya çoklu etiket karmaşası ('BELIRSIZ_COKLU') varsa 0 döner.
    """
    if tahmin != beklenen:
        return 0
    if prompt_kodu == "p4_formatli" and format_durumu != "JSON_TAM":
        return 0
    return 1


def calistir_test(
    veri_seti: List[Dict],
    secili_promptlar: List[str],
    api_key: Optional[str],
    model: str,
    temperature: float,
    simulate: bool,
    bekleme_sn: float,
) -> Tuple[List[Dict], Dict[str, int]]:
    """Tüm veri setini seçili promptlarla test eder ve sonuçları döndürür."""
    satirlar: List[Dict] = []
    skorlar = {pk: 0 for pk in secili_promptlar}
    format_skorlari = {pk: 0 for pk in secili_promptlar}

    for ornek in veri_seti:
        oid = ornek["id"]
        eposta = ornek["eposta"]
        beklenen = normallestir_etiket(ornek["beklenen"])

        kayit: Dict = {
            "id": oid,
            "eposta": eposta,
            "beklenen": beklenen,
            "sonuclar": {},
        }

        print(f"\n[Örnek {oid:02d}/10] Beklenen: {beklenen}")
        print(f"  E-posta: {eposta[:85]}{'...' if len(eposta) > 85 else ''}")

        for pk in secili_promptlar:
            sablon = PROMPTLAR[pk]["sablon"]
            tam_prompt = sablon.replace("{eposta}", eposta)

            if simulate:
                ham_yanit = simule_et_yanit(pk, oid, beklenen, temperature)
            else:
                assert api_key is not None
                ham_yanit = cagir_gemini_api(
                    prompt_metni=tam_prompt,
                    api_key=api_key,
                    model=model,
                    temperature=temperature,
                )
                if bekleme_sn > 0:
                    time.sleep(bekleme_sn)

            tahmin, format_durumu = ayristir_tahmin(ham_yanit)
            dogru = degerlendir_dogruluk(tahmin, format_durumu, beklenen, pk)
            temiz_format = 1 if format_durumu in ("JSON_TAM", "ETIKET_TEMIZ") else 0

            skorlar[pk] += dogru
            format_skorlari[pk] += temiz_format

            kayit["sonuclar"][pk] = {
                "ham_yanit": ham_yanit,
                "tahmin": tahmin,
                "format_durumu": format_durumu,
                "dogru": dogru,
            }

            ikon = "DOGRU " if dogru else "YANLIS"
            print(f"    - {pk:<13} -> [{ikon}] Tahmin: {tahmin:<14} (Format: {format_durumu})")

        satirlar.append(kayit)

    print("\n" + "=" * 72)
    print(f"ÖZET TABLO (Model: {'SIMULASYON' if simulate else model} | Temperature: {temperature})")
    print("=" * 72)
    print(f"{'Prompt Kodu':<15} | {'Başlık':<32} | {'Doğru':<8} | {'Temiz Format'}")
    print("-" * 72)
    toplam = len(veri_seti)
    for pk in secili_promptlar:
        baslik = PROMPTLAR[pk]["baslik"]
        d_skor = skorlar[pk]
        f_skor = format_skorlari[pk]
        print(f"{pk:<15} | {baslik:<32} | {d_skor:>2}/{toplam:<5} | {f_skor:>2}/{toplam}")
    print("=" * 72)

    return satirlar, skorlar


def kaydet_csv(satirlar: List[Dict], secili_promptlar: List[str], skorlar: Dict[str, int], dosya_yolu: Path) -> None:
    """Sonuçları GitHub ve Excel'de doğrudan okunabilir karşılaştırmalı CSV tablosu olarak yazar."""
    basliklar = ["ornek_id", "eposta_ozeti", "beklenen_etiket"]
    for pk in secili_promptlar:
        basliklar.extend([f"{pk}_tahmin", f"{pk}_format", f"{pk}_dogru"])

    with dosya_yolu.open("w", encoding="utf-8", newline="") as f:
        yazici = csv.writer(f)
        yazici.writerow(basliklar)

        for kayit in satirlar:
            ozet = kayit["eposta"]
            if len(ozet) > 60:
                ozet = ozet[:57] + "..."
            satir = [kayit["id"], ozet, kayit["beklenen"]]
            for pk in secili_promptlar:
                s = kayit["sonuclar"][pk]
                satir.extend([s["tahmin"], s["format_durumu"], s["dogru"]])
            yazici.writerow(satir)

        # En alta toplam doğruluk özet satırı
        toplam = len(satirlar)
        ozet_satiri = ["TOPLAM", "Doğru Tahmin Sayısı ve Başarı Oranı", f"{toplam} örnek"]
        for pk in secili_promptlar:
            d = skorlar[pk]
            oran = round((d / toplam) * 100) if toplam else 0
            ozet_satiri.extend([f"{d}/{toplam}", f"%{oran}", d])
        yazici.writerow(ozet_satiri)


def main() -> int:
    parser = argparse.ArgumentParser(description="Proje 2: Prompt Mühendisliği Atölyesi Test Aracı")
    parser.add_argument(
        "--prompt",
        choices=["all", *PROMPTLAR.keys()],
        default="all",
        help="Çalıştırılacak prompt (varsayılan: all)",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Kullanılacak Gemini modeli (varsayılan: .env veya gemini-3.5-flash-lite)",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.0,
        help="Model temperature (rastgelelik) değeri, 0.0 - 1.0 arası (varsayılan: 0.0)",
    )
    parser.add_argument(
        "--repeat",
        type=int,
        default=1,
        help="Aynı testi kaç kez tekrarlayıp tutarlılığı karşılaştıracağı (varsayılan: 1)",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=4.2,
        help="API istekleri arası bekleme süresi - saniye (Free Tier 15 RPM için varsayılan: 4.2)",
    )
    parser.add_argument(
        "--simulate",
        action="store_true",
        help="API anahtarı kullanmadan örnek çevrimdışı simülasyon çalıştırır",
    )
    args = parser.parse_args()

    # Konsol UTF-8 güvenliği (Windows PowerShell uyumu)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    yukle_env(BASE_DIR / ".env")
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    model = args.model or os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()

    if not args.simulate and (not api_key or api_key == "BURAYA_API_ANAHTARINIZI_YAZIN"):
        print("[Bilgi] Geçerli bir GEMINI_API_KEY bulunamadı.")
        print("  -> Gerçek API testi için `.env.example` dosyasını `.env` olarak kopyalayıp anahtarınızı girin.")
        print("  -> Şimdilik örnek çıktıyı üretmek için `--simulate` seçeneğini kullanabilirsiniz.")
        return 1

    veri_seti = json.loads(VERI_SETI_YOLU.read_text(encoding="utf-8"))
    secili_promptlar = list(PROMPTLAR.keys()) if args.prompt == "all" else [args.prompt]

    onceki_tur_tahminleri: Optional[Dict[Tuple[int, str], str]] = None

    for tur in range(1, args.repeat + 1):
        if args.repeat > 1:
            print(f"\n{'#' * 72}\nTEKRAR TURU {tur}/{args.repeat} (Temperature: {args.temperature})\n{'#' * 72}")

        satirlar, skorlar = calistir_test(
            veri_seti=veri_seti,
            secili_promptlar=secili_promptlar,
            api_key=api_key,
            model=model,
            temperature=args.temperature,
            simulate=args.simulate,
            bekleme_sn=args.delay,
        )

        # İlk (veya son) turun sonuçlarını CSV ve JSON olarak kaydet
        if tur == 1:
            kaydet_csv(satirlar, secili_promptlar, skorlar, CSV_CIKTI_YOLU)
            DETAY_CIKTI_YOLU.write_text(
                json.dumps(
                    {
                        "mod": "simulasyon" if args.simulate else "gemini_api",
                        "model": "simulasyon" if args.simulate else model,
                        "temperature": args.temperature,
                        "skorlar": skorlar,
                        "detaylar": satirlar,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            print(f"\n[Kaydedildi] CSV Tablosu : {CSV_CIKTI_YOLU}")
            print(f"[Kaydedildi] Detaylı Log : {DETAY_CIKTI_YOLU}")

        # İsteğe bağlı görev: Tekrarlı çalıştırmada değişen yanıtları raporla
        bu_tur = {
            (k["id"], pk): k["sonuclar"][pk]["ham_yanit"]
            for k in satirlar
            for pk in secili_promptlar
        }
        if onceki_tur_tahminleri is not None:
            degisenler = [
                anahtar
                for anahtar, yanit in bu_tur.items()
                if onceki_tur_tahminleri.get(anahtar) != yanit
            ]
            print(
                f"\n[Temperature Tutarlılık Analizi] Tur {tur - 1} ile Tur {tur} arasında "
                f"{len(bu_tur)} yanıttan {len(degisenler)} tanesi değişti."
            )
            for oid, pk in degisenler[:5]:
                print(f"  * Örnek {oid} ({pk}) yanıtı farklılaştı.")
        onceki_tur_tahminleri = bu_tur

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
