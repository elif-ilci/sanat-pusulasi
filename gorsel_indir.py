import json
import os
import re
import sqlite3
import time
from urllib.parse import urlparse
import requests

KLASOR = os.path.dirname(os.path.abspath(__file__))
DB_YOLU = os.path.join(KLASOR, "sanat_pusulasi.db")
JSON_YOLU = os.path.join(KLASOR, "data", "veriler.json")
YEDEK_JSON_YOLU = os.path.join(KLASOR, "veriler.json")
HEDEF_KLASOR = os.path.join(KLASOR, "assets", "eserler_yerel")

BASLIKLAR = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SanatPusulasi/1.0"
}


def guvenli_ad(ad: str) -> str:
    temiz = re.sub(r'[\\/:*?"<>|]+', "_", (ad or "").strip())
    return temiz[:80] or "eser"


def uzanti_bul(url: str, content_type: str = "") -> str:
    ct = (content_type or "").lower()
    if "webp" in ct:
        return ".webp"
    if "png" in ct:
        return ".png"
    if "avif" in ct:
        return ".avif"
    if "jpeg" in ct or "jpg" in ct:
        return ".jpg"

    path = urlparse(url or "").path.lower()
    for ext in (".webp", ".png", ".jpg", ".jpeg", ".avif"):
        if path.endswith(ext):
            return ".jpg" if ext == ".jpeg" else ext
    return ".jpg"


def eser_kaynaklarini_topla():
    kayitlar = []

    if os.path.isfile(DB_YOLU):
        conn = None
        try:
            conn = sqlite3.connect(DB_YOLU)
            cur = conn.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tablolar'")
            if cur.fetchone():
                cur.execute("PRAGMA table_info(tablolar)")
                kolonlar = {row[1] for row in cur.fetchall()}

                ad_kol = "eser_adi" if "eser_adi" in kolonlar else ("ad" if "ad" in kolonlar else None)
                url_kol = "gorsel_url" if "gorsel_url" in kolonlar else ("url" if "url" in kolonlar else None)

                if ad_kol and url_kol:
                    cur.execute(f"SELECT id, {ad_kol}, {url_kol} FROM tablolar")
                    for eid, ad, url in cur.fetchall():
                        if url and str(url).strip().startswith(("http://", "https://")):
                            kayitlar.append((str(eid or ""), str(ad or ""), str(url).strip()))
        finally:
            if conn is not None:
                conn.close()

    json_dosya = JSON_YOLU if os.path.isfile(JSON_YOLU) else (YEDEK_JSON_YOLU if os.path.isfile(YEDEK_JSON_YOLU) else "")
    if not kayitlar and json_dosya:
        try:
            with open(json_dosya, "r", encoding="utf-8") as f:
                veri = json.load(f)
            liste = veri if isinstance(veri, list) else veri.get("eserler", [])
            for idx, item in enumerate(liste, start=1):
                if isinstance(item, dict):
                    url = str(item.get("gorsel_url") or item.get("gorsel") or item.get("url") or "").strip()
                    if url.startswith(("http://", "https://")):
                        ad = str(item.get("eser_adi") or item.get("ad") or item.get("baslik") or f"eser_{idx}")
                        eid = str(item.get("id") or idx)
                        kayitlar.append((eid, ad, url))
        except Exception as e:
            print(f"JSON okuma uyarısı: {e}")

    return kayitlar


def gorselleri_indir():
    os.makedirs(HEDEF_KLASOR, exist_ok=True)
    kayitlar = eser_kaynaklarini_topla()

    if not kayitlar:
        print("İndirilecek http/https görsel URL'si bulunamadı. (DB/JSON kolon adlarını kontrol edelim.)")
        return

    print(f"Toplam {len(kayitlar)} adet eser URL'si bulundu. İndirme başlıyor...")
    basarili = 0
    hatali = 0
    eslesme_haritasi = {}

    with requests.Session() as oturum:
        oturum.headers.update(BASLIKLAR)
        for eid, ad, url in kayitlar:
            taban = f"{eid}_{guvenli_ad(ad)}" if eid else guvenli_ad(ad)
            mevcut = [
                f for f in os.listdir(HEDEF_KLASOR)
                if f.startswith(taban + ".") and os.path.getsize(os.path.join(HEDEF_KLASOR, f)) > 0
            ]
            if mevcut:
                eslesme_haritasi[eid or ad] = mevcut[0]
                basarili += 1
                continue

            try:
                yanit = None
                for deneme in range(3):
                    yanit = oturum.get(url, timeout=15)
                    if yanit.status_code == 429:
                        bekleme = int(yanit.headers.get("Retry-After", 6 + deneme * 5))
                        print(f"[BEKLEME 429] {ad or eid} -> {bekleme} sn bekleniyor...")
                        time.sleep(max(3, min(bekleme, 25)))
                        continue
                    break

                if yanit is None:
                    raise ValueError("Yanıt alınamadı")
                yanit.raise_for_status()
                if not yanit.content or len(yanit.content) < 500:
                    raise ValueError("Boş veya çok küçük dosya döndü")

                uzanti = uzanti_bul(url, yanit.headers.get("Content-Type", ""))
                dosya_adi = f"{taban}{uzanti}"
                tam_yol = os.path.join(HEDEF_KLASOR, dosya_adi)

                with open(tam_yol, "wb") as out:
                    out.write(yanit.content)

                eslesme_haritasi[eid or ad] = dosya_adi
                basarili += 1
                print(f"[OK] {dosya_adi}")
                time.sleep(1.2)
            except Exception as exc:
                hatali += 1
                print(f"[HATA] {ad or eid} -> {exc}")
                time.sleep(1.5)

    harita_yolu = os.path.join(HEDEF_KLASOR, "eslesme_haritasi.json")
    with open(harita_yolu, "w", encoding="utf-8") as hf:
        json.dump(eslesme_haritasi, hf, ensure_ascii=False, indent=2)

    print(f"\nTamamlandı -> Başarılı: {basarili}, Hatalı: {hatali}")
    print(f"Kayıt klasörü: {HEDEF_KLASOR}")


if __name__ == "__main__":
    gorselleri_indir()