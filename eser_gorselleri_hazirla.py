import argparse
import json
import os
import re
import sqlite3
import time
import urllib.parse
import urllib.request
from urllib.error import HTTPError, URLError

from PIL import Image, ImageOps

from veritabani import KLASOR, VERITABANI_YOLU, veritabanini_olustur

ARKA_PLAN_DOSYASI = "galeri.png"
YEREL_ESER_KLASORU = os.path.join(KLASOR, "assets", "eserler_yerel")
STATIC_ESER_KLASORU = os.path.join(KLASOR, "static", "eserler")
STATIC_ARKA_KLASORU = os.path.join(KLASOR, "static", "arka")

YILDIZLI_GECE_ADAYLARI = (
    "yıldızlıgece.webp",
    "yildizligece.webp",
    "Yıldızlı Gece Galerisi.webp",
    "Yıldızlı Gece Galerisi.jpg",
    "Yıldızlı Gece Galerisi.png",
)

DESTEKLENEN_UZANTILAR = (".jpg", ".jpeg", ".png", ".webp", ".avif")
USER_AGENT = "SanatPusulalariGorselHazirlayici/1.0 (local-tool)"


def _tr_kucuk(metin):
    return (metin or "").replace("İ", "i").replace("I", "ı").lower().strip()


def _guvenli_ad(ad: str) -> str:
    temiz = re.sub(r'[\\/:*?"<>|]+', "_", (ad or "").strip())
    return temiz[:80] or "eser"


def _yildizli_gece_mi(eser_adi, kaynak=""):
    ad_kucuk = _tr_kucuk(eser_adi)
    kaynak_kucuk = _tr_kucuk(kaynak)
    return (
        "yıldızlı gece" in ad_kucuk
        or "yildizli gece" in ad_kucuk
        or "yıldızlıgece" in kaynak_kucuk
        or "yildizligece" in kaynak_kucuk
        or "starry night" in ad_kucuk
    )


def _yildizli_gece_yerel_bul():
    for aday_ad in YILDIZLI_GECE_ADAYLARI:
        for kok in (YEREL_ESER_KLASORU, os.path.join(KLASOR, "assets"), KLASOR):
            tam_yol = os.path.join(kok, aday_ad)
            if os.path.isfile(tam_yol) and os.path.getsize(tam_yol) > 0:
                return tam_yol

    for tarama_klasoru in (
        YEREL_ESER_KLASORU,
        os.path.join(KLASOR, "assets"),
        KLASOR,
    ):
        if os.path.isdir(tarama_klasoru):
            try:
                for dosya in sorted(os.listdir(tarama_klasoru)):
                    d_k = _tr_kucuk(dosya)
                    if ("yıldızlı" in d_k or "yildizli" in d_k) and dosya.lower().endswith(
                        (".webp", ".jpg", ".jpeg", ".png")
                    ):
                        aday_yol = os.path.join(tarama_klasoru, dosya)
                        if os.path.isfile(aday_yol) and os.path.getsize(aday_yol) > 0:
                            return aday_yol
            except OSError:
                pass
    return ""


def _yerel_eser_klasorunde_bul(eser_id=None, eser_adi=""):
    if not os.path.isdir(YEREL_ESER_KLASORU):
        return ""

    harita_yolu = os.path.join(YEREL_ESER_KLASORU, "eslesme_haritasi.json")
    if os.path.isfile(harita_yolu):
        try:
            with open(harita_yolu, "r", encoding="utf-8") as hf:
                harita = json.load(hf)
            if isinstance(harita, dict):
                for anahtar in (str(eser_id or "").strip(), (eser_adi or "").strip()):
                    if anahtar and anahtar in harita:
                        aday = os.path.join(YEREL_ESER_KLASORU, str(harita[anahtar]))
                        if os.path.isfile(aday) and os.path.getsize(aday) > 0:
                            return aday
        except Exception:
            pass

    taban_listesi = []
    if eser_id:
        taban_listesi.append(f"{eser_id}_{_guvenli_ad(eser_adi)}")
        taban_listesi.append(str(eser_id).strip())
    if eser_adi:
        taban_listesi.append(_guvenli_ad(eser_adi))

    try:
        dosyalar = os.listdir(YEREL_ESER_KLASORU)
    except OSError:
        return ""

    for taban in taban_listesi:
        if not taban:
            continue
        for d in dosyalar:
            if d == "eslesme_haritasi.json":
                continue
            kok_ad, uz = os.path.splitext(d)
            if uz.lower() in DESTEKLENEN_UZANTILAR and (
                kok_ad == taban or d.startswith(taban + ".")
            ):
                tam = os.path.join(YEREL_ESER_KLASORU, d)
                if os.path.isfile(tam) and os.path.getsize(tam) > 0:
                    return tam

    ad_kucuk = _tr_kucuk(eser_adi)
    if len(ad_kucuk) >= 4:
        for d in dosyalar:
            if d == "eslesme_haritasi.json":
                continue
            if d.lower().endswith(DESTEKLENEN_UZANTILAR):
                if ad_kucuk in _tr_kucuk(d):
                    tam = os.path.join(YEREL_ESER_KLASORU, d)
                    if os.path.isfile(tam) and os.path.getsize(tam) > 0:
                        return tam

    return ""


def _yerel_dosya_bul(dosya_adi):
    if not dosya_adi:
        return ""
    temiz = str(dosya_adi).strip().replace("\\", "/")
    adaylar = [
        os.path.join(KLASOR, temiz),
        os.path.join(KLASOR, "assets", temiz),
        os.path.join(YEREL_ESER_KLASORU, os.path.basename(temiz)),
        os.path.join(KLASOR, "assets", os.path.basename(temiz)),
    ]
    for yol in adaylar:
        if os.path.isfile(yol) and os.path.getsize(yol) > 0:
            return yol
    if _yildizli_gece_mi("", temiz):
        return _yildizli_gece_yerel_bul()
    return ""


def _orijinal_eseri_bul(eser_id, eser_adi, gorsel_url):
    yerel = _yerel_eser_klasorunde_bul(eser_id, eser_adi)
    if yerel:
        return yerel
    ham = (gorsel_url or "").strip()
    if ham and not ham.lower().startswith(("http://", "https://")):
        return _yerel_dosya_bul(ham)
    if _yildizli_gece_mi(eser_adi, ham):
        return _yildizli_gece_yerel_bul()
    return ""


def _commons_filepath_url(gorsel_url: str) -> str:
    url = (gorsel_url or "").strip()
    if not url.lower().startswith(("http://", "https://")):
        return ""
    parsed = urllib.parse.urlparse(url)
    dosya_adi = urllib.parse.unquote(os.path.basename(parsed.path or ""))
    if not dosya_adi:
        return url
    if "upload.wikimedia.org" in parsed.netloc and "/thumb/" in parsed.path:
        parcalar = parsed.path.split("/")
        if len(parcalar) >= 3:
            dosya_adi = urllib.parse.unquote(parcalar[-2])
    encoded = urllib.parse.quote(dosya_adi.replace(" ", "_"))
    return f"https://commons.wikimedia.org/wiki/Special:FilePath/{encoded}?width=960"


def _indir_gorsel(eser_id, eser_adi, gorsel_url):
    hedef_yol = os.path.join(YEREL_ESER_KLASORU, f"{eser_id}_{_guvenli_ad(eser_adi)}.jpg")
    if os.path.isfile(hedef_yol) and os.path.getsize(hedef_yol) > 0:
        return hedef_yol, False

    indir_url = _commons_filepath_url(gorsel_url)
    if not indir_url:
        return "", False

    os.makedirs(YEREL_ESER_KLASORU, exist_ok=True)
    for deneme in range(2):
        try:
            req = urllib.request.Request(indir_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=25) as resp:
                icerik = resp.read()
            if not icerik:
                return "", False
            with open(hedef_yol, "wb") as f:
                f.write(icerik)
            time.sleep(1)
            return hedef_yol, True
        except HTTPError as e:
            if e.code in (429, 503, 504) and deneme == 0:
                time.sleep(10)
                continue
            return "", False
        except (URLError, OSError):
            return "", False
    return "", False


def _jpeg_kopya_uret(kaynak_yol, hedef_yol, genislik, kalite, yenile=False):
    if os.path.isfile(hedef_yol) and os.path.getsize(hedef_yol) > 0 and not yenile:
        return "zaten_var"

    try:
        with Image.open(kaynak_yol) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "P", "LA"):
                arka = Image.new("RGB", img.size, (37, 31, 33))
                if img.mode == "P":
                    img = img.convert("RGBA")
                alpha = img.split()[-1] if "A" in img.getbands() else None
                arka.paste(img.convert("RGB"), mask=alpha)
                rgb = arka
            else:
                rgb = img.convert("RGB")

            w, h = rgb.size
            if w > genislik and w > 0:
                yeni_h = max(1, int(round(h * (genislik / float(w)))))
                rgb = rgb.resize((genislik, yeni_h), Image.Resampling.LANCZOS)

            os.makedirs(os.path.dirname(hedef_yol), exist_ok=True)
            tmp_yol = hedef_yol + ".tmp"
            rgb.save(tmp_yol, format="JPEG", quality=kalite, optimize=True)
            os.replace(tmp_yol, hedef_yol)
            return "uretildi"
    except Exception:
        tmp_yol = hedef_yol + ".tmp"
        if os.path.isfile(tmp_yol):
            try:
                os.remove(tmp_yol)
            except OSError:
                pass
        return "hata"


def main():
    parser = argparse.ArgumentParser(description="Sanat Pusulası görsel hazırlayıcı")
    parser.add_argument("--yenile", action="store_true", help="Mevcut static görselleri yeniden üret")
    parser.add_argument("--indir", action="store_true", help="Yereli olmayan http görselleri indir")
    args = parser.parse_args()

    veritabanini_olustur()
    os.makedirs(STATIC_ESER_KLASORU, exist_ok=True)
    os.makedirs(STATIC_ARKA_KLASORU, exist_ok=True)

    baglanti = sqlite3.connect(VERITABANI_YOLU)
    cursor = baglanti.cursor()
    try:
        cursor.execute(
            "SELECT id, eser_adi, COALESCE(gorsel_url, '') FROM tablolar ORDER BY rowid ASC"
        )
        kayitlar = cursor.fetchall()
    finally:
        baglanti.close()

    toplam = len(kayitlar)
    kucuk_uretilen = 0
    zaten_olan = 0
    bulunamayan_isimler = []
    okunamayan_isimler = []

    for eser_id, eser_adi, gorsel_url in kayitlar:
        ad = (eser_adi or "").strip() or f"Eser #{eser_id}"
        k_yol = os.path.join(STATIC_ESER_KLASORU, f"{eser_id}_k.jpg")
        b_yol = os.path.join(STATIC_ESER_KLASORU, f"{eser_id}_b.jpg")

        if (
            not args.yenile
            and os.path.isfile(k_yol)
            and os.path.getsize(k_yol) > 0
            and os.path.isfile(b_yol)
            and os.path.getsize(b_yol) > 0
        ):
            zaten_olan += 1
            continue

        kaynak = _orijinal_eseri_bul(eser_id, ad, gorsel_url)
        if (
            not kaynak
            and args.indir
            and (gorsel_url or "").strip().lower().startswith(("http://", "https://"))
        ):
            kaynak, _ = _indir_gorsel(eser_id, ad, gorsel_url)

        if not kaynak:
            bulunamayan_isimler.append(f"{eser_id}: {ad}")
            continue

        durum_k = _jpeg_kopya_uret(kaynak, k_yol, 500, 72, yenile=args.yenile)
        durum_b = _jpeg_kopya_uret(kaynak, b_yol, 960, 80, yenile=args.yenile)

        if durum_k == "hata" or durum_b == "hata":
            okunamayan_isimler.append(f"{eser_id}: {ad} ({os.path.basename(kaynak)})")
            continue

        if durum_k == "zaten_var" and durum_b == "zaten_var":
            zaten_olan += 1
        else:
            kucuk_uretilen += 1

    arka_kaynak = _yerel_dosya_bul(ARKA_PLAN_DOSYASI)
    if arka_kaynak:
        arka_hedef = os.path.join(STATIC_ARKA_KLASORU, "galeri_arka.jpg")
        _jpeg_kopya_uret(arka_kaynak, arka_hedef, 1600, 70, yenile=args.yenile)

    print(f"Toplam eser: {toplam}")
    print(f"Küçük kopyası üretilen: {kucuk_uretilen}")
    print(f"Zaten olan: {zaten_olan}")
    print(f"Orijinali bulunamayan eser sayısı: {len(bulunamayan_isimler)}")
    if bulunamayan_isimler:
        print("Bulunamayanlar:")
        for isim in bulunamayan_isimler:
            print(f"  - {isim}")
    if okunamayan_isimler:
        print("Okunamayan/hatalı dosyalar:")
        for isim in okunamayan_isimler:
            print(f"  - {isim}")


if __name__ == "__main__":
    main()