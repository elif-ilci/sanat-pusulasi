import base64
import html
import json
import os
import re
import sqlite3
import time
import streamlit as st
import streamlit.components.v1 as components
from veritabani import KLASOR, VERITABANI_YOLU, veritabanini_olustur

ARKA_PLAN_DOSYASI = "galeri.png"
YEREL_ESER_KLASORU = os.path.join(KLASOR, "assets", "eserler_yerel")
YILDIZLI_GECE_ADAYLARI = (
    "yıldızlıgece.webp",
    "yildizligece.webp",
    "Yıldızlı Gece Galerisi.webp",
    "Yıldızlı Gece Galerisi.jpg",
    "Yıldızlı Gece Galerisi.png",
)
SAYFA_BASI_ESER = 6

YEDEK_GORSEL_URL = {
    "yildizli_gece": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ea/"
        "Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg/960px-"
        "Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg"
    ),
    "niluferler": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/a/aa/"
        "Claude_Monet_-_Water_Lilies_-_1906%2C_Ryerson.jpg/960px-"
        "Claude_Monet_-_Water_Lilies_-_1906%2C_Ryerson.jpg"
    ),
    "buyuk_dalga": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0a/"
        "The_Great_Wave_off_Kanagawa.jpg/960px-"
        "The_Great_Wave_off_Kanagawa.jpg"
    ),
    "aycicekleri": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/4/46/"
        "Vincent_Willem_van_Gogh_127.jpg/960px-"
        "Vincent_Willem_van_Gogh_127.jpg"
    ),
}

KALDIRILACAK_ESER_ADLARI = {
    "havva",
    "i. alfonso d'este portresi",
    "alfonso d'este portresi",
    "recanati çokkanatlısı",
    "recanati cokkanatlisi",
    "uyuyan venüs",
    "uyuyan venus",
    "muzaffer aşk",
    "muzaffer ask",
    "kır konseri",
    "kir konseri",
    "san zaccaria altar panosu",
    "northbrook madonnası",
    "northbrook madonnasi",
    "madonna delle grazie",
    "bridgewater meryemi",
    "colonna meryemi",
    "connestabile madonnası",
    "connestabile madonnasi",
    "türk hamamı",
    "turk hamami",
    "çıplak maya",
    "ciplak maya",
    "ansidei meryemi",
    "üç cazibe",
    "uc cazibe",
    "alba meryemi",
    "defin töreni (michelangelo)",
    "defin toreni (michelangelo)",
    "defin töreni",
    "defin toreni",
    "granduca meryemi",
    "rhone üzerinde yıldızlı gece",
    "rhone uzerinde yildizli gece",
}

EKLENECEK_ESERLER = [
    {
        "eser_adi": "Nilüferler",
        "sanatci": "Claude Monet",
        "yapilis_yili": "1906",
        "akim": "Empresyonizm",
        "muze": "Özel Koleksiyon",
        "gorsel_url": "niluferler.jpg",
        "yedek_anahtar": "niluferler",
        "aciklama": (
            "Claude Monet'nin Giverny bahçesindeki nilüfer göletini ışık ve"
            " yansımalarla ele aldığı empresyonist başyapıtlarından biridir."
        ),
    },
    {
        "eser_adi": "Büyük Dalga",
        "sanatci": "Katsushika Hokusai",
        "yapilis_yili": "1831",
        "akim": "Modern Sanat",
        "muze": "Özel Koleksiyon",
        "gorsel_url": "buyuk_dalga.jpg",
        "yedek_anahtar": "buyuk_dalga",
        "aciklama": (
            "Katsushika Hokusai'nin Kanagawa açıklarındaki dev dalgayı ve arka"
            " plandaki Fuji Dağı'nı betimleyen ünlü ahşap baskı eseridir."
        ),
    },
    {
        "eser_adi": "Ayçiçekleri",
        "sanatci": "Vincent van Gogh",
        "yapilis_yili": "1888",
        "akim": "Post-Empresyonizm",
        "muze": "Van Gogh Müzesi",
        "gorsel_url": "aycicekleri.jpg",
        "yedek_anahtar": "aycicekleri",
        "aciklama": (
            "Vincent van Gogh'un canlı sarı tonları ve kalın fırça darbeleriyle"
            " öne çıkan simgesel natürmort serisindendir."
        ),
    },
]

TUM_AKIMLAR = [
    "Antik Sanat",
    "Erken Hristiyan ve Bizans Sanatı",
    "Romanesk Sanat",
    "Gotik Sanat",
    "Rönesans",
    "Maniyerizm",
    "Barok",
    "Rokoko",
    "Neoklasisizm",
    "Romantizm",
    "Realizm",
    "Empresyonizm",
    "İzlenimcilik",
    "Post-Empresyonizm",
    "Noktacılık",
    "Sembolizm",
    "Art Nouveau",
    "Fovizm",
    "Ekspresyonizm",
    "Kübizm",
    "Fütürizm",
    "Dadaizm",
    "Sürrealizm",
    "Konstrüktivizm",
    "De Stijl",
    "Soyut Ekspresyonizm",
    "Op Art",
    "Pop Art",
    "Minimalizm",
    "Kavramsal Sanat",
    "Performans ve Enstalasyon Sanatı",
    "Postmodernizm",
    "Dijital/Yeni Medya Sanatı",
    "Modern Sanat",
]

HATALI_MUZELER = {
    "bilinmiyor",
    "bilinmeyen",
    "unknown",
    "diger",
    "diğer",
    "sanat pusulası koleksiyonu",
    "sanat pusulasi koleksiyonu",
    "müze koleksiyonu",
    "muze koleksiyonu",
}


def _tr_kucuk(metin):
    return (metin or "").replace("İ", "i").replace("I", "ı").lower().strip()


def _guvenli_ad(ad: str) -> str:
    temiz = re.sub(r'[\\/:*?"<>|]+', "_", (ad or "").strip())
    return temiz[:80] or "eser"


def _muze_adi_duzelt(muze_adi, varsayilan="Özel Koleksiyon"):
    temiz = " ".join(html.unescape(muze_adi or "").split()).strip()
    if not temiz:
        return varsayilan
    kucuk = _tr_kucuk(temiz)
    if (
        kucuk in HATALI_MUZELER
        or temiz.lower().startswith(("http://", "https://"))
        or any(k in kucuk for k in ("www.", "wikidata", "genid", ".well-known"))
    ):
        return varsayilan
    return temiz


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


@st.cache_resource(show_spinner=False)
def _yerel_eser_indeksi_olustur(klasor_yolu: str):
    harita_exact = {}
    harita_tr = {}
    harita_yolu = os.path.join(klasor_yolu, "eslesme_haritasi.json")
    if os.path.isfile(harita_yolu):
        try:
            with open(harita_yolu, "r", encoding="utf-8") as hf:
                ham = json.load(hf)
            if isinstance(ham, dict):
                for k, v in ham.items():
                    ks = str(k or "").strip()
                    vs = str(v or "").strip()
                    if ks and vs:
                        harita_exact[ks] = vs
                        harita_tr[_tr_kucuk(ks)] = vs
        except Exception:
            pass

    dosyalar = []
    kok_haritasi = {}
    tr_dosyalar = []
    if os.path.isdir(klasor_yolu):
        try:
            for d in sorted(os.listdir(klasor_yolu)):
                if d == "eslesme_haritasi.json":
                    continue
                tam = os.path.join(klasor_yolu, d)
                if not os.path.isfile(tam):
                    continue
                dosyalar.append(d)
                kok_ad, uz = os.path.splitext(d)
                uz_k = uz.lower()
                if uz_k in (".jpg", ".jpeg", ".png", ".webp", ".avif"):
                    kok_haritasi.setdefault(kok_ad, []).append(d)
                    tr_dosyalar.append((d, _tr_kucuk(d), uz_k))
        except OSError:
            pass

    return {
        "harita_exact": harita_exact,
        "harita_tr": harita_tr,
        "dosyalar": dosyalar,
        "kok_haritasi": kok_haritasi,
        "tr_dosyalar": tr_dosyalar,
    }


def _yerel_eser_klasorunde_bul(eser_id=None, eser_adi=""):
    if not os.path.isdir(YEREL_ESER_KLASORU):
        return ""

    indeks = _yerel_eser_indeksi_olustur(YEREL_ESER_KLASORU)

    for anahtar in (str(eser_id or "").strip(), (eser_adi or "").strip()):
        if not anahtar:
            continue
        dosya_adi = indeks["harita_exact"].get(anahtar) or indeks["harita_tr"].get(
            _tr_kucuk(anahtar)
        )
        if dosya_adi:
            aday = os.path.join(YEREL_ESER_KLASORU, dosya_adi)
            if os.path.isfile(aday) and os.path.getsize(aday) > 0:
                return aday

    taban_listesi = []
    if eser_id:
        taban_listesi.append(f"{eser_id}_{_guvenli_ad(eser_adi)}")
        taban_listesi.append(str(eser_id).strip())
    if eser_adi:
        taban_listesi.append(_guvenli_ad(eser_adi))

    for taban in taban_listesi:
        if not taban:
            continue
        for d in indeks["kok_haritasi"].get(taban, ()):
            tam = os.path.join(YEREL_ESER_KLASORU, d)
            if os.path.isfile(tam) and os.path.getsize(tam) > 0:
                return tam
        prefix = taban + "."
        for d in indeks["dosyalar"]:
            if d.startswith(prefix) and os.path.splitext(d)[1].lower() in (
                ".jpg",
                ".jpeg",
                ".png",
                ".webp",
                ".avif",
            ):
                tam = os.path.join(YEREL_ESER_KLASORU, d)
                if os.path.isfile(tam) and os.path.getsize(tam) > 0:
                    return tam

    ad_kucuk = _tr_kucuk(eser_adi)
    if len(ad_kucuk) >= 4:
        for d, d_kucuk, _ in indeks["tr_dosyalar"]:
            if ad_kucuk in d_kucuk:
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


@st.cache_data(show_spinner=False)
def _dosya_b64_cached(yol: str) -> str:
    if not yol or not os.path.isfile(yol):
        return ""
    with open(yol, "rb") as f:
        return base64.b64encode(f.read()).decode()


def resim_b64(dosya_adi):
    yol = _yerel_dosya_bul(dosya_adi)
    return _dosya_b64_cached(yol) if yol else ""


def _dosya_data_uri(dosya_adi):
    yol = _yerel_dosya_bul(dosya_adi)
    if not yol:
        return ""
    b64 = _dosya_b64_cached(yol)
    if not b64:
        return ""
    uzanti = os.path.splitext(yol)[1].lower()
    if uzanti == ".png":
        mime = "image/png"
    elif uzanti == ".webp":
        mime = "image/webp"
    else:
        mime = "image/jpeg"
    return f"data:{mime};base64,{b64}"


def _yedek_gorsel_coz(eser_adi="", kaynak=""):
    ad_k = _tr_kucuk(eser_adi)
    kay_k = _tr_kucuk(kaynak)
    if _yildizli_gece_mi(eser_adi, kaynak):
        return YEDEK_GORSEL_URL["yildizli_gece"]
    if "nilüfer" in ad_k or "nilufer" in ad_k or "niluferler" in kay_k:
        return YEDEK_GORSEL_URL["niluferler"]
    if "büyük dalga" in ad_k or "buyuk dalga" in ad_k or "buyuk_dalga" in kay_k:
        return YEDEK_GORSEL_URL["buyuk_dalga"]
    if "ayçiçek" in ad_k or "aycicek" in ad_k or "aycicekleri" in kay_k:
        return YEDEK_GORSEL_URL["aycicekleri"]
    return ""


def _gorsel_etiketi(
    kaynak, stil="", baslik="", gorsel_haritasi=None, fit="contain"
):
    temiz = (kaynak or "").strip()
    guvenli_baslik = html.escape(baslik or "Sanat Eseri")
    harita = gorsel_haritasi or {}

    yedek_src = ""
    if _yildizli_gece_mi(baslik, temiz) and harita.get("__yildizli_gece__"):
        yedek_src = harita["__yildizli_gece__"]

    src = ""
    if _yildizli_gece_mi(baslik, temiz) and yedek_src:
        src = yedek_src
    elif temiz in harita:
        src = harita[temiz]
    elif (
        temiz.startswith("/")
        or temiz.startswith("http://")
        or temiz.startswith("https://")
        or temiz.startswith("data:")
    ):
        src = temiz
    else:
        src = _dosya_data_uri(temiz)

    if not src:
        src = _yedek_gorsel_coz(baslik, temiz)

    fallback_url = _yedek_gorsel_coz(baslik, temiz)
    fallback_attr = (
        f' data-fallback="{html.escape(fallback_url, quote=True)}"'
        if fallback_url and fallback_url != src
        else ""
    )
    onerror_kod = (
        "if(this.dataset.fallback && this.src !== this.dataset.fallback){"
        "this.src=this.dataset.fallback;"
        "}else{"
        "this.style.display='none';"
        "if(this.nextElementSibling){this.nextElementSibling.style.display='flex';}"
        "}"
    )

    object_fit = "cover" if fit == "cover" else "contain"

    if src:
        guvenli_src = html.escape(src, quote=True)
        return (
            f'<div style="{stil} position:relative; overflow:hidden;'
            ' background:#251f21;">'
            f'<img src="{guvenli_src}" alt="{guvenli_baslik}"{fallback_attr} '
            f'style="width:100%; height:100%; object-fit:{object_fit};'
            ' object-position:center top; background:#251f21; display:block;" '
            f'onerror="{html.escape(onerror_kod, quote=True)}">'
            '<div style="display:none; width:100%; height:100%;'
            ' align-items:center; justify-content:center; color:#d9b088;'
            ' font-size:26px;">🖼️</div>'
            "</div>"
        )

    return (
        f'<div style="{stil} display:flex; align-items:center;'
        ' justify-content:center; background:#251f21; color:#d9b088;'
        ' font-size:28px;">🖼️</div>'
    )


def _kisa_cumle_kirp(cumle, max_uzunluk=58):
    s = re.sub(r"\s+", " ", (cumle or "")).strip()
    if not s:
        return ""
    s = re.sub(r"[.!?…]+$", "", s).strip()
    s = re.sub(
        r"\s+(olan|eden|yapan|veren|alan|kılan|için|ile|ve|veya|ama|fakat|ancak|arasında|üzerinde|boyunca|göre|kadar|bir|bu|şu|o)$",
        "",
        s,
        flags=re.IGNORECASE,
    ).strip()
    if len(s) > max_uzunluk:
        kisa = s[:max_uzunluk].rsplit(" ", 1)[0].strip()
        kisa = re.sub(
            r"\s+(olan|eden|yapan|veren|alan|kılan|için|ile|ve|veya|ama|fakat|ancak|arasında|üzerinde|boyunca|göre|kadar|bir|bu|şu|o)$",
            "",
            kisa,
            flags=re.IGNORECASE,
        ).strip()
        s = kisa if kisa else s[:max_uzunluk].strip()
    s = re.sub(r"[,;:]+$", "", s).strip()
    return f"{s}." if s else ""


def _iki_cumle_ozetle(metin: str, eser_adi="", sanatci="", akim="") -> str:
    temiz = re.sub(r"\s+", " ", (metin or "")).strip()
    parcalar = (
        [c.strip() for c in re.split(r"(?<=[.!?…])\s+", temiz) if c.strip()]
        if temiz
        else []
    )
    c1 = _kisa_cumle_kirp(parcalar[0], 58) if len(parcalar) >= 1 else ""
    c2 = _kisa_cumle_kirp(parcalar[1], 58) if len(parcalar) >= 2 else ""

    ad = (eser_adi or "Eser").strip()
    san = (sanatci or "").strip()
    ak = (akim or "").strip()

    if not c1:
        if san and ak:
            c1 = _kisa_cumle_kirp(f"{san} imzalı {ak} eseridir", 58)
        elif san:
            c1 = _kisa_cumle_kirp(f"{san} tarafından üretilmiştir", 58)
        else:
            c1 = _kisa_cumle_kirp(f"{ad}, seçkin bir eserdir", 58)

    if not c2:
        if ak:
            c2 = _kisa_cumle_kirp(f"{ak} anlayışını yansıtır", 58)
        else:
            c2 = _kisa_cumle_kirp("Biçim ve renk dengesi öne çıkar", 58)

    return f"{c1} {c2}".strip()


def _akimi_turkcelestir(akim):
    deger = (akim or "").strip()
    if not deger:
        return ""
    kucuk = deger.lower()
    eslesmeler = {
        "renaissance": "Rönesans",
        "high renaissance": "Rönesans",
        "early renaissance": "Rönesans",
        "impressionism": "Empresyonizm",
        "izlenimcilik": "İzlenimcilik",
        "post-impressionism": "Post-Empresyonizm",
        "pointillism": "Noktacılık",
        "neo-impressionism": "Noktacılık",
        "surrealism": "Sürrealizm",
        "baroque": "Barok",
        "rococo": "Rokoko",
        "neoclassicism": "Neoklasisizm",
        "romanticism": "Romantizm",
        "realism": "Realizm",
        "mannerism": "Maniyerizm",
        "cubism": "Kübizm",
        "expressionism": "Ekspresyonizm",
        "fauvism": "Fovizm",
        "symbolism": "Sembolizm",
        "art nouveau": "Art Nouveau",
        "futurism": "Fütürizm",
        "dada": "Dadaizm",
        "dadaism": "Dadaizm",
        "constructivism": "Konstrüktivizm",
        "de stijl": "De Stijl",
        "abstract expressionism": "Soyut Ekspresyonizm",
        "op art": "Op Art",
        "pop art": "Pop Art",
        "minimalism": "Minimalizm",
        "conceptual art": "Kavramsal Sanat",
        "performance art": "Performans ve Enstalasyon Sanatı",
        "installation art": "Performans ve Enstalasyon Sanatı",
        "postmodernism": "Postmodernizm",
        "digital art": "Dijital/Yeni Medya Sanatı",
        "new media art": "Dijital/Yeni Medya Sanatı",
        "gothic": "Gotik Sanat",
        "romanesque": "Romanesk Sanat",
        "byzantine": "Erken Hristiyan ve Bizans Sanatı",
        "ancient art": "Antik Sanat",
        "modernism": "Modern Sanat",
        "modern art": "Modern Sanat",
    }
    if kucuk in eslesmeler:
        return eslesmeler[kucuk]
    if deger in TUM_AKIMLAR or deger == "Empresyonizm":
        return deger
    return deger


def _eklenecek_eserleri_veritabanina_ekle(cursor):
    try:
        cursor.execute("PRAGMA table_info(tablolar)")
        tablo_kolonlari = {row[1] for row in cursor.fetchall()}
        cursor.execute("PRAGMA table_info(sanatcilar)")
        sanatci_kolonlari = {row[1] for row in cursor.fetchall()}
    except sqlite3.OperationalError:
        return

    if "eser_adi" not in tablo_kolonlari:
        return

    for item in EKLENECEK_ESERLER:
        eser_adi = item["eser_adi"].strip()
        if _tr_kucuk(eser_adi) in KALDIRILACAK_ESER_ADLARI:
            continue

        cursor.execute(
            "SELECT id FROM tablolar WHERE LOWER(TRIM(eser_adi)) = LOWER(TRIM(?))",
            (eser_adi,),
        )
        if cursor.fetchone():
            continue

        sanatci_id = None
        if "sanatci_id" in tablo_kolonlari and "isim" in sanatci_kolonlari:
            cursor.execute(
                "SELECT id FROM sanatcilar WHERE LOWER(TRIM(isim)) = LOWER(TRIM(?))",
                (item["sanatci"],),
            )
            s_row = cursor.fetchone()
            if s_row:
                sanatci_id = s_row[0]
            else:
                cursor.execute(
                    "INSERT INTO sanatcilar (isim) VALUES (?)", (item["sanatci"],)
                )
                sanatci_id = cursor.lastrowid

        kolonlar = ["eser_adi"]
        degerler = [eser_adi]

        if "sanatci_id" in tablo_kolonlari and sanatci_id is not None:
            kolonlar.append("sanatci_id")
            degerler.append(sanatci_id)
        if "yapilis_yili" in tablo_kolonlari:
            kolonlar.append("yapilis_yili")
            degerler.append(item["yapilis_yili"])
        if "akim" in tablo_kolonlari:
            kolonlar.append("akim")
            degerler.append(item["akim"])
        if "muze" in tablo_kolonlari:
            kolonlar.append("muze")
            degerler.append(_muze_adi_duzelt(item["muze"]))
        if "gorsel_url" in tablo_kolonlari:
            kolonlar.append("gorsel_url")
            degerler.append(item["gorsel_url"])
        if "aciklama" in tablo_kolonlari:
            kolonlar.append("aciklama")
            degerler.append(item["aciklama"])

        placeholders = ", ".join(["?"] * len(kolonlar))
        cursor.execute(
            f"INSERT INTO tablolar ({', '.join(kolonlar)}) VALUES ({placeholders})",
            degerler,
        )


@st.cache_data(show_spinner=False)
def _eserleri_veritabanindan_oku_cached(db_yol: str, db_mtime: float):
    baglanti = sqlite3.connect(db_yol)
    cursor = baglanti.cursor()

    try:
        _eklenecek_eserleri_veritabanina_ekle(cursor)
        baglanti.commit()
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("""
            SELECT
                t.id,
                t.eser_adi,
                COALESCE(s.isim, 'Bilinmeyen Sanatçı') AS sanatci_adi,
                COALESCE(t.yapilis_yili, '') AS yapilis_yili,
                COALESCE(t.akim, '') AS akim,
                COALESCE(t.muze, 'Özel Koleksiyon') AS muze,
                COALESCE(t.gorsel_url, '') AS gorsel_url,
                COALESCE(t.aciklama, '') AS aciklama,
                COALESCE(t.yorum, '') AS yorum
            FROM tablolar t
            LEFT JOIN sanatcilar s ON t.sanatci_id = s.id
            ORDER BY t.rowid ASC
        """)
        satirlar = cursor.fetchall()
    except sqlite3.OperationalError:
        cursor.execute("""
            SELECT
                t.id,
                t.eser_adi,
                COALESCE(s.isim, 'Bilinmeyen Sanatçı') AS sanatci_adi,
                COALESCE(t.yapilis_yili, '') AS yapilis_yili,
                '' AS akim,
                COALESCE(t.muze, 'Özel Koleksiyon') AS muze,
                '' AS gorsel_url,
                '' AS aciklama,
                '' AS yorum
            FROM tablolar t
            LEFT JOIN sanatcilar s ON t.sanatci_id = s.id
            ORDER BY t.rowid ASC
        """)
        satirlar = cursor.fetchall()
    finally:
        baglanti.close()

    yildizli_yol = _yildizli_gece_yerel_bul()
    yildizli_dosya_adi = os.path.basename(yildizli_yol) if yildizli_yol else ""
    static_eser_kok = os.path.join(KLASOR, "static", "eserler")

    eserler = []
    for idx, satir in enumerate(satirlar, start=1):
        eser_id, ad, sanatci, yil, akim, muze, gorsel_url, aciklama, yorum = satir
        gercek_id = int(eser_id) if eser_id and int(eser_id) > 0 else idx
        eser_adi_temiz = (ad or "İsimsiz Sanat Eseri").strip()
        if _tr_kucuk(eser_adi_temiz) in KALDIRILACAK_ESER_ADLARI:
            continue

        sanatci_temiz = (sanatci or "Bilinmeyen Sanatçı").strip()
        yil_ham = str(yil).strip() if yil else ""
        yil_temiz = yil_ham if yil_ham else "Tarih belirtilmemiş"
        akim_temiz = _akimi_turkcelestir(akim)
        muze_temiz = _muze_adi_duzelt(muze)
        yorum_temiz = (yorum or "").strip()
        ham_aciklama = (
            yorum_temiz
            if yorum_temiz
            else (
                aciklama.strip()
                if aciklama and aciklama.strip()
                else (
                    f"{eser_adi_temiz}, {sanatci_temiz} tarafından "
                    f"({yil_temiz}) {akim_temiz} yaklaşımıyla üretilmiştir."
                )
            )
        )
        aciklama_temiz = _iki_cumle_ozetle(
            ham_aciklama, eser_adi_temiz, sanatci_temiz, akim_temiz
        )

        ham_gorsel = (gorsel_url or "").strip().replace("width=600", "width=500")
        yedek_url = _yedek_gorsel_coz(eser_adi_temiz, ham_gorsel)
        yerel_indirilen_yol = _yerel_eser_klasorunde_bul(gercek_id, eser_adi_temiz)

        if _yildizli_gece_mi(eser_adi_temiz, ham_gorsel) and yildizli_dosya_adi:
            dosya_anahtari = yildizli_dosya_adi
        elif yerel_indirilen_yol:
            dosya_anahtari = os.path.relpath(yerel_indirilen_yol, KLASOR).replace(
                "\\", "/"
            )
        elif ham_gorsel and _yerel_dosya_bul(ham_gorsel):
            dosya_anahtari = ham_gorsel.replace("\\", "/").lstrip("/")
        elif ham_gorsel.startswith("http://") or ham_gorsel.startswith("https://"):
            dosya_anahtari = ham_gorsel
        elif yedek_url:
            dosya_anahtari = yedek_url
        else:
            dosya_anahtari = (
                ham_gorsel.replace("\\", "/").lstrip("/") if ham_gorsel else ""
            )

        k_dosya = os.path.join(static_eser_kok, f"{gercek_id}_k.jpg")
        b_dosya = os.path.join(static_eser_kok, f"{gercek_id}_b.jpg")
        kart_url = (
            f"/app/static/eserler/{gercek_id}_k.jpg"
            if (os.path.isfile(k_dosya) and os.path.getsize(k_dosya) > 0)
            else ""
        )
        buyuk_url = (
            f"/app/static/eserler/{gercek_id}_b.jpg"
            if (os.path.isfile(b_dosya) and os.path.getsize(b_dosya) > 0)
            else ""
        )
        uzak_url = (
            ham_gorsel
            if ham_gorsel.startswith(("http://", "https://"))
            else ""
        )

        eserler.append({
            "id": gercek_id,
            "ad": eser_adi_temiz,
            "sanatci": sanatci_temiz,
            "yil": yil_temiz,
            "akim": akim_temiz,
            "muze": muze_temiz,
            "dosya": dosya_anahtari,
            "kart_url": kart_url,
            "buyuk_url": buyuk_url,
            "uzak_url": uzak_url,
            "yedek": yedek_url,
            "aciklama": aciklama_temiz,
        })

    return eserler


def veritabanindan_eserleri_getir():
    if not st.session_state.get("_db_init_done"):
        veritabanini_olustur()
        st.session_state["_db_init_done"] = True
    try:
        mtime = os.path.getmtime(VERITABANI_YOLU)
    except OSError:
        mtime = 0.0
    return list(_eserleri_veritabanindan_oku_cached(VERITABANI_YOLU, mtime))


def kullanilan_gorsel_haritasini_olustur(eserler):
    """kart_url'si olmayan eserleri base64'e çevirir; Yıldızlı Gece özel durumu korunur."""
    gorsel_haritasi = {}
    yildizli_yol = _yildizli_gece_yerel_bul()
    yildizli_uri = _dosya_data_uri(yildizli_yol) if yildizli_yol else ""

    if yildizli_uri:
        gorsel_haritasi["__yildizli_gece__"] = yildizli_uri
        if yildizli_yol:
            gorsel_haritasi[os.path.basename(yildizli_yol)] = yildizli_uri
    elif YEDEK_GORSEL_URL.get("yildizli_gece"):
        gorsel_haritasi["__yildizli_gece__"] = YEDEK_GORSEL_URL["yildizli_gece"]

    for es in eserler:
        if (es.get("kart_url") or "").strip():
            continue
        anahtar = (es.get("dosya") or "").strip()
        if (
            not anahtar
            or anahtar.startswith("http://")
            or anahtar.startswith("https://")
        ):
            continue
        if anahtar not in gorsel_haritasi:
            uri = _dosya_data_uri(anahtar)
            if uri:
                gorsel_haritasi[anahtar] = uri
    return gorsel_haritasi


@st.cache_data(show_spinner=False)
def _galeri_sayfa_verisi_hazirla(db_yol: str, db_mtime: float, static_mtime: float):
    eserler = list(_eserleri_veritabanindan_oku_cached(db_yol, db_mtime))
    if not eserler:
        eserler = [{
            "id": 0,
            "ad": "Henüz Eser Yok",
            "sanatci": "Veritabanı Boş",
            "yil": "-",
            "akim": "Tümü",
            "muze": "-",
            "dosya": "",
            "kart_url": "",
            "buyuk_url": "",
            "uzak_url": "",
            "yedek": "",
            "aciklama": (
                "Veritabanına veri aktarmak için önce veri_ekle.py dosyasını"
                " çalıştırın."
            ),
        }]

    gorsel_haritasi = kullanilan_gorsel_haritasini_olustur(eserler)
    gorsel_haritasi_js = json.dumps(gorsel_haritasi, ensure_ascii=False)
    eserler_js = json.dumps(eserler, ensure_ascii=False)

    mevcut_akimlar = {
        es["akim"].strip() for es in eserler if (es.get("akim") or "").strip()
    }
    listelenecek_akimlar = [ak for ak in TUM_AKIMLAR if ak in mevcut_akimlar]
    for es in eserler:
        ak = (es.get("akim") or "").strip()
        if ak and ak not in listelenecek_akimlar:
            listelenecek_akimlar.append(ak)

    tum_secenekler_html = '<option value="Tümü">Tüm Akımlar</option>'
    for ak in listelenecek_akimlar:
        ak_esc = html.escape(ak)
        tum_secenekler_html += f'<option value="{ak_esc}">{ak_esc}</option>'

    arka_static = os.path.join(KLASOR, "static", "arka", "galeri_arka.jpg")
    if os.path.isfile(arka_static) and os.path.getsize(arka_static) > 0:
        arka_plan_css = (
            "linear-gradient(155deg, rgba(53, 42, 38, 0.42) 0%, rgba(32, 27, 31,"
            " 0.50) 52%, rgba(21, 18, 24, 0.58) 100%),"
            ' url("/app/static/arka/galeri_arka.jpg") center center / cover no-repeat'
            " fixed"
        )
    else:
        arka_b64 = resim_b64(ARKA_PLAN_DOSYASI)
        if arka_b64:
            uzanti = os.path.splitext(ARKA_PLAN_DOSYASI)[1].lower()
            mime = "image/png" if uzanti == ".png" else "image/jpeg"
            arka_plan_css = (
                "linear-gradient(155deg, rgba(53, 42, 38, 0.42) 0%, rgba(32, 27, 31,"
                " 0.50) 52%, rgba(21, 18, 24, 0.58) 100%),"
                f' url("data:{mime};base64,{arka_b64}") center center / cover no-repeat'
                " fixed"
            )
        else:
            arka_plan_css = (
                "radial-gradient(ellipse at 22% 18%, rgba(214,160,110,.26) 0%,"
                " transparent 45%), radial-gradient(ellipse at 72% 22%,"
                " rgba(196,144,92,.14) 0%, transparent 50%), linear-gradient(155deg,"
                " #352a26 0%, #201b1f 52%, #151218 100%)"
            )

    return {
        "eserler": eserler,
        "eserler_js": eserler_js,
        "gorsel_haritasi": gorsel_haritasi,
        "gorsel_haritasi_js": gorsel_haritasi_js,
        "tum_secenekler_html": tum_secenekler_html,
        "arka_plan_css": arka_plan_css,
    }


def render_galeri():
    t0 = time.perf_counter()
    kullanici_ham = str(st.session_state.get("kullanici", "Elif"))
    kullanici = html.escape(kullanici_ham)
    kullanici_js = json.dumps(kullanici_ham, ensure_ascii=False)

    st.session_state["son_liste_sayfasi"] = "galeri"

    if not st.session_state.get("_db_init_done"):
        veritabanini_olustur()
        st.session_state["_db_init_done"] = True

    st.markdown(
        """
        <style>
        #MainMenu, header, footer, [data-testid="stHeader"] {display: none !important;}
        .stApp, [data-testid="stAppViewContainer"], .main {
            background: #17141a !important;
            padding: 0 !important;
            margin: 0 !important;
            max-width: 100vw !important;
            width: 100vw !important;
            overflow-x: hidden !important;
        }
        .block-container {
            padding: 0 !important;
            margin: 0 !important;
            max-width: 100vw !important;
            width: 100vw !important;
        }
        [data-testid="stVerticalBlock"], .element-container, iframe {
            width: 100% !important;
            max-width: 100vw !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    try:
        db_mtime = os.path.getmtime(VERITABANI_YOLU)
    except OSError:
        db_mtime = 0.0
    static_eser_dir = os.path.join(KLASOR, "static", "eserler")
    try:
        static_mtime = os.path.getmtime(static_eser_dir)
    except OSError:
        static_mtime = 0.0

    paket = _galeri_sayfa_verisi_hazirla(VERITABANI_YOLU, db_mtime, static_mtime)
    eserler = paket["eserler"]
    eserler_js = paket["eserler_js"]
    gorsel_haritasi = paket["gorsel_haritasi"]
    gorsel_haritasi_js = paket["gorsel_haritasi_js"]
    tum_secenekler_html = paket["tum_secenekler_html"]
    arka_plan_css = paket["arka_plan_css"]

    detay_stil = "width:100%; height:100%;"
    secili = eserler[0]
    secili_kaynak = (
        secili.get("buyuk_url")
        or secili.get("kart_url")
        or secili.get("dosya")
        or ""
    )
    secili_gorsel = _gorsel_etiketi(
        secili_kaynak, detay_stil, secili["ad"], gorsel_haritasi, fit="cover"
    )

    sabit_akimlar = [
        "Tümü",
        "Rönesans",
        "Empresyonizm",
        "Sürrealizm",
        "Barok",
        "Modern Sanat",
    ]
    filtre_butonlari_html = ""
    for idx, ak in enumerate(sabit_akimlar):
        aktif_sinif = " aktif" if idx == 0 else ""
        ak_esc = html.escape(ak)
        ak_js = html.escape(json.dumps(ak, ensure_ascii=False), quote=True)
        filtre_butonlari_html += (
            f'<button type="button" class="filtre-btn{aktif_sinif}"'
            f' onclick="akimSec({ak_js}, this)">{ak_esc}</button>'
        )

    html_icerik = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,500&display=swap" rel="stylesheet">
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    background: {arka_plan_css};
    font-family: 'Cormorant Garamond', Georgia, serif;
    color: #f0dfc8;
    min-height: 100vh;
    width: 100%;
    display: flex;
    overflow-x: hidden;
}}

.sol-menu {{
    width: 260px;
    height: 100vh;
    background: linear-gradient(180deg, #1b1411 0%, #140f0d 100%);
    border-right: 1px solid rgba(214, 173, 124, 0.22);
    padding: 20px 14px 18px 14px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: fixed;
    left: 0;
    top: 0;
    z-index: 120;
    box-sizing: border-box;
}}
.menu-logo {{
    text-align: center;
    color: #f0dcc0;
    font-size: 22px;
    font-weight: 600;
    line-height: 1.12;
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 1px solid rgba(214, 173, 124, 0.16);
}}
.menu-item {{
    display: flex;
    align-items: center;
    gap: 12px;
    height: 42px;
    padding: 0 14px;
    color: #d7b68e;
    border-radius: 11px;
    font-size: 16.5px;
    line-height: 1;
    margin-bottom: 4px;
    cursor: pointer;
    transition: all 0.2s ease;
    border: 1px solid transparent;
    box-sizing: border-box;
    white-space: nowrap;
}}
.menu-item:hover {{
    background: rgba(214, 173, 124, 0.12);
    color: #f6e7d2;
}}
.menu-item.aktif {{
    background: linear-gradient(90deg, #c99c63 0%, #dfb884 100%);
    color: #1b130e;
    font-weight: 700;
    box-shadow: 0 4px 14px rgba(201, 156, 99, 0.28);
}}
.menu-ikon {{
    width: 20px;
    text-align: center;
    font-size: 15px;
    flex-shrink: 0;
}}
.menu-alt-not {{
    font-style: italic;
    font-size: 14px;
    line-height: 1.25;
    color: #cfa97c;
    text-align: center;
    border-top: 1px solid rgba(214, 173, 124, 0.18);
    padding-top: 12px;
}}

.ana-icerik {{
    margin-left: 260px;
    padding: 18px 26px 20px 26px;
    width: calc(100% - 260px);
    min-height: 100vh;
}}

.ust-satir {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 18px;
    margin-bottom: 12px;
}}
.sayfa-baslik {{
    font-size: 44px;
    color: #f3e2cc;
    font-weight: 600;
    line-height: 1.02;
    display: flex;
    align-items: center;
    gap: 10px;
}}
.sayfa-alt {{
    font-style: italic;
    font-size: 17.5px;
    color: #dfc09b;
    margin-top: 3px;
}}
.ust-sag {{
    display: flex;
    align-items: center;
    gap: 14px;
    margin-top: 4px;
}}
.arama-kutu {{
    width: 390px;
    max-width: 100%;
    display: flex;
    align-items: center;
    background: rgba(17, 13, 16, 0.84);
    border: 1px solid rgba(232, 201, 163, 0.28);
    border-radius: 999px;
    padding: 7px 16px;
}}
.arama-kutu input {{
    background: transparent;
    border: none;
    color: #f0dfc8;
    font-size: 15.5px;
    width: 100%;
    outline: none;
    font-family: 'Cormorant Garamond', Georgia, serif;
    margin-left: 9px;
}}
.arama-kutu input::placeholder {{ color: #8c765d; }}
.profil-rozet {{
    width: 34px;
    height: 34px;
    border-radius: 50%;
    border: 1px solid rgba(232, 201, 163, 0.45);
    background: rgba(24, 19, 22, 0.85);
    color: #ecd0ab;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 15px;
    flex-shrink: 0;
    cursor: pointer;
    transition: all 0.2s ease;
}}
.profil-rozet:hover {{
    border-color: #f0d5b0;
    background: rgba(201, 156, 99, 0.22);
    color: #f6e7d2;
}}

.filtre-satir {{
    display: flex;
    flex-wrap: wrap;
    gap: 9px;
    margin-bottom: 15px;
}}
.filtre-btn {{
    background: rgba(22, 17, 20, 0.85);
    border: 1px solid rgba(232, 201, 163, 0.24);
    color: #dfc2a0;
    padding: 6px 17px;
    border-radius: 999px;
    font-size: 15.5px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    cursor: pointer;
    transition: all 0.22s ease;
}}
.filtre-btn:hover, .filtre-btn.aktif {{
    background: linear-gradient(180deg, #e2be8d 0%, #c4975e 100%);
    color: #1a1315;
    border-color: #f0d5b0;
    font-weight: 600;
}}
select.filtre-btn option {{
    background: #1a1418;
    color: #f0dfc8;
}}

.galeri-duzen {{
    display: grid;
    grid-template-columns: minmax(0, 1.55fr) minmax(0, 0.95fr);
    gap: 20px;
    align-items: start;
}}

.eser-grid {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    grid-auto-rows: 224px;
    gap: 15px;
}}
.galeri-kart {{
    height: 224px;
    background: rgba(23, 18, 20, 0.68);
    border: 1px solid rgba(232, 201, 163, 0.22);
    border-radius: 14px;
    padding: 0;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    cursor: pointer;
    transition: transform 0.22s ease, border-color 0.22s ease;
    box-shadow: 0 10px 24px rgba(0,0,0,0.45);
    min-width: 0;
    width: 100%;
}}
.galeri-kart:hover {{
    transform: translateY(-2px);
    border-color: rgba(232, 201, 163, 0.52);
}}
.altin-cerceve {{
    border: none;
    outline: none;
    border-radius: 0;
    overflow: hidden;
    box-shadow: none;
    height: 172px;
    flex: 0 0 172px;
    width: 100%;
    background: #251f21;
}}
.galeri-kart-alt {{
    height: 52px;
    flex: 0 0 52px;
    text-align: center;
    padding: 6px 8px;
    background: rgba(25, 20, 22, 0.72);
    backdrop-filter: blur(4px);
    display: flex;
    flex-direction: column;
    justify-content: center;
}}
.galeri-eser-ad {{
    font-size: 16px;
    font-weight: 600;
    color: #f3e2cc;
    line-height: 1.15;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.galeri-sanatci-ad {{
    font-style: italic;
    font-size: 13.5px;
    color: #bfa07e;
    margin-top: 2px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}

.sayfalama {{
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 12px;
    margin-top: 13px;
    color: #e6cfae;
    font-size: 15px;
}}
.sayfa-ok {{
    width: 28px;
    height: 28px;
    border-radius: 50%;
    border: 1px solid rgba(232, 201, 163, 0.35);
    background: rgba(20, 16, 19, 0.88);
    color: #ecd0ab;
    cursor: pointer;
    font-size: 15px;
}}

.detay-panel {{
    height: 516px;
    background: rgba(17, 13, 16, 0.92);
    border: 1px solid rgba(217, 176, 136, 0.38);
    border-radius: 16px;
    padding: 13px 18px 14px 18px;
    box-shadow: 0 16px 36px rgba(0,0,0,0.55);
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    overflow: hidden;
    min-width: 0;
}}
.detay-cerceve {{
    border: 3px solid #b88746;
    outline: 1px solid rgba(240, 206, 152, 0.55);
    border-radius: 10px;
    overflow: hidden;
    position: relative;
    height: 266px;
    flex: 0 0 266px;
    width: 100%;
    background: #251f21;
}}
#detayGorsel {{
    width: 100%;
    height: 100%;
}}
.favori-ikon {{
    position: absolute;
    top: 10px;
    right: 10px;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: rgba(18, 14, 17, 0.78);
    border: 1px solid rgba(232, 201, 163, 0.45);
    color: #f3e2cc;
    font-size: 16px;
    cursor: pointer;
    z-index: 2;
}}
.detay-baslik {{
    text-align: center;
    font-size: 24px;
    color: #f3e2cc;
    font-weight: 600;
    margin-top: 7px;
    line-height: 1.12;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.detay-sanatci {{
    text-align: center;
    font-style: italic;
    font-size: 15px;
    color: #cfa982;
    margin-bottom: 5px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.detay-satir {{
    font-size: 14px;
    color: #e6d2b8;
    margin-bottom: 2px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.detay-etiket {{
    color: #c7a57c;
}}
.detay-aciklama {{
    font-size: 13.8px;
    line-height: 1.32;
    color: #e8d6be;
    margin: 4px 0 8px 0;
    border-top: 1px solid rgba(232, 201, 163, 0.14);
    padding-top: 5px;
    max-height: 46px;
    overflow: hidden;
}}
.favori-btn {{
    margin-top: 2px;
    width: 100%;
    height: 38px;
    flex: 0 0 38px;
    padding: 0 14px;
    border-radius: 9px;
    border: 1px solid rgba(232, 201, 163, 0.45);
    background: linear-gradient(90deg, #b6844b 0%, #d5ae7c 50%, #b6844b 100%);
    color: #1c1517;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
}}
</style>
</head>
<body>
    <aside class="sol-menu">
        <div>
            <div class="menu-logo">
                <svg width="40" height="40" viewBox="0 0 100 100" style="margin-bottom:4px;">
                    <circle cx="50" cy="50" r="32" fill="none" stroke="#d9b088" stroke-width="1.6"/>
                    <polygon points="50,3 56,44 97,50 56,56 50,97 44,56 3,50 44,44" fill="#ecd0ab"/>
                    <circle cx="50" cy="50" r="4" fill="#241f22"/>
                </svg><br>
                Sanat Pusulası
            </div>
            <div class="menu-item" onclick="sayfayaGit('anasayfa')"><span class="menu-ikon">🏠</span><span>Ana Sayfa</span></div>
            <div class="menu-item aktif" onclick="sayfayaGit('galeri')"><span class="menu-ikon">🎨</span><span>Sanat Galerisi</span></div>
            <div class="menu-item" onclick="sayfayaGit('sanatcilar')"><span class="menu-ikon">👥</span><span>Sanatçılar</span></div>
            <div class="menu-item" onclick="sayfayaGit('akimlar')"><span class="menu-ikon">🏛️</span><span>Sanat Akımları</span></div>
            <div class="menu-item" onclick="sayfayaGit('favorilerim')"><span class="menu-ikon">⭐</span><span>Favorilerim</span></div>
            <div class="menu-item" onclick="sayfayaGit('yarisma')"><span class="menu-ikon">🏆</span><span>Bilgi Yarışması</span></div>
            <div class="menu-item" onclick="sayfayaGit('sozluk')"><span class="menu-ikon">📖</span><span>Sanat Sözlüğü</span></div>
            <div class="menu-item" onclick="sayfayaGit('muzeler')"><span class="menu-ikon">🏛️</span><span>Müzeler</span></div>
            <div class="menu-item" onclick="sayfayaGit('ayarlar')"><span class="menu-ikon">⚙️</span><span>Ayarlar</span></div>
        </div>
        <div class="menu-alt-not">
            Sanat, keşfetmekle başlar...<br><strong>Hoş geldin, {kullanici}</strong>
        </div>
    </aside>

    <div class="ana-icerik">
        <div class="ust-satir">
            <div>
                <div class="sayfa-baslik">
                    <svg width="32" height="32" viewBox="0 0 100 100">
                        <polygon points="50,2 56,44 98,50 56,56 50,98 44,56 2,50 44,44" fill="#ecd0ab"/>
                        <circle cx="50" cy="50" r="4" fill="#241f22"/>
                    </svg>
                    Sanat Galerisi
                </div>
                <div class="sayfa-alt">Dünyanın en ünlü sanat eserlerini keşfet!</div>
            </div>
            <div class="ust-sag">
                <div class="arama-kutu">
                    <span style="color:#d9b088; font-size:14px;">🔍</span>
                    <input id="galeriArama" type="text" placeholder="Eser, sanatçı veya akım ara..." oninput="filtrele()">
                </div>
                <div class="profil-rozet" title="Ayarlar" onclick="sayfayaGit('ayarlar')">👤</div>
            </div>
        </div>

        <div class="filtre-satir">
            {filtre_butonlari_html}
            <select id="tumAkimlarSec" class="filtre-btn" style="background:rgba(22,17,20,0.92); color:#f0dfc8;" onchange="akimSec(this.value, null)">
                {tum_secenekler_html}
            </select>
        </div>

        <div class="galeri-duzen">
            <div>
                <div class="eser-grid" id="eserGrid"></div>
                <div class="sayfalama">
                    <button type="button" class="sayfa-ok" onclick="sayfaDegistir(-1)">‹</button>
                    <span id="sayfaGostergesi">1 / 1</span>
                    <button type="button" class="sayfa-ok" onclick="sayfaDegistir(1)">›</button>
                </div>
            </div>

            <div class="detay-panel">
                <div class="detay-cerceve">
                    <div id="detayGorsel">{secili_gorsel}</div>
                    <button type="button" class="favori-ikon" id="kalpBtn" onclick="favoriDegistir()" title="Favorilere Ekle">♡</button>
                </div>
                <div class="detay-baslik" id="detayAd">{html.escape(secili['ad'])}</div>
                <div class="detay-sanatci" id="detaySanatci">{html.escape(secili['sanatci'])}</div>
                <div class="detay-satir"><span class="detay-etiket">🗓️ Yapım Yılı:</span> <span id="detayYil">{html.escape(secili['yil'])}</span></div>
                <div class="detay-satir"><span class="detay-etiket">🎨 Sanat Akımı:</span> <span id="detayAkim">{html.escape(secili['akim'])}</span></div>
                <div class="detay-satir"><span class="detay-etiket">🏛️ Bulunduğu Müze:</span> <span id="detayMuze">{html.escape(secili['muze'])}</span></div>
                <div style="text-align:center; color:#d9b088; font-size:12px; margin-top:2px;">✦</div>
                <div class="detay-aciklama" id="detayAciklama">{html.escape(secili['aciklama'])}</div>
                <button type="button" class="favori-btn" id="gitButon" onclick="esereGit()">Git →</button>
            </div>
        </div>
    </div>

<script>
const eserVerileri = {eserler_js};
const GORSEL_HARITASI = {gorsel_haritasi_js};
const AKTIF_KULLANICI = {kullanici_js};
const DEPO_ANAHTARI = "sanat_pusulasi_favoriler_v1_" + AKTIF_KULLANICI;
const SAYFA_BASI = {SAYFA_BASI_ESER};
const GALERI_DURUM_ANAHTARI = "sanat_pusulasi_galeri_durum_" + AKTIF_KULLANICI;
const GERI_SAYFA_ANAHTARI = "sanat_pusulasi_geri_sayfa_" + AKTIF_KULLANICI;
const GERI_DON_ANAHTARI = "sanat_pusulasi_sanatci_geri_don_" + AKTIF_KULLANICI;
const GALERI_DETAY_AKISI_ANAHTARI = "sanat_pusulasi_galeri_detay_akisi_" + AKTIF_KULLANICI;

function urlParametresiAl(ad) {{
    try {{
        const p1 = new URLSearchParams(window.parent.location.search || "");
        if (p1.has(ad)) return (p1.get(ad) || "").trim();
    }} catch (e) {{}}
    try {{
        const p2 = new URLSearchParams(window.location.search || "");
        if (p2.has(ad)) return (p2.get(ad) || "").trim();
    }} catch (e) {{}}
    return "";
}}

function galeriDurumunuTemizle() {{
    try {{
        window.parent.localStorage.removeItem(GALERI_DURUM_ANAHTARI);
        window.parent.localStorage.removeItem(GALERI_DETAY_AKISI_ANAHTARI);
        if (window.parent.localStorage.getItem(GERI_SAYFA_ANAHTARI) === "galeri") {{
            window.parent.localStorage.removeItem(GERI_SAYFA_ANAHTARI);
        }}
    }} catch (e) {{}}
}}

function galeriDurumunuYukle() {{
    const uGeri = urlParametresiAl("geri");
    const uAkim = urlParametresiAl("galeri_akim");
    const uSayfa = urlParametresiAl("galeri_sayfa");
    const uArama = urlParametresiAl("galeri_arama");
    const uSecili = urlParametresiAl("galeri_eser_id") || urlParametresiAl("donus_eser_id");

    let detayAkisiAktif = false;
    try {{
        detayAkisiAktif = window.parent.localStorage.getItem(GALERI_DETAY_AKISI_ANAHTARI) === "1";
    }} catch (e) {{}}

    const eserDetaydanDonus = detayAkisiAktif || uGeri === "galeri" || Boolean(uSecili) || Boolean(uSayfa) || Boolean(uAkim) || uArama !== "";

    if (!eserDetaydanDonus) {{
        galeriDurumunuTemizle();
        return {{
            akim: "Tümü",
            sayfa: 1,
            sayfaAcikBelirtildi: true,
            arama: "",
            seciliId: eserVerileri.length > 0 ? eserVerileri[0].id : 0
        }};
    }}

    let durum = {{
        akim: "Tümü",
        sayfa: 1,
        sayfaAcikBelirtildi: false,
        arama: "",
        seciliId: eserVerileri.length > 0 ? eserVerileri[0].id : 0
    }};
    try {{
        const ham = window.parent.localStorage.getItem(GALERI_DURUM_ANAHTARI);
        if (ham) {{
            const parsed = JSON.parse(ham);
            if (parsed && typeof parsed === "object") {{
                durum = {{ ...durum, ...parsed }};
            }}
        }}
    }} catch (e) {{}}

    if (uAkim) durum.akim = uAkim;
    if (uSayfa && Number(uSayfa) > 0) {{
        durum.sayfa = Number(uSayfa);
        durum.sayfaAcikBelirtildi = true;
    }}
    if (uArama !== "") durum.arama = uArama;
    if (uSecili && eserVerileri.some(x => String(x.id) === String(uSecili))) {{
        durum.seciliId = Number(uSecili);
    }}

    try {{
        window.parent.localStorage.removeItem(GALERI_DETAY_AKISI_ANAHTARI);
    }} catch (e) {{}}

    return durum;
}}

function galeriDurumunuKaydet() {{
    try {{
        const aramaEl = document.getElementById("galeriArama");
        const durum = {{
            akim: aktifAkim,
            sayfa: aktifSayfa,
            sayfaAcikBelirtildi: true,
            arama: aramaEl ? aramaEl.value : "",
            seciliId: aktifEserId
        }};
        window.parent.localStorage.setItem(GALERI_DURUM_ANAHTARI, JSON.stringify(durum));
    }} catch (e) {{}}
}}

const ilkDurum = galeriDurumunuYukle();
let aktifAkim = ilkDurum.akim || "Tümü";
let aktifSayfa = Number(ilkDurum.sayfa) > 0 ? Number(ilkDurum.sayfa) : 1;
let aktifEserId = eserVerileri.some(x => String(x.id) === String(ilkDurum.seciliId))
    ? Number(ilkDurum.seciliId)
    : (eserVerileri.length > 0 ? eserVerileri[0].id : 0);

function kayitliFavorileriAl() {{
    try {{
        const ham = window.parent.localStorage.getItem(DEPO_ANAHTARI);
        const dizi = ham ? JSON.parse(ham) : [];
        return Array.isArray(dizi) ? dizi : [];
    }} catch (e) {{
        return [];
    }}
}}

function kayitliFavorileriYaz(dizi) {{
    try {{
        window.parent.localStorage.setItem(DEPO_ANAHTARI, JSON.stringify(dizi));
    }} catch (e) {{}}
}}

let favoriler = new Set(
    kayitliFavorileriAl()
        .filter(x => typeof x.anahtar === "string" && x.anahtar.startsWith("eser_"))
        .map(x => Number(x.anahtar.replace("eser_", "")))
);

function adresParametreleriniTemizle(url) {{
    const yasakli = [
        "gorsel", "dosya", "portre",
        "detay", "detay_anahtar", "eser_id", "eser_ad",
        "sanatci", "sanatci_id", "sanatci_mod", "sanatci_geri_don",
        "geri", "donus_eser_id", "onceki_eser_id",
        "galeri_akim", "galeri_sayfa", "galeri_arama", "galeri_eser_id"
    ];
    yasakli.forEach(k => url.searchParams.delete(k));
    for (const [k, v] of Array.from(url.searchParams.entries())) {{
        const s = String(v || "");
        if (s.startsWith("data:") || s.length > 300) {{
            url.searchParams.delete(k);
        }}
    }}
}}

function sayfayaGit(hedef) {{
    try {{
        window.parent.localStorage.removeItem(GERI_DON_ANAHTARI);
        galeriDurumunuTemizle();
        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        adresParametreleriniTemizle(u);
        window.parent.history.replaceState({{}}, "", u.toString());
    }} catch (e) {{}}

    const btn = window.parent.document.querySelector(".st-key-gecis_" + hedef + " button");
    if (btn) btn.click();
}}

function eserDetayUrlOlustur(es) {{
    const eid = String((es && es.id) || 0);
    const ead = String((es && es.ad) || "");
    const esan = String((es && es.sanatci) || "");
    const aramaVal = (document.getElementById("galeriArama") && document.getElementById("galeriArama").value) || "";
    try {{
        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        adresParametreleriniTemizle(u);
        u.searchParams.set("detay", "1");
        u.searchParams.set("eser_id", eid);
        u.searchParams.set("eser_ad", ead);
        u.searchParams.set("sanatci", esan);
        u.searchParams.set("geri", "galeri");
        u.searchParams.set("galeri_akim", String(aktifAkim || "Tümü"));
        u.searchParams.set("galeri_sayfa", String(aktifSayfa || 1));
        u.searchParams.set("galeri_arama", String(aramaVal));
        u.searchParams.set("galeri_eser_id", eid);
        return u.toString();
    }} catch (e) {{
        return `?detay=1&eser_id=${{encodeURIComponent(eid)}}&eser_ad=${{encodeURIComponent(ead)}}&sanatci=${{encodeURIComponent(esan)}}&geri=galeri`;
    }}
}}

function esereGit() {{
    const es = eserVerileri.find(x => String(x.id) === String(aktifEserId)) || eserVerileri[0];
    if (!es) return;

    galeriDurumunuKaydet();
    try {{
        window.parent.localStorage.setItem(GALERI_DETAY_AKISI_ANAHTARI, "1");
        window.parent.localStorage.removeItem(GERI_DON_ANAHTARI);
        window.parent.localStorage.setItem(GERI_SAYFA_ANAHTARI, "galeri");
        window.parent.localStorage.removeItem("sanat_pusulasi_sanatci_mod_" + AKTIF_KULLANICI);
        window.parent.localStorage.setItem("sanat_pusulasi_secili_eser_" + AKTIF_KULLANICI, JSON.stringify(es));
        window.parent.localStorage.setItem("sanat_pusulasi_secili_eser_id_" + AKTIF_KULLANICI, String(es.id || 0));
        window.parent.localStorage.setItem("sanat_pusulasi_secili_eser_ad_" + AKTIF_KULLANICI, String(es.ad || ""));
        if (es.sanatci) {{
            window.parent.localStorage.setItem("sanat_pusulasi_secili_sanatci_adi_" + AKTIF_KULLANICI, String(es.sanatci));
        }}
    }} catch (e) {{}}

    const hedefUrl = eserDetayUrlOlustur(es);
    try {{
        window.parent.history.replaceState({{}}, "", hedefUrl);
    }} catch (e) {{}}

    const btn = window.parent.document.querySelector(".st-key-gecis_eser_detay button");
    if (btn) {{
        btn.click();
    }} else {{
        try {{
            window.parent.location.href = hedefUrl;
        }} catch (e) {{}}
    }}
}}

function metinEsc(str) {{
    return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}}

function kisaCumleKirp(cumle, maxUzunluk = 58) {{
    let s = String(cumle || "").replace(/\s+/g, " ").trim();
    if (!s) return "";
    s = s.replace(/[.!?…]+$/g, "").trim();
    const ekler = /\s+(olan|eden|yapan|veren|alan|kılan|için|ile|ve|veya|ama|fakat|ancak|arasında|üzerinde|boyunca|göre|kadar|bir|bu|şu|o)$/i;
    s = s.replace(ekler, "").trim();
    if (s.length > maxUzunluk) {{
        const kisa = s.slice(0, maxUzunluk).replace(/\s+\S*$/, "").replace(ekler, "").trim();
        s = kisa || s.slice(0, maxUzunluk).trim();
    }}
    s = s.replace(/[,;:]+$/g, "").trim();
    return s ? s + "." : "";
}}

function ikiCumleYap(metin, esObj) {{
    const temiz = String(metin || "").replace(/\s+/g, " ").trim();
    const parcalar = temiz
        ? temiz.split(/(?<=[.!?…])\s+/).map(x => x.trim()).filter(Boolean)
        : [];
    let c1 = parcalar[0] ? kisaCumleKirp(parcalar[0], 58) : "";
    let c2 = parcalar[1] ? kisaCumleKirp(parcalar[1], 58) : "";

    const ad = (esObj && esObj.ad) || "Eser";
    const san = (esObj && esObj.sanatci) || "";
    const ak = (esObj && esObj.akim) || "";

    if (!c1) {{
        c1 = (san && ak)
            ? kisaCumleKirp(`${{san}} imzalı ${{ak}} eseridir`, 58)
            : (san ? kisaCumleKirp(`${{san}} tarafından üretilmiştir`, 58) : kisaCumleKirp(`${{ad}}, seçkin bir eserdir`, 58));
    }}
    if (!c2) {{
        c2 = ak
            ? kisaCumleKirp(`${{ak}} anlayışını yansıtır`, 58)
            : kisaCumleKirp("Biçim ve renk dengesi öne çıkar", 58);
    }}
    return `${{c1}} ${{c2}}`.trim();
}}

function yildizliGeceMi(baslik, kaynak) {{
    const b = String(baslik || "").toLocaleLowerCase("tr");
    const k = String(kaynak || "").toLocaleLowerCase("tr");
    return b.includes("yıldızlı gece") || b.includes("yildizli gece") || b.includes("starry night") || k.includes("yıldızlıgece") || k.includes("yildizligece");
}}

function yedekUrlBul(baslik, kaynak, kayitliYedek = "") {{
    if (kayitliYedek) return kayitliYedek;
    const b = String(baslik || "").toLocaleLowerCase("tr");
    const k = String(kaynak || "").toLocaleLowerCase("tr");
    if (yildizliGeceMi(baslik, kaynak)) return "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ea/Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg/960px-Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg";
    if (b.includes("nilüfer") || b.includes("nilufer") || k.includes("niluferler")) return "https://upload.wikimedia.org/wikipedia/commons/thumb/a/aa/Claude_Monet_-_Water_Lilies_-_1906%2C_Ryerson.jpg/960px-Claude_Monet_-_Water_Lilies_-_1906%2C_Ryerson.jpg";
    if (b.includes("büyük dalga") || b.includes("buyuk dalga") || k.includes("buyuk_dalga")) return "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0a/The_Great_Wave_off_Kanagawa.jpg/960px-The_Great_Wave_off_Kanagawa.jpg";
    if (b.includes("ayçiçek") || b.includes("aycicek") || k.includes("aycicekleri")) return "https://upload.wikimedia.org/wikipedia/commons/thumb/4/46/Vincent_Willem_van_Gogh_127.jpg/960px-Vincent_Willem_van_Gogh_127.jpg";
    return "";
}}

function gorselZinciriKur(esObj, mod = "kart") {{
    const k = String((esObj && esObj.dosya) || "").trim();
    const baslik = (esObj && esObj.ad) || "Sanat Eseri";
    const kartUrl = String((esObj && esObj.kart_url) || "").trim();
    const buyukUrl = String((esObj && esObj.buyuk_url) || "").trim();
    const uzakUrl = String((esObj && esObj.uzak_url) || "").trim();
    const yedekUrl = yedekUrlBul(baslik, k, (esObj && esObj.yedek) || "");

    const yedekSrc = yildizliGeceMi(baslik, k) ? (GORSEL_HARITASI["__yildizli_gece__"] || "") : "";
    const dosyaSrc = yedekSrc || (Object.prototype.hasOwnProperty.call(GORSEL_HARITASI, k) ? GORSEL_HARITASI[k] : k);

    const adaylar = [];
    if (mod === "detay") {{
        if (buyukUrl) adaylar.push(buyukUrl);
        if (kartUrl) adaylar.push(kartUrl);
    }} else {{
        if (kartUrl) adaylar.push(kartUrl);
        if (buyukUrl) adaylar.push(buyukUrl);
    }}
    if (dosyaSrc) adaylar.push(dosyaSrc);
    if (uzakUrl) adaylar.push(uzakUrl);
    if (yedekUrl) adaylar.push(yedekUrl);

    const benzersiz = [];
    for (const u of adaylar) {{
        if (u && !benzersiz.includes(u)) benzersiz.push(u);
    }}
    return benzersiz;
}}

function kartGorselHtml(esObj, fit = "cover", mod = "kart") {{
    const baslik = (esObj && esObj.ad) || "Sanat Eseri";
    const alt = metinEsc(baslik);
    const zincir = gorselZinciriKur(esObj, mod);
    const objectFit = fit === "cover" ? "cover" : "contain";

    if (zincir.length > 0) {{
        const src = zincir[0];
        const fallbacks = zincir.slice(1);
        const fbAttr = fallbacks.length > 0
            ? ` data-fallbacks="${{metinEsc(JSON.stringify(fallbacks))}}"`
            : "";
        return `<div style="width:100%; height:100%; position:relative; overflow:hidden; background:#251f21;">
            <img src="${{metinEsc(src)}}" alt="${{alt}}" loading="lazy" decoding="async"${{fbAttr}} style="width:100%; height:100%; object-fit:${{objectFit}}; object-position:center top; background:#251f21; display:block;"
                 onerror="var fb=[]; try{{fb=JSON.parse(this.dataset.fallbacks||'[]');}}catch(e){{fb=[];}} if(fb.length>0){{var next=fb.shift(); this.dataset.fallbacks=JSON.stringify(fb); this.src=next;}}else{{this.style.display='none'; if(this.nextElementSibling){{this.nextElementSibling.style.display='flex';}}}}">
            <div style="display:none; width:100%; height:100%; align-items:center; justify-content:center; color:#d9b088; font-size:24px;">🖼️</div>
        </div>`;
    }}
    return `<div style="width:100%; height:100%; display:flex; align-items:center; justify-content:center; background:#251f21; color:#d9b088; font-size:24px;">🖼️</div>`;
}}

function filtrelenmisEserler() {{
    const q = (document.getElementById("galeriArama").value || "").toLocaleLowerCase("tr").trim();
    const seciliAkim = (aktifAkim || "Tümü").toLocaleLowerCase("tr").trim();
    return eserVerileri.filter(es => {{
        const esAkim = String(es.akim || "").toLocaleLowerCase("tr").trim();
        const akimUygun = (seciliAkim === "tümü") || (esAkim === seciliAkim);
        const aramaUygun = !q ||
            String(es.ad || "").toLocaleLowerCase("tr").includes(q) ||
            String(es.sanatci || "").toLocaleLowerCase("tr").includes(q) ||
            esAkim.includes(q) ||
            String(es.muze || "").toLocaleLowerCase("tr").includes(q);
        return akimUygun && aramaUygun;
    }});
}}

function sayfaCiz() {{
    const liste = filtrelenmisEserler();
    const toplamSayfa = Math.max(1, Math.ceil(liste.length / SAYFA_BASI));
    if (aktifSayfa > toplamSayfa) aktifSayfa = toplamSayfa;
    if (aktifSayfa < 1) aktifSayfa = 1;

    const baslangic = (aktifSayfa - 1) * SAYFA_BASI;
    const gosterilecek = liste.slice(baslangic, baslangic + SAYFA_BASI);

    const grid = document.getElementById("eserGrid");
    if (gosterilecek.length === 0) {{
        grid.innerHTML = `<div style="grid-column: 1 / -1; text-align:center; padding:32px; color:#dfc09b; font-size:18px;">Arama veya filtre kriterine uygun eser bulunamadı.</div>`;
    }} else {{
        grid.innerHTML = gosterilecek.map(es => `
            <div class="galeri-kart" onclick="eserSec(${{es.id}})">
                <div class="altin-cerceve">
                    ${{kartGorselHtml(es, "cover", "kart")}}
                </div>
                <div class="galeri-kart-alt">
                    <div class="galeri-eser-ad" title="${{metinEsc(es.ad)}}">${{metinEsc(es.ad)}}</div>
                    <div class="galeri-sanatci-ad" title="${{metinEsc(es.sanatci)}}">${{metinEsc(es.sanatci)}}</div>
                </div>
            </div>
        `).join("");
    }}

    document.getElementById("sayfaGostergesi").textContent = `${{aktifSayfa}} / ${{toplamSayfa}}`;
    galeriDurumunuKaydet();
}}

function sayfaDegistir(yon) {{
    aktifSayfa += yon;
    sayfaCiz();
}}

function eserSec(id) {{
    const es = eserVerileri.find(x => x.id === id);
    if (!es) return;
    aktifEserId = id;
    document.getElementById("detayGorsel").innerHTML = kartGorselHtml(es, "cover", "detay");
    document.getElementById("detayAd").textContent = es.ad;
    document.getElementById("detaySanatci").textContent = es.sanatci;
    document.getElementById("detayYil").textContent = es.yil;
    document.getElementById("detayAkim").textContent = es.akim;
    document.getElementById("detayMuze").textContent = es.muze;
    document.getElementById("detayAciklama").textContent = ikiCumleYap(es.aciklama, es);
    favoriDurumGuncelle();
    galeriDurumunuKaydet();
}}

function akimSec(akim, btn) {{
    aktifAkim = akim;
    aktifSayfa = 1;
    document.querySelectorAll(".filtre-btn").forEach(b => b.classList.remove("aktif"));
    if (btn) {{
        btn.classList.add("aktif");
    }} else {{
        document.querySelectorAll(".filtre-btn").forEach(b => {{
            if (b.tagName === "BUTTON" && (b.textContent || "").trim() === akim) {{
                b.classList.add("aktif");
            }}
        }});
    }}
    const secKutusu = document.getElementById("tumAkimlarSec");
    if (secKutusu) {{
        const varMi = Array.from(secKutusu.options).some(o => o.value === akim);
        secKutusu.value = varMi ? akim : "Tümü";
    }}
    sayfaCiz();
}}

function filtrele() {{
    aktifSayfa = 1;
    sayfaCiz();
}}

function favoriDegistir() {{
    const es = eserVerileri.find(x => x.id === aktifEserId);
    if (!es) return;
    const anahtar = "eser_" + es.id;
    let liste = kayitliFavorileriAl();

    if (favoriler.has(aktifEserId)) {{
        favoriler.delete(aktifEserId);
        liste = liste.filter(x => x.anahtar !== anahtar);
    }} else {{
        favoriler.add(aktifEserId);
        if (!liste.some(x => x.anahtar === anahtar)) {{
            const hamDosya = String(es.dosya || "");
            const guvenliDosya = hamDosya.startsWith("data:") ? "" : hamDosya;
            liste.push({{
                anahtar: anahtar,
                tur: "Eser",
                ad: es.ad,
                alt_bilgi: es.sanatci,
                yil: es.yil,
                dosya: guvenliDosya,
                ikon: "🖼️",
                aciklama: ikiCumleYap(es.aciklama, es)
            }});
        }}
    }}
    kayitliFavorileriYaz(liste);
    favoriDurumGuncelle();
}}

function favoriDurumGuncelle() {{
    const eklendi = favoriler.has(aktifEserId);
    document.getElementById("kalpBtn").textContent = eklendi ? "♥" : "♡";
}}

if (ilkDurum.arama) {{
    const aramaInput = document.getElementById("galeriArama");
    if (aramaInput) aramaInput.value = ilkDurum.arama;
}}
if (aktifAkim && aktifAkim !== "Tümü") {{
    document.querySelectorAll(".filtre-btn").forEach(b => b.classList.remove("aktif"));
    document.querySelectorAll(".filtre-btn").forEach(b => {{
        if (b.tagName === "BUTTON" && (b.textContent || "").trim() === aktifAkim) {{
            b.classList.add("aktif");
        }}
    }});
    const secKutusu = document.getElementById("tumAkimlarSec");
    if (secKutusu && Array.from(secKutusu.options).some(o => o.value === aktifAkim)) {{
        secKutusu.value = aktifAkim;
    }}
}}

const listeIlk = filtrelenmisEserler();
const seciliIndex = listeIlk.findIndex(x => String(x.id) === String(aktifEserId));
if (!ilkDurum.sayfaAcikBelirtildi && seciliIndex >= 0) {{
    aktifSayfa = Math.floor(seciliIndex / SAYFA_BASI) + 1;
}}

sayfaCiz();
const listeGuncel = filtrelenmisEserler();
const gosterilecekSecili = listeGuncel.find(x => String(x.id) === String(aktifEserId))
    || listeGuncel[0]
    || eserVerileri[0];
if (gosterilecekSecili) {{
    eserSec(gosterilecekSecili.id);
}}
favoriDurumGuncelle();
</script>
</body>
</html>
"""

    components.html(html_icerik, height=940, scrolling=True)
    sure = time.perf_counter() - t0
    boyut_mb = len(html_icerik.encode("utf-8")) / (1024 * 1024)
    print(f"Galeri sayfası: {boyut_mb:.2f} MB, {sure:.2f} sn")