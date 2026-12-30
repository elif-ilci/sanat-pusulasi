import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

KLASOR = os.path.dirname(os.path.abspath(__file__))
CIKTI_KLASORU = os.path.join(KLASOR, "static", "muzeler")
EKSIK_YOLU = os.path.join(KLASOR, "eksik_muzeler.json")
HARITA_YOLU = os.path.join(KLASOR, "muze_galeri_haritasi.json")
os.makedirs(CIKTI_KLASORU, exist_ok=True)

ADET = 3
HEADERS = {
    "User-Agent": "SanatPusulasiBot/1.0 (https://example.local/sanat-pusulasi; local-dev)",
    "Accept": "application/json",
}

# Elle doğruladığın müzeleri buraya yaz; script asla üzerine yazmaz.
KILITLI_MUZELER = set()

HARIC_DOSYA_KELIMELERI = (
    "plan", "floorplan", "floor_plan", "map", "diagram", "kroki", "layout",
    "exterior", "facade", "outside", "aerial", "satellite", "logo", "coat_of_arms",
    "stamp", "ticket", "sign", "painting", "portrait", "self-portrait",
    "sculpture", "statue", "bust", "relief", "coin", "medal", "drawing", "sketch",
)
IC_MEKAN_KELIMELERI = (
    "interior", "inside", "gallery", "galleries", "hall", "room", "rooms",
    "exhibition", "courtyard", "atrium", "staircase", "ceiling", "wing", "museum_hall",
)

YEDEK_MUZELER = [
    {
        "id": "istanbul_modern",
        "sorgular": [
            "Istanbul Modern interior gallery",
            "Istanbul Museum of Modern Art interior",
        ],
    },
    {
        "id": "louvre",
        "sorgular": [
            "Louvre Museum gallery interior",
            "Grande Galerie Louvre",
            "Musee du Louvre interior",
        ],
    },
]


def _slug(metin: str) -> str:
    s = str(metin or "").strip().lower()
    s = s.translate(str.maketrans({
        "ğ": "g", "ü": "u", "ş": "s", "ı": "i", "ö": "o", "ç": "c",
    }))
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def _dosya_hash(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(65536), b""):
            h.update(parca)
    return h.hexdigest()


def _mevcut_hashleri_topla(rapor: dict) -> set[str]:
    hashler = set()
    if os.path.isdir(CIKTI_KLASORU):
        for ad in os.listdir(CIKTI_KLASORU):
            if ad.endswith(("_b.jpg", "_k.jpg", "_b.webp", "_k.webp", "_b.png", "_k.png", "_galeri_1.jpg", "_galeri_2.jpg", "_galeri_3.jpg", "_galeri_1.png", "_galeri_2.png", "_galeri_3.png", "_galeri_1.webp", "_galeri_2.webp", "_galeri_3.webp")):
                p = os.path.join(CIKTI_KLASORU, ad)
                if os.path.isfile(p) and os.path.getsize(p) > 0:
                    try:
                        hashler.add(_dosya_hash(p))
                    except Exception:
                        pass

    for liste in rapor.values():
        if not isinstance(liste, list):
            continue
        for rel in liste:
            temiz = str(rel).removeprefix("/app/").lstrip("/")
            tam = os.path.join(KLASOR, temiz)
            if os.path.isfile(tam) and os.path.getsize(tam) > 0:
                try:
                    hashler.add(_dosya_hash(tam))
                except Exception:
                    pass
    return hashler


def _mevcut_kaydi_bul(rapor: dict, mid: str) -> list | None:
    if isinstance(rapor.get(mid), list) and rapor[mid]:
        return rapor[mid]
    if mid.startswith("yd_"):
        ham = mid[3:]
        if isinstance(rapor.get(ham), list) and rapor[ham]:
            return rapor[ham]
    return None


def eksik_muze_anahtarlarini_yukle() -> set[str]:
    if not os.path.isfile(EKSIK_YOLU):
        return set()
    try:
        with open(EKSIK_YOLU, "r", encoding="utf-8") as f:
            veri = json.load(f)
        if isinstance(veri, list):
            return {str(x).strip() for x in veri if str(x).strip()}
    except Exception:
        pass
    return set()


def haritayi_guncelle(rapor: dict, mid: str, yeni_yollar: list[str]) -> None:
    mevcut = list(rapor.get(mid) or [])
    for y in yeni_yollar:
        if y and y not in mevcut:
            mevcut.append(y)
    rapor[mid] = mevcut
    with open(HARITA_YOLU, "w", encoding="utf-8") as f:
        json.dump(rapor, f, ensure_ascii=False, indent=2)


def muzeleri_topla() -> list[dict]:
    kayitlar = []
    gorulen = set()

    def ekle(muze_id: str, ad: str, ekstra_sorgular=None):
        mid = str(muze_id or "").strip() or _slug(ad)
        if not mid or mid in gorulen:
            return
        gorulen.add(mid)
        sorgular = []
        for s in (list(ekstra_sorgular or []) + [f"{ad} museum interior"]):
            s_temiz = str(s or "").strip()
            if s_temiz and s_temiz not in sorgular:
                sorgular.append(s_temiz)
        kayitlar.append({"id": mid, "sorgular": sorgular})

    try:
        import muzeler as m_mod  # type: ignore

        tr = getattr(m_mod, "TURKIYE_MUZELERI", None)
        if isinstance(tr, dict):
            for k, v in tr.items():
                ad = v.get("ad") if isinstance(v, dict) else str(k)
                ekle(str(k), ad, [f"{ad} interior", f"{ad} gallery", f"{ad} exhibition"])
        elif isinstance(tr, (list, tuple)):
            for item in tr:
                if isinstance(item, dict):
                    ad = item.get("ad") or item.get("isim") or ""
                    ekle(item.get("id") or _slug(ad), ad, [f"{ad} interior", f"{ad} gallery"])
                else:
                    ekle(_slug(str(item)), str(item), [f"{item} interior"])

        yd = getattr(m_mod, "YURT_DISI_MUZE_META", None)
        if isinstance(yd, dict):
            for k, v in yd.items():
                ad = v.get("ad") if isinstance(v, dict) else str(k)
                sehir = v.get("sehir", "") if isinstance(v, dict) else ""
                ekle(f"yd_{k}", ad, [f"{ad} interior", f"{ad} gallery", f"{ad} {sehir} interior".strip()])
    except Exception:
        pass

    if not kayitlar:
        return YEDEK_MUZELER

    ozel = {m["id"]: m["sorgular"] for m in YEDEK_MUZELER}
    for item in kayitlar:
        if item["id"] in ozel:
            for s in reversed(ozel[item["id"]]):
                if s not in item["sorgular"]:
                    item["sorgular"].insert(0, s)
    return kayitlar


def indir(url: str, hedef_yol: str):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        data = r.read()
    with open(hedef_yol, "wb") as f:
        f.write(data)


def _ic_mekan_puani(title: str, url: str) -> int:
    metin = f"{title} {url}".lower()
    if any(k in metin for k in HARIC_DOSYA_KELIMELERI):
        return -100
    puan = 0
    for k in IC_MEKAN_KELIMELERI:
        if k in metin:
            puan += 10
    return puan


def commons_ara(sorgu: str, limit: int = 12):
    params = urllib.parse.urlencode({
        "action": "query",
        "generator": "search",
        "gsrsearch": f"filetype:bitmap {sorgu}",
        "gsrnamespace": "6",
        "gsrlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|mime",
        "format": "json",
    })
    url = f"https://commons.wikimedia.org/w/api.php?{params}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        payload = json.loads(r.read().decode("utf-8"))

    pages = payload.get("query", {}).get("pages", {})
    sonuclar = []
    for p in pages.values():
        title = p.get("title", "")
        infos = p.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        img_url = info.get("url", "")
        if mime not in ("image/jpeg", "image/webp", "image/png") or not img_url:
            continue
        puan = _ic_mekan_puani(title, img_url)
        if puan < 0:
            continue
        sonuclar.append((puan, img_url, mime))

    sonuclar.sort(key=lambda x: x[0], reverse=True)
    return [(u, m) for _, u, m in sonuclar]


def main():
    rapor = {}
    if os.path.isfile(HARITA_YOLU):
        try:
            with open(HARITA_YOLU, "r", encoding="utf-8") as f:
                eski = json.load(f)
            if isinstance(eski, dict):
                rapor = eski
        except Exception:
            rapor = {}

    eksik_set = eksik_muze_anahtarlarini_yukle()
    global_hashler = _mevcut_hashleri_topla(rapor)
    muzeler = muzeleri_topla()
    print(f"Toplam hedef muze: {len(muzeler)} | Eksik filtre: {len(eksik_set)}")

    for m in muzeler:
        mid = m["id"]
        if mid in KILITLI_MUZELER:
            print(f"{mid}: kilitli (atlandi)")
            continue

        if eksik_set and not ({mid, mid.removeprefix("yd_")} & eksik_set):
            continue

        mevcut = _mevcut_kaydi_bul(rapor, mid)
        if isinstance(mevcut, list) and len(mevcut) >= ADET:
            print(f"{mid}: zaten tamam ({len(mevcut)} gorsel)")
            continue

        adaylar = []
        for sorgu in m["sorgular"]:
            try:
                bulunan = commons_ara(sorgu, limit=ADET * 5)
            except urllib.error.HTTPError as exc:
                print(f"{mid} arama hatasi ({sorgu}): HTTP {exc.code}")
                if exc.code == 429:
                    time.sleep(5)
                continue
            except Exception as exc:
                print(f"{mid} arama hatasi ({sorgu}): {exc}")
                continue
            if bulunan:
                adaylar = bulunan
                break
            time.sleep(0.35)

        kaydedilen = []
        for url, mime in adaylar:
            if len(kaydedilen) >= ADET:
                break
            uzanti = ".webp" if "webp" in mime else (".png" if "png" in mime else ".jpg")
            dosya_adi = f"{mid}_galeri_{len(kaydedilen) + 1}{uzanti}"
            hedef = os.path.join(CIKTI_KLASORU, dosya_adi)
            rel_yol = f"static/muzeler/{dosya_adi}"

            try:
                indir(url, hedef)
                if not os.path.isfile(hedef) or os.path.getsize(hedef) == 0:
                    continue
                h = _dosya_hash(hedef)
                if h in global_hashler:
                    os.remove(hedef)
                    continue
                global_hashler.add(h)
                kaydedilen.append(rel_yol)
                time.sleep(0.35)
            except urllib.error.HTTPError as exc:
                print(f"{mid} indirme hatasi ({url}): HTTP {exc.code}")
                if exc.code == 429:
                    time.sleep(5)
            except Exception as exc:
                print(f"{mid} indirme hatasi ({url}): {exc}")

        if kaydedilen:
            haritayi_guncelle(rapor, mid, kaydedilen)
        print(f"{mid}: {len(kaydedilen)} gorsel")


if __name__ == "__main__":
    main()