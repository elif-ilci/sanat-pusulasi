import base64
import html
import json
import os
import sqlite3
import urllib.parse
import streamlit as st
import streamlit.components.v1 as components

KLASOR = os.path.dirname(os.path.abspath(__file__))
ARKA_PLAN_DOSYASI = "favori.png"


def _yerel_dosya_bul(dosya_adi):
    if not dosya_adi:
        return ""
    temiz = str(dosya_adi).strip().replace("\\", "/").lstrip("/")
    adaylar = [
        os.path.join(KLASOR, "assets", temiz),
        os.path.join(KLASOR, "assets", os.path.basename(temiz)),
        os.path.join(KLASOR, temiz),
    ]
    for yol in adaylar:
        if os.path.isfile(yol):
            return yol
    return ""


def resim_b64(dosya_adi):
    yol = _yerel_dosya_bul(dosya_adi)
    if yol:
        with open(yol, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""


def _dosya_data_uri(dosya_adi):
    b64 = resim_b64(dosya_adi)
    if not b64:
        return ""
    uzanti = os.path.splitext(str(dosya_adi))[1].lower()
    mime = "image/png" if uzanti == ".png" else "image/jpeg"
    return f"data:{mime};base64,{b64}"


def _portre_url_duzelt(url):
    temiz = (url or "").strip()
    if not temiz:
        return ""
    if "Special:FilePath/" in temiz:
        ham_dosya = temiz.split("Special:FilePath/", 1)[-1].split("?", 1)[0]
        dosya_adi = urllib.parse.unquote(ham_dosya).replace(" ", "_").strip()
        if dosya_adi:
            return (
                "https://commons.wikimedia.org/wiki/Special:FilePath/"
                + urllib.parse.quote(dosya_adi, safe="()_-.")
                + "?width=500"
            )
    if "upload.wikimedia.org" in temiz and "/thumb/" in temiz:
        sonra = temiz.split("/thumb/", 1)[1]
        parcalar = [p for p in sonra.split("/") if p]
        if len(parcalar) >= 3:
            dosya_adi = urllib.parse.unquote(parcalar[2]).replace(" ", "_")
            return (
                "https://commons.wikimedia.org/wiki/Special:FilePath/"
                + urllib.parse.quote(dosya_adi, safe="()_-.")
                + "?width=500"
            )
    return temiz.replace("width=600", "width=500")


def _veritabanindan_gorsel_haritasi():
    harita = {}
    vt_yolu = os.path.join(KLASOR, "sanat_pusulasi.db")
    if not os.path.exists(vt_yolu):
        return harita
    try:
        baglanti = sqlite3.connect(vt_yolu)
        cursor = baglanti.cursor()
        try:
            cursor.execute("SELECT id, COALESCE(gorsel_url, '') FROM tablolar")
            for eid, gurl in cursor.fetchall():
                gurl = _portre_url_duzelt(gurl)
                if gurl:
                    harita[f"eser_{eid}"] = gurl
        except sqlite3.OperationalError:
            pass
        try:
            cursor.execute("SELECT id, COALESCE(portre_url, '') FROM sanatcilar")
            for sid, purl in cursor.fetchall():
                purl = _portre_url_duzelt(purl)
                if purl:
                    harita[f"sanatci_{sid}"] = purl
        except sqlite3.OperationalError:
            pass
        baglanti.close()
    except sqlite3.Error:
        pass
    return harita


def _gorsel_etiketi(dosya_adi, ikon="🖼️", stil=""):
    b64 = resim_b64(dosya_adi)
    if not b64:
        return (
            f'<div style="{stil} display:flex; align-items:center;'
            ' justify-content:center; background:linear-gradient(145deg,'
            ' #2e2521, #191418); color:#d9b088; font-size:42px;">'
            f"{ikon}</div>"
        )
    uzanti = os.path.splitext(dosya_adi)[1].lower()
    mime = "image/png" if uzanti == ".png" else "image/jpeg"
    return (
        f'<img src="data:{mime};base64,{b64}" style="{stil} object-fit:cover;'
        ' display:block;">'
    )


def render_favorilerim():
    st.markdown(
        """
        <style>
        #MainMenu, header, footer, [data-testid="stHeader"] {display: none !important;}
        .stApp, [data-testid="stAppViewContainer"], .main, .block-container {
            background: #17141a !important;
            padding: 0 !important;
            margin: 0 !important;
            max-width: 100vw !important;
            width: 100vw !important;
            overflow-x: hidden !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    kullanici_ham = str(st.session_state.get("kullanici", "Elif"))
    kullanici = html.escape(kullanici_ham)
    kullanici_js = json.dumps(kullanici_ham, ensure_ascii=False)
    favoriler = st.session_state.get("favoriler", [])
    vt_gorsel_haritasi = _veritabanindan_gorsel_haritasi()
    vitrin_gorseli = _gorsel_etiketi(
        "fav.jpg", "🏛️", "width:100%; height:100%; display:block;"
    )

    zengin_favoriler = []
    yerel_gorsel_haritasi = {}

    for yedek_dosya in ("sanat.png", "galeri.png", "fav.jpg"):
        uri = _dosya_data_uri(yedek_dosya)
        if uri:
            yerel_gorsel_haritasi["__yedek__"] = uri
            break

    for item in favoriler:
        anahtar = str(item.get("anahtar", ""))
        ham_dosya = (
            item.get("dosya") or vt_gorsel_haritasi.get(anahtar) or ""
        ).strip()
        dosya = (
            _portre_url_duzelt(ham_dosya)
            if (
                ham_dosya.startswith("http://") or ham_dosya.startswith("https://")
            )
            else ham_dosya
        )

        if dosya and not (
            dosya.startswith("http://")
            or dosya.startswith("https://")
            or dosya.startswith("data:")
        ):
            uri = _dosya_data_uri(dosya)
            if uri:
                yerel_gorsel_haritasi[dosya] = uri

        zengin_favoriler.append({**item, "dosya": dosya})

    favoriler_js = json.dumps(zengin_favoriler, ensure_ascii=False)
    yerel_harita_js = json.dumps(yerel_gorsel_haritasi, ensure_ascii=False)
    vt_harita_js = json.dumps(vt_gorsel_haritasi, ensure_ascii=False)

    arka_b64 = resim_b64(ARKA_PLAN_DOSYASI)
    if arka_b64:
        uzanti = os.path.splitext(ARKA_PLAN_DOSYASI)[1].lower()
        mime = "image/png" if uzanti == ".png" else "image/jpeg"
        arka_plan_css = (
            "linear-gradient(155deg, rgba(45, 35, 31, 0.42) 0%, rgba(28, 23, 26,"
            " 0.52) 52%, rgba(19, 16, 21, 0.62) 100%),"
            f' url("data:{mime};base64,{arka_b64}") center center / cover no-repeat'
            " fixed"
        )
    else:
        arka_plan_css = (
            "radial-gradient(ellipse at 26% 18%, rgba(214,160,110,.22) 0%,"
            " transparent 48%), radial-gradient(ellipse at 75% 25%,"
            " rgba(196,144,92,.14) 0%, transparent 52%), linear-gradient(155deg,"
            " #2d231f 0%, #1c171a 52%, #131015 100%)"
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

/* Sol Sabit Menü */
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

/* Ana İçerik */
.ana-icerik {{
    margin-left: 260px;
    padding: 18px 28px 20px 28px;
    width: calc(100% - 260px);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}}

/* Üst Satır */
.ust-satir {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 18px;
}}
.baslik-grup {{
    display: flex;
    align-items: center;
    gap: 16px;
}}
.sayfa-baslik {{
    font-size: 46px;
    color: #f3e2cc;
    font-weight: 600;
    line-height: 1.02;
}}
.sayfa-alt {{
    font-style: italic;
    font-size: 18px;
    color: #dfc09b;
    margin-top: 3px;
}}
.ust-sag {{
    display: flex;
    align-items: center;
    gap: 14px;
    margin-top: 8px;
}}
.arama-kutu {{
    width: 390px;
    max-width: 100%;
    display: flex;
    align-items: center;
    background: rgba(17, 13, 16, 0.82);
    border: 1px solid rgba(232, 201, 163, 0.35);
    border-radius: 999px;
    padding: 8px 18px;
}}
.arama-kutu input {{
    background: transparent;
    border: none;
    color: #f0dfc8;
    font-size: 16px;
    width: 100%;
    outline: none;
    font-family: 'Cormorant Garamond', Georgia, serif;
    margin-left: 10px;
}}
.arama-kutu input::placeholder {{ color: #9c8468; }}
.profil-rozet {{
    width: 38px;
    height: 38px;
    border-radius: 50%;
    border: 1px solid rgba(232, 201, 163, 0.55);
    background: rgba(24, 19, 22, 0.88);
    color: #ecd0ab;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    flex-shrink: 0;
    cursor: pointer;
    transition: all 0.2s ease;
}}
.profil-rozet:hover {{
    border-color: #f0c98e;
    transform: translateY(-1px);
}}

.baslik-cizgi {{
    display: flex;
    align-items: center;
    gap: 8px;
    width: 440px;
    max-width: 100%;
    margin: 8px 0 16px 0;
    color: #d9b088;
    font-size: 12px;
}}
.baslik-cizgi span {{
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(217,176,136,0.5), transparent);
}}

/* Orta İki Sütun Düzen */
.favori-duzen {{
    display: grid;
    grid-template-columns: 1.85fr 0.78fr;
    gap: 20px;
    align-items: stretch;
}}

/* Sol 3x2 Kart Grid */
.favori-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 15px;
    min-height: 455px;
}}
.favori-kart {{
    position: relative;
    background-color: rgba(18, 14, 17, 0.25);
    background-size: cover;
    background-position: center top;
    background-repeat: no-repeat;
    border: 1px solid rgba(217, 176, 136, 0.34);
    border-radius: 15px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 10px 22px rgba(0,0,0,0.48);
    transition: transform 0.22s ease, border-color 0.22s ease;
}}
.kart-arka-gorsel {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center top;
    display: block;
    z-index: 0;
    pointer-events: none;
}}
.favori-kart > *:not(.kart-arka-gorsel) {{
    position: relative;
    z-index: 1;
}}
.favori-kart:hover {{
    transform: translateY(-2px);
    border-color: #ecd0ab;
}}
.kart-gorsel-alan {{
    position: relative;
    width: 100%;
    height: 162px;
    overflow: hidden;
}}
.kalp-sil-btn {{
    position: absolute;
    top: 9px;
    right: 9px;
    background: rgba(18, 14, 17, 0.55);
    border-radius: 50%;
    width: 30px;
    height: 30px;
    border: 1px solid rgba(232, 201, 163, 0.35);
    color: #e64857;
    font-size: 18px;
    cursor: pointer;
    text-shadow: 0 2px 8px rgba(0,0,0,0.85);
    line-height: 1;
    display: flex;
    align-items: center;
    justify-content: center;
}}
.kart-govde {{
    background: transparent;
    padding: 9px 10px 12px 10px;
    text-align: center;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
}}
.kart-ad {{
    font-size: 18.5px;
    font-weight: 600;
    color: #f3e2cc;
    line-height: 1.15;
    text-shadow: 0 2px 8px rgba(0,0,0,0.95), 0 0 4px rgba(0,0,0,0.95);
}}
.kart-alt-satir {{
    font-style: italic;
    font-size: 13.5px;
    color: #e6cfa9;
    line-height: 1.25;
    margin: 2px 0 8px 0;
    text-shadow: 0 2px 8px rgba(0,0,0,0.95), 0 0 4px rgba(0,0,0,0.95);
}}
.detay-btn {{
    background: linear-gradient(90deg, #b5844c 0%, #dec094 50%, #b5844c 100%);
    color: #1c1517;
    border: 1px solid rgba(240, 213, 176, 0.55);
    border-radius: 999px;
    padding: 5px 15px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 13.5px;
    font-weight: 600;
    cursor: pointer;
}}

.bos-durum {{
    grid-column: 1 / -1;
    background: rgba(18, 14, 17, 0.72);
    border: 1px dashed rgba(217, 176, 136, 0.35);
    border-radius: 16px;
    padding: 48px 24px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
}}
.bos-baslik {{
    font-size: 24px;
    color: #f3e2cc;
    font-weight: 600;
}}
.bos-aciklama {{
    font-style: italic;
    font-size: 16.5px;
    color: #c9b08f;
    max-width: 440px;
}}

/* Sağ Alıntı & Galeri Paneli */
.sag-panel {{
    background: rgba(17, 13, 16, 0.92);
    border: 1.5px solid #c99d66;
    outline: 1px solid rgba(232, 201, 163, 0.25);
    outline-offset: -6px;
    border-radius: 18px;
    padding: 18px 18px 16px 18px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 18px 38px rgba(0,0,0,0.6);
}}
.alinti-tirnak {{
    text-align: center;
    color: #d9b088;
    font-size: 28px;
    line-height: 0.7;
    margin-bottom: 4px;
}}
.alinti-metin {{
    text-align: center;
    font-style: italic;
    font-size: 21px;
    line-height: 1.28;
    color: #f3e2cc;
    margin-bottom: 8px;
}}
.alinti-yazar {{
    text-align: center;
    font-size: 15px;
    color: #c7ab88;
    margin-bottom: 6px;
}}
.panel-ayrac {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 8px 0 12px 0;
    color: #d9b088;
    font-size: 11px;
}}
.panel-ayrac span {{
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(217,176,136,0.45), transparent);
}}
.vitrin-kutu {{
    width: 100%;
    height: 195px;
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(232, 201, 163, 0.3);
    margin-bottom: 14px;
}}
.temizle-btn {{
    width: 100%;
    padding: 9px 14px;
    border-radius: 999px;
    border: 1px solid rgba(232, 201, 163, 0.35);
    background: rgba(25, 20, 23, 0.92);
    color: #e6d0b1;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 15px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    transition: all 0.2s ease;
}}
.temizle-btn:hover {{
    border-color: #ecd0ab;
    color: #f7ebd9;
}}

/* Alt Bilgi & Sayfalama */
.alt-satir {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 14px;
    padding-top: 4px;
}}
.toplam-rozet {{
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 16.5px;
    color: #e6cfae;
}}
.sayfalama {{
    display: flex;
    align-items: center;
    gap: 14px;
    color: #e6cfae;
    font-size: 16px;
    margin-right: 28%;
}}
.sayfa-ok {{
    width: 30px;
    height: 30px;
    border-radius: 50%;
    border: 1px solid rgba(232, 201, 163, 0.45);
    background: rgba(20, 16, 19, 0.85);
    color: #ecd0ab;
    cursor: pointer;
    font-size: 15px;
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
            <div class="menu-item" onclick="sayfayaGit('galeri')"><span class="menu-ikon">🎨</span><span>Sanat Galerisi</span></div>
            <div class="menu-item" onclick="sayfayaGit('sanatcilar')"><span class="menu-ikon">👥</span><span>Sanatçılar</span></div>
            <div class="menu-item" onclick="sayfayaGit('akimlar')"><span class="menu-ikon">🏛️</span><span>Sanat Akımları</span></div>
            <div class="menu-item aktif" onclick="sayfayaGit('favorilerim')"><span class="menu-ikon">⭐</span><span>Favorilerim</span></div>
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
        <div>
            <div class="ust-satir">
                <div class="baslik-grup">
                    <svg width="42" height="42" viewBox="0 0 100 100">
                        <polygon points="50,2 56,44 98,50 56,56 50,98 44,56 2,50 44,44" fill="#d9b088"/>
                        <circle cx="50" cy="50" r="4" fill="#241f22"/>
                    </svg>
                    <div>
                        <div class="sayfa-baslik">Favorilerim</div>
                        <div class="sayfa-alt">Beğendiğin eserleri burada bulabilirsin.</div>
                    </div>
                </div>
                <div class="ust-sag">
                    <div class="arama-kutu">
                        <span style="color:#d9b088; font-size:15px;">🔍</span>
                        <input id="favoriArama" type="text" placeholder="Favorilerinde ara..." oninput="sayfa=1; ciz()">
                    </div>
                    <button type="button" class="profil-rozet" title="{kullanici}" onclick="sayfayaGit('ayarlar')">👤</button>
                </div>
            </div>

            <div class="baslik-cizgi"><span></span>✦<span></span></div>

            <div class="favori-duzen">
                <div class="favori-grid" id="favoriGrid"></div>

                <div class="sag-panel">
                    <div>
                        <div class="alinti-tirnak">“</div>
                        <div class="alinti-metin">Sanat,<br>hayatın görünmeyen<br>yüzünü gösterir.”</div>
                        <div class="alinti-yazar">– Oscar Wilde</div>
                        <div class="panel-ayrac"><span></span>✦<span></span></div>
                        <div class="vitrin-kutu">{vitrin_gorseli}</div>
                    </div>
                    <button class="temizle-btn" onclick="tumFavorileriTemizle()">🗑️ Tüm Favorileri Temizle</button>
                </div>
            </div>
        </div>

        <div class="alt-satir">
            <div class="toplam-rozet">
                <span style="color:#e64857;">♥</span>
                <span id="toplamYazi">Toplam 0 Favori</span>
            </div>
            <div class="sayfalama">
                <button class="sayfa-ok" onclick="sayfaDegistir(-1)">‹</button>
                <span id="sayfaGosterge">1 / 1</span>
                <button class="sayfa-ok" onclick="sayfaDegistir(1)">›</button>
            </div>
        </div>
    </div>

<script>
const sunucuFavorileri = {favoriler_js};
const YEREL_GORSELLER = {yerel_harita_js};
const VT_GORSELLER = {vt_harita_js};
const AKTIF_KULLANICI = {kullanici_js};
const DEPO_ANAHTARI = "sanat_pusulasi_favoriler_v1_" + AKTIF_KULLANICI;
const sayfaBoyutu = 6;
let sayfa = 1;

function portreUrlDuzeltJs(url) {{
    const temiz = String(url || "").trim();
    if (!temiz) return "";
    if (temiz.includes("Special:FilePath/")) {{
        const hamDosya = temiz.split("Special:FilePath/").pop().split("?")[0];
        let dosyaAdi = hamDosya;
        try {{ dosyaAdi = decodeURIComponent(hamDosya); }} catch (e) {{}}
        dosyaAdi = dosyaAdi.replace(/\\s+/g, "_").trim();
        if (dosyaAdi) {{
            return "https://commons.wikimedia.org/wiki/Special:FilePath/" + encodeURIComponent(dosyaAdi) + "?width=500";
        }}
    }}
    if (temiz.includes("upload.wikimedia.org") && temiz.includes("/thumb/")) {{
        const parcalar = temiz.split("/thumb/")[1].split("/").filter(Boolean);
        if (parcalar.length >= 3) {{
            let dosyaAdi = parcalar[2];
            try {{ dosyaAdi = decodeURIComponent(parcalar[2]); }} catch (e) {{}}
            dosyaAdi = dosyaAdi.replace(/\\s+/g, "_").trim();
            return "https://commons.wikimedia.org/wiki/Special:FilePath/" + encodeURIComponent(dosyaAdi) + "?width=500";
        }}
    }}
    return temiz.replace("width=600", "width=500");
}}

function gorselSrcCoz(item) {{
    const anahtar = String((item && item.anahtar) || "").trim();
    let ham = String((item && item.dosya) || "").trim();
    if (ham.startsWith("data:") && ham.length > 500000) {{
        ham = "";
    }}
    if (!ham && anahtar && Object.prototype.hasOwnProperty.call(VT_GORSELLER, anahtar)) {{
        ham = String(VT_GORSELLER[anahtar] || "").trim();
    }}
    if (!ham) return YEREL_GORSELLER["__yedek__"] || "";
    if (Object.prototype.hasOwnProperty.call(YEREL_GORSELLER, ham)) {{
        return YEREL_GORSELLER[ham];
    }}
    if (ham.startsWith("http://") || ham.startsWith("https://")) {{
        return portreUrlDuzeltJs(ham);
    }}
    return ham;
}}

function attrGuvenli(src) {{
    return String(src || "")
        .replace(/&/g, "&amp;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
}}

function cssUrlGuvenli(src) {{
    return String(src || "").replace(/"/g, "%22").replace(/'/g, "%27");
}}

function kartArkaResimHtml(item) {{
    const src = gorselSrcCoz(item);
    const yedek = YEREL_GORSELLER["__yedek__"] || "";
    const alt = attrGuvenli(item.ad || "Favori");
    if (!src) return "";
    return `<img class="kart-arka-gorsel" src="${{attrGuvenli(src)}}" data-src="${{attrGuvenli(src)}}" data-yedek="${{attrGuvenli(yedek)}}" data-retry="0" alt="${{alt}}" referrerpolicy="no-referrer"
         onerror="var r=Number(this.dataset.retry||0); var s=this.dataset.src||''; var y=this.dataset.yedek||''; if(r===0&&s&&!s.startsWith('data:')){{this.dataset.retry='1'; this.src=s+(s.includes('?')?'&':'?')+'t='+Date.now(); return;}} if(y&&this.dataset.fb!=='1'){{this.dataset.fb='1'; this.src=y; return;}} this.style.display='none';">`;
}}

function favorileriOku() {{
    try {{
        const ham = window.parent.localStorage.getItem(DEPO_ANAHTARI);
        if (ham !== null) {{
            const dizi = JSON.parse(ham);
            if (Array.isArray(dizi)) return dizi;
        }}
    }} catch (e) {{}}
    return sunucuFavorileri;
}}

function favorileriYaz(dizi) {{
    try {{
        window.parent.localStorage.setItem(DEPO_ANAHTARI, JSON.stringify(dizi));
    }} catch (e) {{}}
}}

let tumFavoriler = favorileriOku();

function sayfayaGit(hedef) {{
    const btn = window.parent.document.querySelector(".st-key-gecis_" + hedef + " button");
    if (btn) btn.click();
}}

function favoriSil(anahtar) {{
    tumFavoriler = tumFavoriler.filter(x => x.anahtar !== anahtar);
    favorileriYaz(tumFavoriler);
    ciz();
}}

function tumFavorileriTemizle() {{
    tumFavoriler = [];
    favorileriYaz(tumFavoriler);
    sayfa = 1;
    ciz();
}}

function filtrelenmisListe() {{
    const q = document.getElementById("favoriArama").value.toLowerCase().trim();
    if (!q) return tumFavoriler;
    return tumFavoriler.filter(x =>
        (x.ad || "").toLowerCase().includes(q) ||
        (x.alt_bilgi || "").toLowerCase().includes(q) ||
        (x.yil || "").toLowerCase().includes(q) ||
        (x.tur || "").toLowerCase().includes(q)
    );
}}

function ciz() {{
    const liste = filtrelenmisListe();
    const toplamSayfa = Math.max(1, Math.ceil(liste.length / sayfaBoyutu));
    if (sayfa > toplamSayfa) sayfa = toplamSayfa;
    const baslangic = (sayfa - 1) * sayfaBoyutu;
    const gosterilecek = liste.slice(baslangic, baslangic + sayfaBoyutu);

    const grid = document.getElementById("favoriGrid");
    if (liste.length === 0) {{
        grid.innerHTML = `
            <div class="bos-durum">
                <div class="bos-baslik">Henüz favori eklenmedi</div>
                <div class="bos-aciklama">Sanat Galerisi veya Sanatçılar sayfasından beğendiğin eser ve sanatçıları favorilerine ekleyebilirsin.</div>
            </div>
        `;
    }} else {{
        grid.innerHTML = gosterilecek.map(item => {{
            const gorselSrc = gorselSrcCoz(item);
            const arkaStil = (gorselSrc && !gorselSrc.startsWith("data:"))
                ? `style="background-image: url('${{cssUrlGuvenli(gorselSrc)}}');"`
                : "";
            const anahtarJson = attrGuvenli(JSON.stringify(String(item.anahtar || "")));
            return `
            <div class="favori-kart" ${{arkaStil}}>
                ${{kartArkaResimHtml(item)}}
                <div class="kart-gorsel-alan">
                    <button class="kalp-sil-btn" onclick="favoriSil(${{anahtarJson}})" title="Favorilerden Çıkar">♥</button>
                </div>
                <div class="kart-govde">
                    <div class="kart-ad">${{attrGuvenli(item.ad || "")}}</div>
                    <div class="kart-alt-satir">
                        ${{attrGuvenli(item.alt_bilgi || "")}}${{item.yil ? "<br>(" + attrGuvenli(item.yil) + ")" : ""}}
                    </div>
                    <button class="detay-btn" onclick="detayAc(${{anahtarJson}})">Detayları Gör  →</button>
                </div>
            </div>
        `;
        }}).join("");
    }}

    const etiket = tumFavoriler.length === 1 ? "1 Favori" : tumFavoriler.length + " Favori";
    document.getElementById("toplamYazi").textContent = "Toplam " + etiket;
    document.getElementById("sayfaGosterge").textContent = sayfa + " / " + toplamSayfa;
}}

function sayfaDegistir(yon) {{
    const liste = filtrelenmisListe();
    const toplamSayfa = Math.max(1, Math.ceil(liste.length / sayfaBoyutu));
    const yeni = sayfa + yon;
    if (yeni >= 1 && yeni <= toplamSayfa) {{
        sayfa = yeni;
        ciz();
    }}
}}

function detayAc(anahtar) {{
    const item = tumFavoriler.find(x => x.anahtar === anahtar);
    if (!item) return;

    const hamAnahtar = String(item.anahtar || "").trim();
    const parcalar = hamAnahtar.split("_");
    const kayitId = parcalar.length > 1 ? parcalar[1] : hamAnahtar;
    const sanatciMi = hamAnahtar.startsWith("sanatci_") || String(item.tur || "").toLowerCase().includes("sanat");

    try {{
        window.parent.localStorage.setItem(
            "sanat_pusulasi_secili_eser",
            JSON.stringify({{
                anahtar: hamAnahtar,
                id: kayitId,
                ad: item.ad || "",
                sanatci_mod: sanatciMi ? 1 : 0
            }})
        );

        const url = new URL(window.parent.location.href);
        url.searchParams.delete("gorsel");
        url.searchParams.set("detay_anahtar", hamAnahtar);
        url.searchParams.set("detay", "1");
        url.searchParams.set("geri", "favorilerim");

        if (sanatciMi) {{
            url.searchParams.set("sanatci_mod", "1");
            url.searchParams.set("sanatci_id", kayitId);
            url.searchParams.set("sanatci", item.ad || "");
            url.searchParams.delete("eser_id");
            url.searchParams.delete("eser");
            url.searchParams.delete("eser_ad");
        }} else {{
            url.searchParams.set("eser_id", kayitId);
            url.searchParams.set("eser_ad", item.ad || "");
            url.searchParams.delete("eser");
            url.searchParams.delete("sanatci_mod");
            url.searchParams.delete("sanatci_id");
            url.searchParams.delete("sanatci");
        }}

        window.parent.history.replaceState({{}}, "", url.toString());
    }} catch (e) {{}}

    const btn = window.parent.document.querySelector(".st-key-gecis_eser_detay button");
    if (btn) {{
        btn.click();
    }} else if (window.parent) {{
        window.parent.location.reload();
    }}
}}

ciz();
</script>
</body>
</html>
"""

    components.html(html_icerik, height=920, scrolling=True)