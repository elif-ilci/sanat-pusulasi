import base64
import html
import json
import os
import sqlite3
import streamlit as st
import streamlit.components.v1 as components

KLASOR = os.path.dirname(os.path.abspath(__file__))
VERITABANI_YOLU = os.path.join(KLASOR, "sanat_pusulasi.db")

# İleride değiştirmek istediğinde bu dosya adını güncellemen yeterli (soluk/sisli yapılmaz)
ARKA_PLAN_DOSYASI = "bilgiarka.png"

SORULAR_VERISI = [
    {
        "id": 1,
        "soru": "Bu ünlü tablo hangi sanatçıya aittir?",
        "dosyalar": [
            "monalisa.webp",
            "monalisa.jpg",
            "monalisa.png",
            "galeri.png",
        ],
        "ikon": "🖼️",
        "secenekler": [
            "Vincent van Gogh",
            "Leonardo da Vinci",
            "Claude Monet",
            "Pablo Picasso",
        ],
        "dogru": 1,
    },
    {
        "id": 2,
        "soru": "Yıldızlı Gece (The Starry Night) hangi sanatçının eseridir?",
        "dosyalar": [
            "yildizligece.webp",
            "yıldızlıgece.webp",
            "yildizligece.jpg",
            "vangogh.jpg",
            "galeri.png",
        ],
        "ikon": "🌌",
        "secenekler": [
            "Vincent van Gogh",
            "Salvador Dalí",
            "Rembrandt",
            "Henri Matisse",
        ],
        "dogru": 0,
    },
    {
        "id": 3,
        "soru": "Nilüferler serisiyle tanınan Empresyonist sanatçı kimdir?",
        "dosyalar": [
            "niluferler.jpg",
            "niluferler.png",
            "niluferler.webp",
            "galeri.png",
        ],
        "ikon": "🪷",
        "secenekler": [
            "Claude Monet",
            "Edgar Degas",
            "Paul Cézanne",
            "Diego Velázquez",
        ],
        "dogru": 0,
    },
    {
        "id": 4,
        "soru": "Bu eser hangi sanatçıya aittir ve hangi akımla anılır?",
        "dosyalar": [
            "ayçiçekleri.jpg",
            "aycicekleri.jpg",
            "ayçiçekleri.webp",
            "galeri.png",
        ],
        "ikon": "🌻",
        "secenekler": [
            "Claude Monet – Empresyonizm",
            "Vincent van Gogh – Post-Empresyonizm",
            "Leonardo da Vinci – Rönesans",
            "Pablo Picasso – Kübizm",
        ],
        "dogru": 1,
    },
    {
        "id": 5,
        "soru": "Kanagawa Açığındaki Büyük Dalga hangi sanat formuna örnektir?",
        "dosyalar": [
            "büyükdalga.jpg",
            "buyukdalga.jpg",
            "büyükdalga.webp",
            "galeri.png",
        ],
        "ikon": "🌊",
        "secenekler": [
            "Ukiyo-e Baskı",
            "Fresk",
            "Mozaik",
            "Vitray",
        ],
        "dogru": 0,
    },
    {
        "id": 6,
        "soru": (
            "Tamamen kuruyan eserin üzerine toz, nem ve dış etkenlere karşı"
            " koruyucu tabaka olarak sürülen saydam malzeme nedir?"
        ),
        "dosyalar": [
            "vernik.jpg",
            "vernik.png",
            "vernik.webp",
            "galeri.png",
        ],
        "ikon": "🖌️",
        "secenekler": [
            "Vernik",
            "Astar",
            "Pastel",
            "Gravür",
        ],
        "dogru": 0,
    },
]


def _mime_turu(dosya_adi: str) -> str:
    uzanti = os.path.splitext(str(dosya_adi or ""))[1].lower()
    if uzanti == ".png":
        return "image/png"
    if uzanti == ".webp":
        return "image/webp"
    return "image/jpeg"


def _resim_b64(dosya_adi: str) -> str:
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
            with open(yol, "rb") as f:
                return base64.b64encode(f.read()).decode()
    return ""


def _ilk_5_skoru_getir() -> list:
    try:
        conn = sqlite3.connect(VERITABANI_YOLU)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS yarisma_skorlari (
                kullanici_adi TEXT PRIMARY KEY,
                en_yuksek_puan INTEGER NOT NULL DEFAULT 0,
                guncellenme_tarihi TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            SELECT kullanici_adi, en_yuksek_puan
            FROM yarisma_skorlari
            ORDER BY en_yuksek_puan DESC, kullanici_adi ASC
            LIMIT 5
        """)
        satirlar = cur.fetchall()
        conn.commit()
        conn.close()
        return [
            {"isim": str(isim), "puan": int(puan)} for isim, puan in satirlar
        ]
    except Exception:
        return []


def _soru_gorsel_html(soru: dict) -> str:
    for dosya in soru.get("dosyalar", []):
        b64 = _resim_b64(dosya)
        if b64:
            mime = _mime_turu(dosya)
            return (
                f'<img src="data:{mime};base64,{b64}" '
                f'alt="{html.escape(soru["soru"])}" '
                'style="width:100%; height:100%; max-width:100%; max-height:100%;'
                " box-sizing:border-box; object-fit:contain; object-position:center;"
                ' padding:6px; display:block;">'
            )
    ikon = html.escape(soru.get("ikon", "🎨"))
    return (
        '<div style="width:100%; height:100%; display:flex; align-items:center;'
        ' justify-content:center; font-size:52px; background:radial-gradient(circle,'
        f' #3b2d23 0%, #1a1412 100%); color:#ebd0ab;">{ikon}</div>'
    )


def render_yarisma():
    kullanici_ham = str(st.session_state.get("kullanici", "Elif"))
    kullanici_html = html.escape(kullanici_ham)
    kullanici_js = kullanici_ham.replace("\\", "\\\\").replace("'", "\\'")

    st.markdown(
        """
        <style>
        #MainMenu, header, footer, [data-testid="stHeader"] {display: none !important;}
        .stApp, [data-testid="stAppViewContainer"], .main, .block-container {
            background: #14100e !important;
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

    sorular_zengin = [
        {**s, "gorsel_html": _soru_gorsel_html(s)} for s in SORULAR_VERISI
    ]

    arka_b64 = _resim_b64(ARKA_PLAN_DOSYASI)
    arka_plan_url = (
        f"data:{_mime_turu(ARKA_PLAN_DOSYASI)};base64,{arka_b64}"
        if arka_b64
        else ""
    )

    ilk_skorlar_js = json.dumps(_ilk_5_skoru_getir(), ensure_ascii=False)
    sorular_js = json.dumps(sorular_zengin, ensure_ascii=False)

    html_icerik = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,400;1,500&display=swap" rel="stylesheet">
<style>
*, *::before, *::after {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}}
body {{
    background: linear-gradient(155deg, #251b15 0%, #17120f 55%, #110d0b 100%);
    font-family: 'Cormorant Garamond', Georgia, serif;
    color: #f4e6d2;
    min-height: 100vh;
    width: 100%;
    display: flex;
    overflow-x: hidden;
    position: relative;
}}
.arka-plan-gorsel {{
    position: fixed;
    inset: 0;
    background: url("{arka_plan_url}") center center / cover no-repeat;
    z-index: 0;
    pointer-events: none;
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
    width: calc(100% - 260px);
    padding: 2px 28px 10px 28px;
    position: relative;
    z-index: 2;
    display: flex;
    flex-direction: column;
    gap: 4px;
}}
.ust-band {{
    display: grid;
    grid-template-columns: 1fr auto 1fr;
    align-items: center;
    gap: 14px;
    max-width: 1180px;
    width: 100%;
    height: 48px;
    margin: 0 auto;
}}
.ust-sol-marka {{
    justify-self: start;
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(19, 14, 11, 0.84);
    border: 1px solid rgba(214, 173, 124, 0.35);
    border-radius: 999px;
    padding: 5px 14px;
    color: #ebd0ab;
    font-size: 15.5px;
    font-weight: 600;
}}
.baslik-madalyon {{
    justify-self: center;
    background: rgba(20, 15, 12, 0.92);
    border: 1.5px solid #d4a66a;
    border-radius: 999px;
    padding: 3px 30px;
    text-align: center;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.55);
}}
.baslik-madalyon h1 {{
    font-size: 25px;
    font-weight: 600;
    color: #f6e7d2;
    line-height: 1.02;
}}
.baslik-madalyon p {{
    font-style: italic;
    font-size: 12.5px;
    color: #dfc098;
    line-height: 1.08;
    margin-top: 1px;
}}
.sag-profil-btn {{
    justify-self: end;
    width: 38px;
    height: 38px;
    border-radius: 50%;
    background: rgba(20, 15, 12, 0.88);
    border: 1.5px solid rgba(214, 173, 124, 0.55);
    color: #e6c293;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 17px;
    cursor: pointer;
}}
.gosterge-satir {{
    display: grid;
    grid-template-columns: 1fr auto 1fr;
    align-items: center;
    gap: 16px;
    max-width: 1040px;
    width: 100%;
    height: 66px;
    margin: 2px auto 0 auto;
}}
.hap-rozet {{
    background: rgba(22, 16, 13, 0.88);
    border: 1px solid rgba(214, 173, 124, 0.44);
    border-radius: 999px;
    padding: 6px 20px;
    height: 50px;
    display: inline-flex;
    align-items: center;
    gap: 11px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
}}
.hap-rozet.sol {{ justify-self: start; }}
.hap-rozet.sag {{ justify-self: end; }}
.hap-etiket {{ font-size: 14px; color: #d8b78e; line-height: 1.05; }}
.hap-deger {{ font-size: 22px; font-weight: 700; color: #f7e8d4; line-height: 1.05; }}
.sure-halka {{
    width: 58px;
    height: 58px;
    flex-shrink: 0;
    border-radius: 50%;
    background: rgba(22, 16, 13, 0.94);
    border: 2.5px solid #e7bc7d;
    box-shadow: 0 0 18px rgba(231, 188, 125, 0.45);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 25px;
    font-weight: 700;
    color: #fae9d2;
    transform: translateY(6px);
    position: relative;
    z-index: 5;
}}
.yarisma-izgara {{
    display: grid;
    grid-template-columns: 94px minmax(0, 1fr) 240px;
    gap: 16px;
    align-items: center;
    max-width: 1180px;
    width: 100%;
    height: 374px;
    margin: 0 auto;
}}
.joker-sutun {{
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
    height: 242px;
}}
.joker-btn {{
    width: 72px;
    height: 72px;
    flex-shrink: 0;
    border-radius: 50%;
    background: rgba(22, 16, 13, 0.88);
    border: 1.5px solid rgba(214, 173, 124, 0.48);
    color: #f2dfc4;
    font-family: 'Cormorant Garamond', Georgia, serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 2px;
    cursor: pointer;
    box-shadow: 0 8px 18px rgba(0, 0, 0, 0.45);
    transition: all 0.2s ease;
    padding: 4px;
}}
.joker-btn:hover:not(:disabled) {{
    border-color: #f0c98e;
    transform: translateY(-2px);
}}
.joker-btn:disabled {{
    opacity: 0.42;
    cursor: not-allowed;
}}
.joker-ikon {{ font-size: 18px; color: #e5bc82; line-height: 1; }}
.joker-yazi {{ font-size: 12.5px; font-weight: 600; line-height: 1.08; color: #ebd2b2; }}
.merkez-alan {{
    display: flex;
    flex-direction: column;
    gap: 12px;
    height: 374px;
    min-width: 0;
}}
.soru-kart {{
    background: rgba(21, 16, 13, 0.9);
    border: 1.5px solid rgba(214, 173, 124, 0.48);
    border-radius: 20px;
    padding: 14px 20px;
    display: grid;
    grid-template-columns: 300px minmax(0, 1fr);
    gap: 20px;
    align-items: center;
    height: 242px;
    box-shadow: 0 14px 32px rgba(0, 0, 0, 0.58);
    overflow: hidden;
}}
.soru-gorsel {{
    width: 300px;
    height: 208px;
    flex-shrink: 0;
    border-radius: 14px;
    overflow: hidden;
    border: 1.5px solid rgba(214, 173, 124, 0.48);
    background: radial-gradient(circle, #2a201b 0%, #18120f 100%);
    display: flex;
    align-items: center;
    justify-content: center;
}}
.soru-metin {{
    text-align: center;
    font-size: 25px;
    font-weight: 600;
    line-height: 1.22;
    color: #f6e7d2;
    padding: 0 8px;
    max-height: 202px;
    overflow: hidden;
    display: -webkit-box;
    -webkit-line-clamp: 5;
    -webkit-box-orient: vertical;
}}
.siklar-izgara {{
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    gap: 10px 14px;
    height: 120px;
}}
.sik-btn {{
    background: rgba(21, 16, 13, 0.88);
    border: 1.5px solid rgba(214, 173, 124, 0.45);
    border-radius: 999px;
    padding: 0 20px;
    height: 52px;
    color: #f3e4cf;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 19.5px;
    font-weight: 600;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 12px;
    text-align: left;
    transition: all 0.2s ease;
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.42);
    overflow: hidden;
    min-width: 0;
}}
.sik-btn span:last-child {{
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.sik-btn:hover:not(:disabled) {{
    border-color: #f2ca8f;
    box-shadow: 0 0 16px rgba(235, 192, 128, 0.35);
}}
.sik-btn.secili {{
    border-color: #f5cb88;
    box-shadow: 0 0 22px rgba(245, 203, 136, 0.58);
}}
.sik-btn.dogru {{
    border-color: #79d29b;
    background: rgba(29, 64, 44, 0.9);
}}
.sik-btn.yanlis {{
    border-color: #e07a7a;
    background: rgba(74, 28, 28, 0.9);
}}
.sik-btn.gizli {{
    opacity: 0.18;
    pointer-events: none;
}}
.sik-harf {{ color: #e2b87c; font-weight: 700; flex-shrink: 0; }}
.skor-kutusu {{
    background: rgba(21, 16, 13, 0.88);
    border: 1.5px solid rgba(214, 173, 124, 0.46);
    border-radius: 18px;
    padding: 14px 16px;
    height: 242px;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.52);
    overflow: hidden;
}}
.skor-baslik {{
    text-align: center;
    font-size: 20px;
    font-weight: 700;
    color: #f5e6d0;
    padding-bottom: 8px;
    margin-bottom: 8px;
    border-bottom: 1px solid rgba(214, 173, 124, 0.24);
}}
.skor-bos {{
    text-align: center;
    font-style: italic;
    font-size: 15.5px;
    color: #cbb08f;
    padding: 40px 8px;
}}
.skor-satir {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 5px 4px;
    font-size: 17px;
    color: #e8d4b7;
    border-bottom: 1px solid rgba(214, 173, 124, 0.08);
}}
.skor-satir:last-child {{ border-bottom: none; }}
.skor-sira {{ width: 22px; color: #cfa97c; font-weight: 600; }}
.skor-isim {{ flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.skor-puan {{ font-weight: 700; color: #f6e7d2; flex-shrink: 0; }}
.alt-durum-satir {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    max-width: 1180px;
    width: 100%;
    height: 42px;
    margin: 2px auto 0 auto;
}}
.durum-not {{
    font-style: italic;
    font-size: 15.5px;
    color: #f2dfb9;
    background: rgba(20, 15, 12, 0.86);
    border: 1px solid rgba(214, 173, 124, 0.3);
    border-radius: 999px;
    padding: 6px 18px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.aksiyon-hap {{
    background: linear-gradient(90deg, #c99c63 0%, #dfb884 100%);
    color: #1b130e;
    border: none;
    border-radius: 999px;
    padding: 8px 24px;
    height: 38px;
    flex-shrink: 0;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 17px;
    font-weight: 700;
    cursor: pointer;
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.45);
}}
.aksiyon-hap:disabled {{
    opacity: 0.45;
    cursor: not-allowed;
}}
</style>
</head>
<body>
    <div class="arka-plan-gorsel"></div>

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
            <div class="menu-item" onclick="sayfayaGit('favorilerim')"><span class="menu-ikon">⭐</span><span>Favorilerim</span></div>
            <div class="menu-item aktif" onclick="sayfayaGit('yarisma')"><span class="menu-ikon">🏆</span><span>Bilgi Yarışması</span></div>
            <div class="menu-item" onclick="sayfayaGit('sozluk')"><span class="menu-ikon">📖</span><span>Sanat Sözlüğü</span></div>
            <div class="menu-item" onclick="sayfayaGit('muzeler')"><span class="menu-ikon">🏛️</span><span>Müzeler</span></div>
            <div class="menu-item" onclick="sayfayaGit('ayarlar')"><span class="menu-ikon">⚙️</span><span>Ayarlar</span></div>
        </div>
        <div class="menu-alt-not">
            Sanat, keşfetmekle başlar...<br><strong>Hoş geldin, {kullanici_html}</strong>
        </div>
    </aside>

    <main class="ana-icerik">
        <div class="ust-band">
            <div class="ust-sol-marka">
                <span>🧭</span>
                <span>Sanat Pusulası</span>
            </div>

            <div class="baslik-madalyon">
                <h1>Bilgi Yarışması</h1>
                <p>Sanatın izinde, bilginle yarış!</p>
            </div>

            <button type="button" class="sag-profil-btn" title="{kullanici_html}" onclick="sayfayaGit('ayarlar')">👤</button>
        </div>

        <div class="gosterge-satir">
            <div class="hap-rozet sol">
                <span style="font-size:22px; color:#e5bc82;">🏆</span>
                <div>
                    <div class="hap-etiket">Puanın</div>
                    <div class="hap-deger" id="puanDeger">0</div>
                </div>
            </div>

            <div class="sure-halka" id="sureDeger">15</div>

            <div class="hap-rozet sag">
                <span style="font-size:20px; color:#e5bc82;">🚩</span>
                <div>
                    <div class="hap-etiket">Soru</div>
                    <div class="hap-deger" id="soruSayac">1 / 6</div>
                </div>
            </div>
        </div>

        <div class="yarisma-izgara">
            <div class="joker-sutun">
                <button type="button" class="joker-btn" id="btn5050" onclick="joker5050()">
                    <span class="joker-ikon">👥</span>
                    <span class="joker-yazi">50/50</span>
                </button>
                <button type="button" class="joker-btn" id="btnYeniden" onclick="yarismayiSifirla()">
                    <span class="joker-ikon">↻</span>
                    <span class="joker-yazi">Yeniden<br>Dene</span>
                </button>
                <button type="button" class="joker-btn" id="btnEkSure" onclick="jokerEkSure()">
                    <span class="joker-ikon">🕒</span>
                    <span class="joker-yazi">Ek Süre<br>(+10 sn)</span>
                </button>
            </div>

            <div class="merkez-alan">
                <div class="soru-kart">
                    <div class="soru-gorsel" id="soruGorsel"></div>
                    <div class="soru-metin" id="soruMetin"></div>
                </div>

                <div class="siklar-izgara" id="siklarIzgara"></div>
            </div>

            <aside class="skor-kutusu">
                <div class="skor-baslik">👑 En Yüksek Skorlar</div>
                <div id="skorListesi"></div>
            </aside>
        </div>

        <div class="alt-durum-satir">
            <div class="durum-not" id="durumNot">Bir şık seçerek yarışmaya başla.</div>
            <button type="button" class="aksiyon-hap" id="sonrakiBtn" onclick="sonrakiAdim()" disabled>Sonraki Soru →</button>
        </div>
    </main>

<script>
const SORULAR = {sorular_js};
const AKTIF_KULLANICI = "{kullanici_js}";
const ILK_SKORLAR = {ilk_skorlar_js};
const SKOR_DEPO_ANAHTARI = "sanat_pusulasi_yarisma_skorlari_v1";

let soruIndeks = 0;
let puan = 0;
let kalanSure = 15;
let zamanlayici = null;
let cevaplandi = false;
let joker50Kullanildi = false;
let jokerSureKullanildi = false;

function sayfayaGit(hedef) {{
    const btn = window.parent.document.querySelector(".st-key-gecis_" + hedef + " button");
    if (btn) btn.click();
}}

function skorHaritasinaEkle(harita, kayit) {{
    if (!kayit) return;
    const ad = String(kayit.isim || "").trim();
    if (!ad) return;
    const anahtar = ad.toLocaleLowerCase("tr");
    const deger = Number(kayit.puan) || 0;
    if (!harita.has(anahtar) || deger > harita.get(anahtar).puan) {{
        harita.set(anahtar, {{ isim: ad, puan: deger }});
    }}
}}

function skorKayitlariniAl() {{
    const harita = new Map();
    ILK_SKORLAR.forEach(k => skorHaritasinaEkle(harita, k));
    try {{
        const ham = window.parent.localStorage.getItem(SKOR_DEPO_ANAHTARI);
        const dizi = ham ? JSON.parse(ham) : [];
        if (Array.isArray(dizi)) dizi.forEach(k => skorHaritasinaEkle(harita, k));
    }} catch (e) {{}}
    return Array.from(harita.values());
}}

function skorKayitlariniYaz(dizi) {{
    try {{
        window.parent.localStorage.setItem(SKOR_DEPO_ANAHTARI, JSON.stringify(dizi));
    }} catch (e) {{}}
}}

function puanSenkronizeEt(yeniPuan) {{
    if (yeniPuan <= 0) return;
    const kayitlar = skorKayitlariniAl();
    const anahtar = AKTIF_KULLANICI.toLocaleLowerCase("tr");
    const mevcut = kayitlar.find(x => x.isim.toLocaleLowerCase("tr") === anahtar);
    if (mevcut) {{
        if (yeniPuan > mevcut.puan) mevcut.puan = yeniPuan;
    }} else {{
        kayitlar.push({{ isim: AKTIF_KULLANICI, puan: yeniPuan }});
    }}
    skorKayitlariniYaz(kayitlar);

    try {{
        const b64 = btoa(unescape(encodeURIComponent(JSON.stringify({{
            kullanici: AKTIF_KULLANICI,
            puan: yeniPuan
        }}))));
        const url = new URL(window.parent.location.href);
        url.searchParams.set("skor_kayit", b64);
        window.parent.history.replaceState({{}}, "", url.toString());
    }} catch (e) {{}}
}}

function skorTablosunuCiz() {{
    const sirali = skorKayitlariniAl().sort((a, b) => b.puan - a.puan).slice(0, 5);
    const listeEl = document.getElementById("skorListesi");

    if (sirali.length === 0) {{
        listeEl.innerHTML = `<div class="skor-bos">Henüz skor kaydı yok.</div>`;
        return;
    }}

    listeEl.innerHTML = sirali.map((k, idx) => `
        <div class="skor-satir">
            <span class="skor-sira">${{idx + 1}}</span>
            <span class="skor-isim">${{k.isim}}</span>
            <span class="skor-puan">${{k.puan}}</span>
        </div>
    `).join("");
}}

function sayaciBaslat() {{
    clearInterval(zamanlayici);
    document.getElementById("sureDeger").textContent = kalanSure;
    zamanlayici = setInterval(() => {{
        if (cevaplandi) return;
        kalanSure -= 1;
        document.getElementById("sureDeger").textContent = Math.max(0, kalanSure);
        if (kalanSure <= 0) {{
            clearInterval(zamanlayici);
            cevaplandi = true;
            sikKilitleVeGoster(-1);
            document.getElementById("durumNot").textContent = "Süre doldu! Doğru yanıt vurgulandı.";
            document.getElementById("sonrakiBtn").disabled = false;
        }}
    }}, 1000);
}}

function sikKilitleVeGoster(secilenIdx) {{
    const s = SORULAR[soruIndeks];
    document.querySelectorAll(".sik-btn").forEach((btn, i) => {{
        btn.disabled = true;
        if (i === s.dogru) btn.classList.add("dogru");
        if (i === secilenIdx && i !== s.dogru) btn.classList.add("yanlis");
        if (i === secilenIdx) btn.classList.add("secili");
    }});
}}

function sikSec(idx) {{
    if (cevaplandi) return;
    cevaplandi = true;
    clearInterval(zamanlayici);

    const s = SORULAR[soruIndeks];
    sikKilitleVeGoster(idx);

    if (idx === s.dogru) {{
        const bonus = Math.max(20, kalanSure * 10);
        puan += 100 + bonus;
        document.getElementById("puanDeger").textContent = puan;
        document.getElementById("durumNot").textContent = `Doğru! +${{100 + bonus}} puan kazandın.`;
        puanSenkronizeEt(puan);
    }} else {{
        document.getElementById("durumNot").textContent = `Yanlış seçim. Doğru şık: ${{s.secenekler[s.dogru]}}`;
    }}

    skorTablosunuCiz();
    document.getElementById("sonrakiBtn").disabled = false;
}}

function joker5050() {{
    if (joker50Kullanildi || cevaplandi) return;
    joker50Kullanildi = true;
    document.getElementById("btn5050").disabled = true;

    const s = SORULAR[soruIndeks];
    const butonlar = document.querySelectorAll(".sik-btn");
    const yanlisIndeksler = [0, 1, 2, 3].filter(i => i !== s.dogru);
    yanlisIndeksler.sort(() => Math.random() - 0.5);
    yanlisIndeksler.slice(0, 2).forEach(i => butonlar[i].classList.add("gizli"));
    document.getElementById("durumNot").textContent = "50/50 jokeri kullanıldı; iki yanlış şık elendi.";
}}

function jokerEkSure() {{
    if (jokerSureKullanildi || cevaplandi) return;
    jokerSureKullanildi = true;
    document.getElementById("btnEkSure").disabled = true;
    kalanSure += 10;
    document.getElementById("sureDeger").textContent = kalanSure;
    document.getElementById("durumNot").textContent = "Ek süre (+10 sn) eklendi!";
}}

function soruyuCiz() {{
    const s = SORULAR[soruIndeks];
    cevaplandi = false;
    kalanSure = 15;

    document.getElementById("soruSayac").textContent = `${{soruIndeks + 1}} / ${{SORULAR.length}}`;
    document.getElementById("soruGorsel").innerHTML = s.gorsel_html;
    document.getElementById("soruMetin").textContent = s.soru;
    document.getElementById("sonrakiBtn").disabled = true;
    document.getElementById("sonrakiBtn").textContent =
        (soruIndeks === SORULAR.length - 1) ? "Yarışmayı Bitir ✓" : "Sonraki Soru →";
    document.getElementById("durumNot").textContent = "Süre başladı; doğru yanıtı seç.";

    const harfler = ["A)", "B)", "C)", "D)"];
    document.getElementById("siklarIzgara").innerHTML = s.secenekler.map((metin, i) => `
        <button type="button" class="sik-btn" onclick="sikSec(${{i}})">
            <span class="sik-harf">${{harfler[i]}}</span>
            <span>${{metin}}</span>
        </button>
    `).join("");

    sayaciBaslat();
}}

function sonrakiAdim() {{
    if (soruIndeks < SORULAR.length - 1) {{
        soruIndeks += 1;
        soruyuCiz();
    }} else {{
        clearInterval(zamanlayici);
        puanSenkronizeEt(puan);
        skorTablosunuCiz();
        document.getElementById("soruMetin").textContent =
            `Yarışma tamamlandı! Toplam Puanın: ${{puan}}`;
        document.getElementById("durumNot").textContent =
            "Skorun kaydedildi. Tekrar oynamak için 'Yeniden Dene' butonuna basabilirsin.";
        document.getElementById("sonrakiBtn").disabled = true;
    }}
}}

function yarismayiSifirla() {{
    clearInterval(zamanlayici);
    soruIndeks = 0;
    puan = 0;
    joker50Kullanildi = false;
    jokerSureKullanildi = false;
    document.getElementById("puanDeger").textContent = "0";
    document.getElementById("btn5050").disabled = false;
    document.getElementById("btnEkSure").disabled = false;
    skorTablosunuCiz();
    soruyuCiz();
}}

skorTablosunuCiz();
soruyuCiz();
</script>
</body>
</html>
"""

    components.html(html_icerik, height=780, scrolling=False)