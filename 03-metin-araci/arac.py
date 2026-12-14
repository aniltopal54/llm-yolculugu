"""
Ders Notu Özetleyici ve Yapılandırıcı (CLI Metin Dönüştürücü Araç)

Tek Cümlelik Kullanıcı Tanımı:
  "Bu araç, üniversite öğrencileri için ders sırasında tutulmuş dağınık ve uzun ders notlarını
   sınav öncesi hızlı tekrar edilebilir, yapılandırılmış bir çalışma özetine dönüştürür."

Örnek Kullanımlar:
  1) Temel kullanım (çıktıyı otomatik olarak <dosya>_ozet.md dosyasına UTF-8 ile yazar):
     python arac.py ornekler/not_01_isletim_sistemleri.txt

  2) Özel çıktı dosyası ve farklı temperature değeriyle çalıştırma:
     python arac.py ornekler/not_01_isletim_sistemleri.txt -o ornekler/cikti.md --temperature 0.5

  3) Çok uzun metinleri parçalayarak (chunking) özetlemeyi test etme:
     python arac.py ornekler/not_05_uzun_bilgisayar_aglari.txt --max-karakter 1500
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import List

from prompts import (
    BIRLESTIRME_PROMPTU,
    PARCA_OZET_PROMPTU,
    PROMPT_SURUMLERI,
    VARSAYILAN_SURUM,
)

# Windows konsolunda Türkçe karakterlerin (ş, ğ, ı, İ, ö, ü, ç) bozulmaması için UTF-8 ayarı
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parent


def yukle_env(env_yolu: Path) -> None:
    """Harici paket gerektirmeden .env dosyasındaki ortam değişkenlerini yükler."""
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


def dosyadan_oku_utf8(dosya_yolu: Path) -> str:
    """
    Girdi dosyasını UTF-8 kodlamasıyla güvenli şekilde okur ve kenar durumlarını denetler.
    - Dosya yoksa FileNotFoundError
    - Klasör verildiyse IsADirectoryError
    - UTF-8 değilse anlaşılır ValueError
    """
    if not dosya_yolu.exists():
        raise FileNotFoundError(f"Girdi dosyası bulunamadı: '{dosya_yolu}'")
    if dosya_yolu.is_dir():
        raise IsADirectoryError(f"Bir dosya yerine klasör yolu verildi: '{dosya_yolu}'")

    try:
        return dosya_yolu.read_text(encoding="utf-8")
    except UnicodeDecodeError as hata:
        raise ValueError(
            f"'{dosya_yolu}' dosyası UTF-8 kodlamasıyla okunamadı. "
            "Türkçe karakterlerin bozulmaması için lütfen dosyayı UTF-8 olarak kaydedin."
        ) from hata


def dosyaya_yaz_utf8(dosya_yolu: Path, icerik: str) -> None:
    """Çıktı metnini hedef dosyaya UTF-8 kodlamasıyla yazar (gerekirse üst klasörü oluşturur)."""
    dosya_yolu.parent.mkdir(parents=True, exist_ok=True)
    dosya_yolu.write_text(icerik.rstrip() + "\n", encoding="utf-8")


def metni_parcala(metin: str, max_karakter: int) -> List[str]:
    """
    Çok uzun metinleri modelin bağlam sınırına takılmadan işlemek için
    önce paragraf, gerekirse cümle sınırlarından bölerek anlamlı parçalara ayırır.
    """
    temiz = metin.strip()
    if len(temiz) <= max_karakter:
        return [temiz]

    paragraflar = re.split(r"\n\s*\n", temiz)
    parcalar: List[str] = []
    mevcut: List[str] = []
    mevcut_uzunluk = 0

    for paragraf in paragraflar:
        paragraf = paragraf.strip()
        if not paragraf:
            continue

        # Tek bir paragraf bile max_karakter'den uzunsa cümle sınırlarından böl
        if len(paragraf) > max_karakter:
            if mevcut:
                parcalar.append("\n\n".join(mevcut))
                mevcut = []
                mevcut_uzunluk = 0

            cumleler = re.split(r"(?<=[.!?])\s+", paragraf)
            alt_birikim: List[str] = []
            alt_uzunluk = 0
            for cumle in cumleler:
                if len(cumle) > max_karakter:
                    if alt_birikim:
                        parcalar.append(" ".join(alt_birikim))
                        alt_birikim = []
                        alt_uzunluk = 0
                    for i in range(0, len(cumle), max_karakter):
                        parcalar.append(cumle[i : i + max_karakter])
                elif alt_uzunluk + len(cumle) + 1 > max_karakter and alt_birikim:
                    parcalar.append(" ".join(alt_birikim))
                    alt_birikim = [cumle]
                    alt_uzunluk = len(cumle)
                else:
                    alt_birikim.append(cumle)
                    alt_uzunluk += len(cumle) + 1
            if alt_birikim:
                parcalar.append(" ".join(alt_birikim))
            continue

        ek_uzunluk = len(paragraf) + (2 if mevcut else 0)
        if mevcut_uzunluk + ek_uzunluk > max_karakter and mevcut:
            parcalar.append("\n\n".join(mevcut))
            mevcut = [paragraf]
            mevcut_uzunluk = len(paragraf)
        else:
            mevcut.append(paragraf)
            mevcut_uzunluk += ek_uzunluk

    if mevcut:
        parcalar.append("\n\n".join(mevcut))

    return parcalar


def cagir_gemini_api(
    prompt_metni: str,
    api_key: str,
    model: str = "gemini-3.5-flash-lite",
    temperature: float = 0.0,
    max_deneme: int = 5,
) -> str:
    """Standart kütüphane (urllib) ile Gemini API üzerinden metin üretir."""
    uc_noktalar = [
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}",
        f"https://aiplatform.googleapis.com/v1/publishers/google/models/{model}:generateContent?key={api_key}",
    ]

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
                with urllib.request.urlopen(istek, timeout=60) as yanit:
                    ham_json = json.loads(yanit.read().decode("utf-8"))
                    adaylar = ham_json.get("candidates", [])
                    if not adaylar:
                        return ""
                    parcalar = adaylar[0].get("content", {}).get("parts", [])
                    return "".join(p.get("text", "") for p in parcalar).strip()
            except urllib.error.HTTPError as hata:
                hata_detay = hata.read().decode("utf-8", errors="replace")
                if hata.code in (429, 500, 502, 503, 504) and deneme < max_deneme:
                    ipucu = re.search(r'"retryDelay"\s*:\s*"(\d+)s"', hata_detay)
                    if hata.code == 429:
                        bekleme = (int(ipucu.group(1)) + 3) if ipucu else (15 * deneme)
                        sebep = "API hız sınırı (429)"
                    else:
                        bekleme = 3 * deneme
                        sebep = f"Geçici sunucu yoğunluğu ({hata.code})"
                    print(
                        f"  [Uyarı] {sebep}, {bekleme} sn sonra tekrar deneniyor ({deneme}/{max_deneme})...",
                        file=sys.stderr,
                    )
                    time.sleep(bekleme)
                    continue
                son_hata = f"HTTP {hata.code} ({url.split('/')[2]}): {hata_detay}"
                if hata.code in (400, 401, 403):
                    break
                raise RuntimeError(f"Gemini API Hatası: {son_hata}") from hata
            except urllib.error.URLError as hata:
                raise RuntimeError(f"Ağ bağlantı hatası: {hata}") from hata

    raise RuntimeError(f"Gemini API Hatası (tüm uç noktalar denendi): {son_hata}")


def simule_et_ozet(metin: str, temperature: float, prompt_surumu: str) -> str:
    """API anahtarı olmadığında aracın dosya okuma/yazma ve parçalama akışını doğrulamak için çevrimdışı mod."""
    ilk_satir = metin.strip().splitlines()[0][:70]
    kelime_sayisi = len(metin.split())
    return (
        f"# [Simülasyon Özeti] {ilk_satir}\n\n"
        f"> Not: Bu çıktı `--simulate` modu ile çevrimdışı üretilmiştir "
        f"(Prompt: `{prompt_surumu}`, Temperature: `{temperature}`, Kaynak: `{kelime_sayisi}` kelime).\n\n"
        "## 1. Özün Özü (2-3 Cümle)\n"
        "Kaynak ders notu UTF-8 kodlamasıyla başarıyla okunmuş ve yapılandırılmış çalışma özetine dönüştürülmüştür.\n\n"
        "## 2. Temel Kavramlar ve Tanımlar\n"
        "- **Girdi Doğrulama:** Boş dosya ve UTF-8 karakter kontrolü sorunsuz geçti.\n"
        "- **Parçalama (Chunking):** Uzun metinler paragraf sınırlarından bölünerek işlenir.\n\n"
        "## 5. Kendini Sına (3 Tekrar Sorusu ve Kısa Cevabı)\n"
        "1. **Soru:** Dosyalar neden UTF-8 ile okunup yazılır?  \n"
        "   *Cevap:* Türkçe karakterlerin (ş, ğ, ı, İ, ö, ü, ç) farklı işletim sistemlerinde bozulmaması için."
    )


def donustur_metin(
    metin: str,
    api_key: str,
    model: str,
    temperature: float,
    prompt_surumu: str,
    max_karakter: int,
    simulate: bool = False,
) -> str:
    """
    Metni seçilen prompt sürümü ve temperature ile dönüştürür.
    Metin `max_karakter` sınırını aşıyorsa parçalara bölüp (Map-Reduce) birleştirir.
    """
    parcalar = metni_parcala(metin, max_karakter=max_karakter)

    if len(parcalar) == 1:
        if simulate:
            return simule_et_ozet(parcalar[0], temperature, prompt_surumu)
        sablon = PROMPT_SURUMLERI[prompt_surumu]
        prompt = sablon.format(metin=parcalar[0])
        return cagir_gemini_api(
            prompt_metni=prompt,
            api_key=api_key,
            model=model,
            temperature=temperature,
        )

    print(
        f"[Bilgi] Uzun metin algılandı ({len(metin)} karakter > {max_karakter} sınırı). "
        f"Metin {len(parcalar)} parçaya bölünerek özetleniyor..."
    )
    ara_ozetler: List[str] = []
    for idx, parca in enumerate(parcalar, start=1):
        print(f"  -> Parça {idx}/{len(parcalar)} özetleniyor ({len(parca)} karakter)...")
        if simulate:
            ara_ozet = f"### Bölüm {idx} Özeti\n- Örnek simülasyon özeti ({len(parca)} karakter)."
        else:
            parca_prompt = PARCA_OZET_PROMPTU.format(
                parca_no=idx,
                toplam_parca=len(parcalar),
                metin=parca,
            )
            ara_ozet = cagir_gemini_api(
                prompt_metni=parca_prompt,
                api_key=api_key,
                model=model,
                temperature=temperature,
            )
        ara_ozetler.append(f"### Bölüm {idx}/{len(parcalar)} Özeti\n{ara_ozet}")

    print("  -> Parça özetleri tek bir çalışma kağıdında birleştiriliyor...")
    birlesik_metin = "\n\n".join(ara_ozetler)
    if simulate:
        return simule_et_ozet(birlesik_metin, temperature, prompt_surumu)

    son_prompt = BIRLESTIRME_PROMPTU.format(metin=birlesik_metin)
    return cagir_gemini_api(
        prompt_metni=son_prompt,
        api_key=api_key,
        model=model,
        temperature=temperature,
    )


def argumanlari_ayristir() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="arac.py",
        description=(
            "Üniversite öğrencileri için dağınık ders notlarını sınav öncesi "
            "yapılandırılmış Markdown çalışma özetine dönüştüren CLI aracı."
        ),
    )
    parser.add_argument(
        "dosya",
        help="Özetlenecek ders notu dosyasının yolu (ör. ornekler/not_01_isletim_sistemleri.txt)",
    )
    parser.add_argument(
        "-o",
        "--cikti",
        default=None,
        help="Çıktının yazılacağı dosya yolu (belirtilmezse <dosya_adi>_ozet.md olarak kaydedilir)",
    )
    parser.add_argument(
        "-t",
        "--temperature",
        type=float,
        default=0.0,
        help=(
            "Yaratıcılık/rastgelelik katsayısı (0.0 - 2.0). "
            "Ders notu özetlemede olgusal sadakat için varsayılan: 0.0"
        ),
    )
    parser.add_argument(
        "--max-karakter",
        type=int,
        default=4000,
        help="Tek seferde modele gönderilecek maksimum karakter sınırı; aşılırsa metin parçalara bölünür (varsayılan: 4000)",
    )
    parser.add_argument(
        "--prompt-surumu",
        choices=sorted(PROMPT_SURUMLERI.keys()),
        default=VARSAYILAN_SURUM,
        help=f"Kullanılacak prompt sürümü (varsayılan: {VARSAYILAN_SURUM})",
    )
    parser.add_argument(
        "--ekrana-yaz",
        action="store_true",
        help="Üretilen özeti dosyaya kaydetmenin yanında terminale de yazdırır",
    )
    parser.add_argument(
        "--simulate",
        action="store_true",
        help="API çağrısı yapmadan dosya okuma/yazma ve kenar durumlarını çevrimdışı test eder",
    )
    return parser.parse_args()


def main() -> int:
    args = argumanlari_ayristir()

    if not (0.0 <= args.temperature <= 2.0):
        print(
            f"[Hata] Geçersiz temperature değeri ({args.temperature}). Lütfen 0.0 ile 2.0 arasında bir değer girin.",
            file=sys.stderr,
        )
        return 1

    if args.max_karakter < 300:
        print(
            "[Hata] --max-karakter değeri anlamlı parçalama için en az 300 olmalıdır.",
            file=sys.stderr,
        )
        return 1

    girdi_yolu = Path(args.dosya)
    try:
        ham_metin = dosyadan_oku_utf8(girdi_yolu)
    except (FileNotFoundError, IsADirectoryError, ValueError) as hata:
        print(f"[Hata] {hata}", file=sys.stderr)
        return 1

    # Kenar Durumu (Edge Case): Boş veya yalnızca boşluk/satır sonu içeren dosya
    if not ham_metin.strip():
        print(
            f"[Uyarı] '{girdi_yolu}' dosyası boş veya yalnızca boşluk karakterlerinden oluşuyor. "
            "Modelin uydurma (halüsinasyon) içerik üretmemesi için API çağrısı yapılmadı ve işlem sonlandırıldı.",
            file=sys.stderr,
        )
        return 2

    if args.cikti:
        cikti_yolu = Path(args.cikti)
    else:
        cikti_yolu = girdi_yolu.with_name(f"{girdi_yolu.stem}_ozet.md")

    yukle_env(BASE_DIR / ".env")
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()

    if not args.simulate and (not api_key or api_key == "BURAYA_API_ANAHTARINIZI_YAZIN"):
        print(
            "[Hata] GEMINI_API_KEY bulunamadı. Lütfen `.env` dosyasına API anahtarınızı ekleyin "
            "veya çevrimdışı akış testi için `--simulate` bayrağını kullanın.",
            file=sys.stderr,
        )
        return 1

    kelime_sayisi = len(ham_metin.split())
    print(
        f"[İşleniyor] Girdi: '{girdi_yolu}' ({len(ham_metin)} karakter, {kelime_sayisi} kelime) | "
        f"Model: {model if not args.simulate else 'SIMULASYON'} | "
        f"Prompt: {args.prompt_surumu} | Temperature: {args.temperature}"
    )

    try:
        baslangic = time.time()
        ozet_metni = donustur_metin(
            metin=ham_metin,
            api_key=api_key,
            model=model,
            temperature=args.temperature,
            prompt_surumu=args.prompt_surumu,
            max_karakter=args.max_karakter,
            simulate=args.simulate,
        )
        sure = time.time() - baslangic
    except RuntimeError as hata:
        print(f"[Hata] Dönüştürme başarısız oldu: {hata}", file=sys.stderr)
        return 1

    if not ozet_metni.strip():
        print("[Hata] Model boş yanıt döndürdü; çıktı dosyası oluşturulmadı.", file=sys.stderr)
        return 1

    dosyaya_yaz_utf8(cikti_yolu, ozet_metni)
    print(
        f"[Tamamlandı] Özet UTF-8 kodlamasıyla kaydedildi: '{cikti_yolu}' "
        f"({len(ozet_metni)} karakter, {sure:.2f} sn)"
    )

    if args.ekrana_yaz:
        print("\n" + "=" * 60)
        print(ozet_metni)
        print("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
