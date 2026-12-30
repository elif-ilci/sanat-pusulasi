import argparse
import json
import os
import re
import sqlite3
from PIL import Image, ImageOps

from muzeler import KLASOR, MUZE_GORSEL_DOSYALARI, VERITABANI_YOLU

STATIC_MUZE_KLASORU = os.path.join(KLASOR, "static", "muzeler")
STATIC_ESER_KLASORU = os.path.join(KLASOR, "static", "eserler")
STATIC_ARKA_KLASORU = os.path.join(KLASOR, "static", "arka")
GALERI_PY_YOLU = os.path.join(KLASOR, "galeri.py")
ESLESME_HARITASI_YOLU = os.path.join(KLASOR, "eslesme_haritasi.json")


def _guvenli_ad(metin: str) -> str:
    s = str(metin or "").strip().lower()
    s = s.translate(str.maketrans({
        "ğ": "g", "ü": "u", "ş": "s", "ı": "i", "ö": "o", "ç": "c",
    }))
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def _orijinal_muze_dosyasi_bul(dosya_adi: str) -> str:
    if not dosya_adi:
        return ""
    temiz = str(dosya_adi).strip().replace("\\", "/")
    adaylar = [
        os.path.join(KLASOR, "assets", temiz),
        os.path.join(KLASOR, "assets", os.path.basename(temiz)),
        os.path.join(KLASOR, temiz),
    ]
    for yol in adaylar:
        if os.path.isfile(yol):
            return yol
    return ""


def _jpeg_kaydet(kaynak_yol: str, hedef_yol: str, genislik: int, kalite: int) -> str:
    os.makedirs(os.path.dirname(hedef_yol), exist_ok=True)
    with Image.open(kaynak_yol) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "P", "LA"):
            fon = Image.new("RGB", im.size, (20, 16, 14))
            alpha = im.convert("RGBA")
            fon.paste(alpha, mask=alpha.split()[3])
            im = fon
        elif im.mode != "RGB":
            im = im.convert("RGB")
        if im.width > genislik:
            oran = genislik / float(im.width)
            yukseklik = max(1, int(round(im.height * oran)))
            im = im.resize((genislik, yukseklik), Image.Resampling.LANCZOS)
        im.save(hedef_yol, format="JPEG", quality=kalite, optimize=True)
    return "uretilen"


def _eslesme_haritasi_yukle() -> dict:
    if not os.path.isfile(ESLESME_HARITASI_YOLU):
        return {}
    try:
        with open(ESLESME_HARITASI_YOLU, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _yerel_eser_dosyasi_bul(eser_id: int, eser_adi: str, gorsel_url: str, harita: dict) -> str:
    uzantilar = (".jpg", ".jpeg", ".png", ".webp", ".avif")
    klasor_adaylari = [
        os.path.join(KLASOR, "assets", "eserler"),
        os.path.join(KLASOR, "eserler"),
        os.path.join(KLASOR, "assets"),
    ]

    # 1) eslesme_haritasi.json
    for anahtar in (str(eser_id), eser_adi):
        eslenen = harita.get(anahtar)
        if isinstance(eslenen, str) and eslenen.strip():
            yol = _orijinal_muze_dosyasi_bul(eslenen)
            if yol:
                return yol

    # 2) {id}_{_guvenli_ad(eser_adi)}
    guvenli = _guvenli_ad(eser_adi)
    if guvenli:
        for kl in klasor_adaylari:
            if not os.path.isdir(kl):
                continue
            for uz in uzantilar:
                yol = os.path.join(kl, f"{eser_id}_{guvenli}{uz}")
                if os.path.isfile(yol):
                    return yol

    # 3) yerel gorsel_url
    ham = (gorsel_url or "").strip()
    if ham and not ham.startswith(("http://", "https://", "data:")):
        yol = _orijinal_muze_dosyasi_bul(ham)
        if yol:
            return yol

    return ""


def main():
    parser = argparse.ArgumentParser(description="Müze, eser ve arka plan JPEG türevlerini üretir.")
    parser.add_argument("--yenile", action="store_true", help="Var olan çıktıları yeniden üretir.")
    args = parser.parse_args()

    uretilen, mevcut, bulunamayan, okunamayan = [], [], [], []

    # 1) Müze görselleri
    for anahtar, dosya_adi in MUZE_GORSEL_DOSYALARI.items():
        kaynak = _orijinal_muze_dosyasi_bul(dosya_adi)
        if not kaynak:
            bulunamayan.append(f"muze:{anahtar} ({dosya_adi})")
            continue
        hedefler = [
            (os.path.join(STATIC_MUZE_KLASORU, f"{anahtar}_k.jpg"), 360, 70),
            (os.path.join(STATIC_MUZE_KLASORU, f"{anahtar}_b.jpg"), 900, 78),
        ]
        for hedef, genislik, kalite in hedefler:
            if os.path.isfile(hedef) and not args.yenile:
                mevcut.append(os.path.relpath(hedef, KLASOR))
                continue
            try:
                _jpeg_kaydet(kaynak, hedef, genislik, kalite)
                uretilen.append(os.path.relpath(hedef, KLASOR))
            except Exception as exc:
                okunamayan.append(f"{os.path.relpath(hedef, KLASOR)} -> {exc}")

    # 2) Eser kart görselleri (tablolar)
    if os.path.isfile(VERITABANI_YOLU):
        harita = _eslesme_haritasi_yukle()
        conn = sqlite3.connect(VERITABANI_YOLU)
        try:
            cur = conn.cursor()
            cur.execute("SELECT id, eser_adi, COALESCE(gorsel_url, '') FROM tablolar ORDER BY rowid ASC")
            satirlar = cur.fetchall()
        finally:
            conn.close()

        for eid, ad, gorsel_url in satirlar:
            eid_int = int(eid or 0)
            if eid_int <= 0:
                continue
            kaynak = _yerel_eser_dosyasi_bul(eid_int, ad or "", gorsel_url or "", harita)
            if not kaynak:
                continue
            hedef = os.path.join(STATIC_ESER_KLASORU, f"{eid_int}_k.jpg")
            if os.path.isfile(hedef) and not args.yenile:
                mevcut.append(os.path.relpath(hedef, KLASOR))
                continue
            try:
                _jpeg_kaydet(kaynak, hedef, 500, 72)
                uretilen.append(os.path.relpath(hedef, KLASOR))
            except Exception as exc:
                okunamayan.append(f"{os.path.relpath(hedef, KLASOR)} -> {exc}")

    # 3) Arka plan
    arka_kaynak = _orijinal_muze_dosyasi_bul("galeri.png")
    arka_hedef = os.path.join(STATIC_ARKA_KLASORU, "galeri_arka.jpg")
    if not arka_kaynak:
        bulunamayan.append("arka:galeri.png")
    elif os.path.isfile(arka_hedef) and not args.yenile:
        mevcut.append(os.path.relpath(arka_hedef, KLASOR))
    else:
        try:
            _jpeg_kaydet(arka_kaynak, arka_hedef, 1600, 70)
            uretilen.append(os.path.relpath(arka_hedef, KLASOR))
        except Exception as exc:
            okunamayan.append(f"{os.path.relpath(arka_hedef, KLASOR)} -> {exc}")

    print(f"Üretilen ({len(uretilen)}): {uretilen}")
    print(f"Zaten olan ({len(mevcut)}): {mevcut}")
    print(f"Orijinali bulunamayan ({len(bulunamayan)}): {bulunamayan}")
    if okunamayan:
        print(f"Okunamayan ({len(okunamayan)}): {okunamayan}")
        print("Not: .avif dosyaları için 'pillow-avif-plugin' kurulması gerekebilir.")


if __name__ == "__main__":
    main()