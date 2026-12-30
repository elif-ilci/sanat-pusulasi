import base64
import hashlib
import html
import json
import os
import sqlite3
import streamlit as st
import streamlit.components.v1 as components

KLASOR = os.path.dirname(os.path.abspath(__file__))
ASSETS_KLASORU = os.path.join(KLASOR, "assets")
VERITABANI_YOLU = os.path.join(KLASOR, "sanat_pusulasi.db")

ARKA_PLAN_DOSYASI = "gem.jpg"
MUZIK_DOSYASI = "chopin.aac"
MUZIK_VARSAYILAN_URL = (
    "https://upload.wikimedia.org/wikipedia/commons/5/5c/"
    "Frederic_Chopin_-_Nocturne_Eb_major_Opus_9%2C_number_2.ogg"
)
MAX_PROFIL_BOYUT = 2 * 1024 * 1024  # 2 MB

UZANTI_MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}
MIME_UZANTI = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
SES_UZANTI_MIME = {
    ".aac": "audio/aac",
    ".m4a": "audio/mp4",
    ".mp3": "audio/mpeg",
    ".ogg": "audio/ogg",
    ".wav": "audio/wav",
}


def _sifre_ozeti(sifre: str) -> str:
    return hashlib.sha256(sifre.encode("utf-8")).hexdigest()


def _guvenli_kullanici_eki(kullanici_adi: str) -> str:
    temiz = "".join(
        ch if ch.isalnum() or ch in ("_", "-") else "_"
        for ch in (kullanici_adi or "kullanici").strip().lower()
    )
    return temiz or "kullanici"


def _vt_baglan() -> sqlite3.Connection:
    conn = sqlite3.connect(VERITABANI_YOLU, timeout=10)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS kullanicilar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kullanici_adi TEXT UNIQUE NOT NULL,
            sifre_hash TEXT NOT NULL,
            olusturma_zamani TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    kolonlar = [row[1] for row in cursor.execute("PRAGMA table_info(kullanicilar)").fetchall()]
    if "profil_foto" not in kolonlar:
        cursor.execute("ALTER TABLE kullanicilar ADD COLUMN profil_foto TEXT DEFAULT ''")
    conn.commit()
    return conn


def _vt_sifre_guncelle(kullanici_adi: str, yeni_sifre: str) -> tuple[bool, str]:
    k_adi = (kullanici_adi or "").strip()
    if not k_adi:
        return False, "Kullanıcı adı bulunamadı."
    if not yeni_sifre or len(yeni_sifre) < 4:
        return False, "Yeni şifre en az 4 karakter olmalıdır."

    try:
        conn = _vt_baglan()
        cursor = conn.cursor()
        kayit = cursor.execute(
            "SELECT kullanici_adi FROM kullanicilar WHERE LOWER(kullanici_adi) = LOWER(?)",
            (k_adi,),
        ).fetchone()
        if not kayit:
            conn.close()
            return False, "Kullanıcı kaydı veritabanında bulunamadı."

        cursor.execute(
            "UPDATE kullanicilar SET sifre_hash = ? WHERE LOWER(kullanici_adi) = LOWER(?)",
            (_sifre_ozeti(yeni_sifre), k_adi),
        )
        conn.commit()
        conn.close()
        return True, "Şifreniz başarıyla güncellendi."
    except Exception as e:
        return False, f"Şifre güncellenirken hata oluştu: {e}"


def _profil_foto_kaydet(kullanici_adi: str, ham_bayt: bytes, mime: str) -> tuple[bool, str, str]:
    temiz_mime = (mime or "image/jpeg").lower()
    uzanti = MIME_UZANTI.get(temiz_mime)
    if not uzanti:
        return False, "Yalnızca PNG, JPG, WEBP veya GIF görselleri desteklenir.", ""

    if not ham_bayt or len(ham_bayt) > MAX_PROFIL_BOYUT:
        return False, "Profil fotoğrafı en fazla 2 MB olmalıdır.", ""

    os.makedirs(ASSETS_KLASORU, exist_ok=True)
    ek = _guvenli_kullanici_eki(kullanici_adi)

    for eski_uzanti in UZANTI_MIME:
        eski_yol = os.path.join(ASSETS_KLASORU, f"profil_{ek}{eski_uzanti}")
        if os.path.exists(eski_yol):
            try:
                os.remove(eski_yol)
            except OSError:
                pass

    dosya_adi = f"profil_{ek}{uzanti}"
    dosya_yolu = os.path.join(ASSETS_KLASORU, dosya_adi)
    with open(dosya_yolu, "wb") as f:
        f.write(ham_bayt)

    try:
        conn = _vt_baglan()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE kullanicilar SET profil_foto = ? WHERE LOWER(kullanici_adi) = LOWER(?)",
            (dosya_adi, (kullanici_adi or "").strip()),
        )
        conn.commit()
        conn.close()
    except Exception:
        pass

    temiz_uri = f"data:{temiz_mime};base64,{base64.b64encode(ham_bayt).decode('ascii')}"
    return True, "Profil fotoğrafı güncellendi.", temiz_uri


def _profil_foto_sil(kullanici_adi: str) -> tuple[bool, str]:
    ek = _guvenli_kullanici_eki(kullanici_adi)
    for uzanti in UZANTI_MIME:
        yol = os.path.join(ASSETS_KLASORU, f"profil_{ek}{uzanti}")
        if os.path.exists(yol):
            try:
                os.remove(yol)
            except OSError:
                pass

    try:
        conn = _vt_baglan()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE kullanicilar SET profil_foto = '' WHERE LOWER(kullanici_adi) = LOWER(?)",
            ((kullanici_adi or "").strip(),),
        )
        conn.commit()
        conn.close()
    except Exception:
        pass

    return True, "Profil fotoğrafı kaldırıldı."


def _profil_foto_yukle(kullanici_adi: str) -> str:
    temiz_k = (kullanici_adi or "").strip().lower()
    if not temiz_k:
        return ""

    ek = _guvenli_kullanici_eki(temiz_k)
    beklenen_ad = f"profil_{ek}"

    for uzanti, mime in UZANTI_MIME.items():
        yol = os.path.join(ASSETS_KLASORU, f"{beklenen_ad}{uzanti}")
        if os.path.isfile(yol):
            try:
                with open(yol, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("ascii")
                return f"data:{mime};base64,{b64}"
            except OSError:
                pass

    try:
        conn = _vt_baglan()
        cursor = conn.cursor()
        row = cursor.execute(
            "SELECT profil_foto FROM kullanicilar WHERE LOWER(kullanici_adi) = ?",
            (temiz_k,),
        ).fetchone()
        conn.close()
        if row and row[0]:
            kayitli_ad = os.path.basename(str(row[0]))
            if kayitli_ad.startswith(beklenen_ad + "."):
                aday = os.path.join(ASSETS_KLASORU, kayitli_ad)
                if os.path.isfile(aday):
                    uzanti = os.path.splitext(aday)[1].lower()
                    mime = UZANTI_MIME.get(uzanti, "image/jpeg")
                    with open(aday, "rb") as f:
                        b64 = base64.b64encode(f.read()).decode("ascii")
                    return f"data:{mime};base64,{b64}"
    except Exception:
        pass

    return ""


def resim_b64(dosya_adi: str) -> str:
    if not dosya_adi:
        return ""
    yol = os.path.join(ASSETS_KLASORU, dosya_adi)
    if os.path.isfile(yol):
        with open(yol, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""


def _muzik_kaynagi_getir() -> str:
    yol = os.path.join(ASSETS_KLASORU, MUZIK_DOSYASI)
    if os.path.isfile(yol):
        try:
            uzanti = os.path.splitext(yol)[1].lower()
            ses_mime = SES_UZANTI_MIME.get(uzanti, "audio/aac")
            with open(yol, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            return f"data:{ses_mime};base64,{b64}"
        except OSError:
            pass
    return MUZIK_VARSAYILAN_URL


def render_ayarlar():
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
        .st-key-sifre_kopru_form,
        [data-testid="stForm"]:has(.st-key-kopru_sifre_girdi),
        .st-key-kopru_sifre_girdi,
        .st-key-kopru_kaydet_btn,
        .st-key-foto_sil_btn,
        [data-testid="stFileUploader"],
        .st-key-ayar_profil_uploader {
            position: fixed !important;
            left: -99999px !important;
            top: -99999px !important;
            width: 1px !important;
            height: 1px !important;
            overflow: hidden !important;
            opacity: 0 !important;
            pointer-events: none !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    kullanici_ham = str(st.session_state.get("kullanici", "elifilci"))
    kullanici_norm = kullanici_ham.strip().lower()
    kullanici_js = json.dumps(kullanici_ham, ensure_ascii=False)
    kullanici_html = html.escape(kullanici_ham)

    if st.session_state.get("_profil_foto_kullanici") != kullanici_norm:
        st.session_state.pop("profil_foto_b64", None)
        st.session_state["_profil_foto_kullanici"] = kullanici_norm

    uploader_sayac = st.session_state.get("_profil_uploader_sayac", 0)
    yuklenen_foto = st.file_uploader(
        "Profil Fotoğrafı Seç",
        type=["png", "jpg", "jpeg", "webp", "gif"],
        key=f"ayar_profil_uploader_{uploader_sayac}",
        label_visibility="collapsed",
    )
    if yuklenen_foto is not None:
        ok, msg, temiz_uri = _profil_foto_kaydet(
            kullanici_ham,
            yuklenen_foto.getvalue(),
            yuklenen_foto.type or "image/jpeg",
        )
        if ok and temiz_uri:
            st.session_state["profil_foto_b64"] = temiz_uri
            st.session_state["_profil_foto_kullanici"] = kullanici_norm
        st.session_state["_profil_uploader_sayac"] = uploader_sayac + 1
        st.session_state["_ayar_durum_ok"] = ok
        st.session_state["_ayar_durum_msg"] = msg
        st.rerun()

    if st.button("Profili Kaldır", key="foto_sil_btn"):
        ok, msg = _profil_foto_sil(kullanici_ham)
        st.session_state.pop("profil_foto_b64", None)
        st.session_state["_ayar_durum_ok"] = ok
        st.session_state["_ayar_durum_msg"] = msg
        st.rerun()

    with st.form("sifre_kopru_form", clear_on_submit=True):
        kopru_sifre = st.text_input("kopru_sifre", key="kopru_sifre_girdi")
        kopru_gonder = st.form_submit_button("Kaydet", key="kopru_kaydet_btn")

    if kopru_gonder:
        if kopru_sifre:
            ok, msg = _vt_sifre_guncelle(kullanici_ham, kopru_sifre)
            st.session_state["_ayar_durum_ok"] = ok
            st.session_state["_ayar_durum_msg"] = msg
        else:
            st.session_state["_ayar_durum_ok"] = False
            st.session_state["_ayar_durum_msg"] = "Lütfen yeni şifreyi iki alana da girin."
        st.rerun()

    mevcut_foto = st.session_state.get("profil_foto_b64") or _profil_foto_yukle(kullanici_ham)
    if mevcut_foto:
        st.session_state["profil_foto_b64"] = mevcut_foto
    else:
        st.session_state.pop("profil_foto_b64", None)

    durum_ok = st.session_state.pop("_ayar_durum_ok", None)
    durum_msg = st.session_state.pop("_ayar_durum_msg", "")
    durum_sinif = "" if durum_ok is None else ("durum-basari" if durum_ok else "durum-hata")
    durum_js = json.dumps(durum_msg, ensure_ascii=False)

    arka_b64 = resim_b64(ARKA_PLAN_DOSYASI)
    if arka_b64:
        uzanti = os.path.splitext(ARKA_PLAN_DOSYASI)[1].lower()
        mime = UZANTI_MIME.get(uzanti, "image/jpeg")
        arka_plan_url = f"data:{mime};base64,{arka_b64}"
    else:
        arka_plan_url = ""

    muzik_url = _muzik_kaynagi_getir()

    html_icerik = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,400;1,500&display=swap" rel="stylesheet">
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    background:
        radial-gradient(ellipse at 50% 18%, rgba(214,160,110,.20) 0%, transparent 50%),
        linear-gradient(155deg, #2b211d 0%, #1a1518 55%, #120f14 100%);
    font-family: 'Cormorant Garamond', Georgia, serif;
    color: #f0dfc8;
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
    filter: saturate(1.38) contrast(1.12) brightness(1.06);
    z-index: 0;
    pointer-events: none;
}}
.arka-plan-ortu {{
    position: fixed;
    inset: 0;
    background: linear-gradient(
        180deg,
        rgba(19, 15, 16, 0.36) 0%,
        rgba(16, 12, 14, 0.48) 55%,
        rgba(13, 10, 13, 0.60) 100%
    );
    z-index: 1;
    pointer-events: none;
}}

/* muzeler.py ile birebir aynı Sol Menü */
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

/* Ana İçerik */
.ana-icerik {{
    margin-left: 260px;
    padding: 20px 36px 28px 36px;
    width: calc(100% - 260px);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    position: relative;
    z-index: 2;
}}
.sag-ust-profil {{
    position: absolute;
    top: 20px;
    right: 28px;
    width: 40px;
    height: 40px;
    border-radius: 50%;
    border: 1px solid rgba(232, 201, 163, 0.55);
    background: rgba(18, 14, 16, 0.85);
    color: #ecd0ab;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 17px;
    overflow: hidden;
}}
.sag-ust-profil img, .avatar-daire img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}}

/* Üst Pusula ve Başlık */
.ust-blok {{
    width: 100%;
    max-width: 720px;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    margin-top: 2px;
    margin-bottom: 18px;
}}
.pusula-satir {{
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 14px;
    margin-bottom: 4px;
}}
.pusula-cizgi {{
    flex: 1;
    max-width: 240px;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(217,176,136,0.55), transparent);
}}
.sayfa-baslik {{
    font-size: 56px;
    color: #f3e2cc;
    font-weight: 600;
    line-height: 1.04;
    text-shadow: 0 4px 18px rgba(0,0,0,0.65);
}}

/* Ayarlar Kartı */
.ayar-kart {{
    width: 100%;
    max-width: 580px;
    background: rgba(18, 14, 16, 0.84);
    border: 1.5px solid rgba(217, 176, 136, 0.48);
    border-radius: 22px;
    padding: 28px 32px;
    box-shadow: 0 20px 44px rgba(0,0,0,0.65);
}}
.profil-satir {{
    display: flex;
    align-items: center;
    gap: 18px;
    padding-bottom: 20px;
    border-bottom: 1px solid rgba(217, 176, 136, 0.25);
    position: relative;
}}
.avatar-sarmalayici {{
    position: relative;
    flex-shrink: 0;
}}
.avatar-daire {{
    width: 68px;
    height: 68px;
    border-radius: 50%;
    background: rgba(52, 42, 36, 0.9);
    border: 1.5px solid rgba(217, 176, 136, 0.55);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 30px;
    color: #f0dfc8;
    cursor: pointer;
    overflow: hidden;
    padding: 0;
    transition: border-color 0.2s ease, transform 0.2s ease;
}}
.avatar-daire:hover {{
    border-color: #f0c98e;
    transform: scale(1.03);
}}
.profil-menu {{
    display: none;
    position: absolute;
    top: 76px;
    left: 0;
    min-width: 195px;
    background: rgba(22, 17, 20, 0.97);
    border: 1px solid rgba(217, 176, 136, 0.6);
    border-radius: 14px;
    padding: 6px;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.65);
    z-index: 50;
}}
.profil-menu.acik {{
    display: block;
}}
.profil-menu-btn {{
    width: 100%;
    background: transparent;
    border: none;
    border-radius: 10px;
    padding: 9px 14px;
    color: #f3e2cc;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 16.5px;
    font-weight: 600;
    text-align: left;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 8px;
}}
.profil-menu-btn:hover {{
    background: rgba(217, 176, 136, 0.18);
    color: #ffe8c8;
}}
.profil-menu-btn.sil-btn {{
    color: #e87a82;
}}
.profil-menu-btn.sil-btn:hover {{
    background: rgba(232, 122, 130, 0.14);
    color: #ff9aa2;
}}
.kullanici-ad {{
    font-size: 28px;
    color: #f5e6d2;
    font-weight: 600;
    line-height: 1.1;
}}
.kullanici-etiket {{
    font-size: 16px;
    color: #cbb08f;
    margin-top: 2px;
}}

.muzik-satir {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    padding: 15px 0;
    border-bottom: 1px solid rgba(217, 176, 136, 0.25);
}}
.muzik-bilgi {{
    display: flex;
    flex-direction: column;
    gap: 2px;
}}
.muzik-baslik {{
    display: flex;
    align-items: center;
    gap: 9px;
    font-size: 20px;
    color: #f3e2cc;
    font-weight: 600;
}}
.muzik-alt {{
    font-size: 14.5px;
    font-style: italic;
    color: #cbb08f;
    padding-left: 27px;
}}
.muzik-anahtar {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    background: rgba(24, 19, 22, 0.9);
    border: 1px solid rgba(217, 176, 136, 0.45);
    border-radius: 999px;
    padding: 6px 14px 6px 8px;
    cursor: pointer;
    color: #ecd0ab;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 15.5px;
    font-weight: 600;
    transition: all 0.2s ease;
    flex-shrink: 0;
}}
.muzik-anahtar:hover {{
    border-color: #f0c98e;
}}
.anahtar-ray {{
    width: 38px;
    height: 20px;
    border-radius: 999px;
    background: rgba(217, 176, 136, 0.22);
    position: relative;
    transition: background 0.22s ease;
}}
.anahtar-top {{
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: #cbb08f;
    position: absolute;
    top: 3px;
    left: 3px;
    transition: transform 0.22s ease, background 0.22s ease;
}}
.muzik-anahtar.acik {{
    border-color: #e2be8d;
    background: rgba(217, 176, 136, 0.16);
    color: #ffe8c8;
}}
.muzik-anahtar.acik .anahtar-ray {{
    background: linear-gradient(90deg, #c99c63 0%, #e2be8d 100%);
}}
.muzik-anahtar.acik .anahtar-top {{
    transform: translateX(18px);
    background: #1b130e;
}}

.bolum-baslik {{
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 22px;
    color: #f3e2cc;
    font-weight: 600;
    margin: 18px 0 14px 0;
}}
.giris-kutu {{
    display: flex;
    align-items: center;
    background: rgba(24, 19, 22, 0.88);
    border: 1px solid rgba(217, 176, 136, 0.36);
    border-radius: 999px;
    padding: 11px 20px;
    margin-bottom: 13px;
    transition: border-color 0.2s ease;
}}
.giris-kutu:focus-within {{
    border-color: #e2be8d;
}}
.giris-kutu span {{
    color: #d9b088;
    font-size: 16px;
    margin-right: 12px;
    user-select: none;
}}
.giris-kutu input {{
    background: transparent;
    border: none;
    color: #f0dfc8;
    font-size: 17px;
    width: 100%;
    outline: none;
    font-family: 'Cormorant Garamond', Georgia, serif;
}}
.giris-kutu input::placeholder {{
    color: #9e8568;
}}

.kaydet-satir {{
    display: flex;
    justify-content: flex-end;
    margin-bottom: 14px;
}}
.kaydet-btn {{
    background: rgba(28, 22, 25, 0.9);
    border: 1px solid rgba(217, 176, 136, 0.55);
    color: #ecd0ab;
    border-radius: 999px;
    padding: 7px 20px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 15.5px;
    cursor: pointer;
    transition: all 0.2s ease;
}}
.kaydet-btn:hover {{
    background: rgba(217, 176, 136, 0.18);
    color: #f7ebd9;
}}

.durum-mesaj {{
    min-height: 22px;
    font-size: 15.5px;
    font-style: italic;
    margin-bottom: 12px;
    text-align: center;
}}
.durum-hata {{ color: #e87a82; }}
.durum-basari {{ color: #d9b088; }}

.cikis-btn {{
    width: 100%;
    padding: 13px 18px;
    border-radius: 999px;
    border: 1px solid rgba(240, 213, 176, 0.65);
    background: linear-gradient(180deg, #e2be8d 0%, #c4975e 100%);
    color: #1a1315;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 20px;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 8px 20px rgba(0,0,0,0.45);
    transition: transform 0.18s ease;
}}
.cikis-btn:hover {{
    transform: translateY(-1px);
}}
</style>
</head>
<body>
    <div class="arka-plan-gorsel"></div>
    <div class="arka-plan-ortu"></div>

    <div class="sol-menu">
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
            <div class="menu-item" onclick="sayfayaGit('yarisma')"><span class="menu-ikon">🏆</span><span>Bilgi Yarışması</span></div>
            <div class="menu-item" onclick="sayfayaGit('sozluk')"><span class="menu-ikon">📖</span><span>Sanat Sözlüğü</span></div>
            <div class="menu-item" onclick="sayfayaGit('muzeler')"><span class="menu-ikon">🏛️</span><span>Müzeler</span></div>
            <div class="menu-item aktif" onclick="sayfayaGit('ayarlar')"><span class="menu-ikon">⚙️</span><span>Ayarlar</span></div>
        </div>
        <div class="menu-alt-not">
            Sanat, keşfetmekle başlar...<br><strong>Hoş geldin, {kullanici_html}</strong>
        </div>
    </div>

    <div class="ana-icerik">
        <div class="sag-ust-profil" id="sagUstProfil" title="{kullanici_html}">👤</div>

        <div class="ust-blok">
            <div class="pusula-satir">
                <div class="pusula-cizgi"></div>
                <svg width="56" height="56" viewBox="0 0 100 100">
                    <circle cx="50" cy="50" r="34" fill="none" stroke="#d9b088" stroke-width="1.5"/>
                    <circle cx="50" cy="50" r="28" fill="none" stroke="#d9b088" stroke-width="0.6" stroke-dasharray="2 3"/>
                    <polygon points="50,14 54,46 86,50 54,54 50,86 46,54 14,50 46,46" transform="rotate(45 50 50)" fill="#b98a55" opacity="0.8"/>
                    <polygon points="50,2 56,44 98,50 56,56 50,98 44,56 2,50 44,44" fill="#ecd0ab"/>
                    <circle cx="50" cy="50" r="3.5" fill="#241f22"/>
                </svg>
                <div class="pusula-cizgi"></div>
            </div>
            <div class="sayfa-baslik">Ayarlar</div>
        </div>

        <div class="ayar-kart">
            <div class="profil-satir">
                <div class="avatar-sarmalayici">
                    <button type="button" class="avatar-daire" id="avatarBtn" onclick="profilMenusuAcKapat(event)" title="Profil fotoğrafı seçenekleri">👤</button>
                    <div class="profil-menu" id="profilMenu">
                        <button type="button" class="profil-menu-btn" id="profilFotoEylemBtn" onclick="dosyaGezginiAc()">➕ Profil Ekle</button>
                        <button type="button" class="profil-menu-btn sil-btn" id="profilFotoSilBtn" onclick="profilFotoKaldir()" style="display:none;">🗑️ Profili Kaldır</button>
                    </div>
                </div>
                <div>
                    <div class="kullanici-ad" id="kullaniciAdGosterge">{kullanici_html}</div>
                    <div class="kullanici-etiket">Kullanıcı Adı</div>
                </div>
            </div>

            <div class="muzik-satir">
                <div class="muzik-bilgi">
                    <div class="muzik-baslik"><span>🎼</span><span>Arka Plan Müziği</span></div>
                    <div class="muzik-alt">Chopin – Nocturne</div>
                </div>
                <button type="button" class="muzik-anahtar" id="muzikAnahtarBtn" onclick="muzikAcKapat()">
                    <span class="anahtar-ray"><span class="anahtar-top"></span></span>
                    <span id="muzikDurumYazi">Kapalı</span>
                </button>
            </div>

            <div class="bolum-baslik">
                <span>🔑</span>
                <span>Şifre Değiştir</span>
            </div>

            <div class="giris-kutu">
                <span>🔒</span>
                <input id="yeniSifre" type="password" placeholder="Yeni Şifre">
            </div>

            <div class="giris-kutu">
                <span>🔒</span>
                <input id="yeniSifreTekrar" type="password" placeholder="Yeni Şifreyi Tekrar Girin">
            </div>

            <div class="kaydet-satir">
                <button type="button" class="kaydet-btn" onclick="sifreDegistir()">Şifreyi Güncelle</button>
            </div>

            <div class="durum-mesaj" id="durumMesaj"></div>

            <button type="button" class="cikis-btn" onclick="cikisYap()">↪ Çıkış Yap</button>
        </div>
    </div>

<script>
const AKTIF_KULLANICI = {kullanici_js};
const SIFRE_DEPO_ANAHTARI = "sanat_pusulasi_sifreler_v1";
const FOTO_DEPO_ANAHTARI = "sanat_pusulasi_profil_foto_" + AKTIF_KULLANICI.toLocaleLowerCase("tr");
const MUZIK_DEPO_ANAHTARI = "sanat_pusulasi_muzik_acik_v1";
const CIKIS_BAYRAK_ANAHTARI = "sanat_pusulasi_cikis_bekliyor_v1";
const MUZIK_KAYNAK_URL = {json.dumps(muzik_url, ensure_ascii=False)};
const SUNUCU_FOTO = {json.dumps(mevcut_foto, ensure_ascii=False)};

document.getElementById("kullaniciAdGosterge").textContent = AKTIF_KULLANICI;

function attrGuvenli(deger) {{
    return String(deger || "")
        .replace(/&/g, "&amp;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
}}

function ustPencereAl() {{
    try {{
        if (window.parent && window.parent.document) {{
            return window.parent;
        }}
    }} catch (e) {{}}
    return window;
}}

function ustAudioAl() {{
    const hedefWin = ustPencereAl();
    const hedefDoc = hedefWin.document;
    let audio = hedefDoc.getElementById("sanatPusulasiMuzik");
    if (!audio) {{
        audio = hedefDoc.createElement("audio");
        audio.id = "sanatPusulasiMuzik";
        audio.loop = true;
        audio.preload = "auto";
        audio.volume = 0.30;
        audio.src = MUZIK_KAYNAK_URL;
        hedefDoc.body.appendChild(audio);
    }} else if (audio.src !== MUZIK_KAYNAK_URL && MUZIK_KAYNAK_URL) {{
        audio.src = MUZIK_KAYNAK_URL;
    }}

    if (!hedefWin._sanatMuzikTiklamaDinleyici) {{
        hedefWin._sanatMuzikTiklamaDinleyici = true;
        hedefDoc.addEventListener("click", () => {{
            try {{
                const cikisBekliyor = hedefWin.localStorage.getItem(CIKIS_BAYRAK_ANAHTARI) === "1";
                const muzikAcik = hedefWin.localStorage.getItem(MUZIK_DEPO_ANAHTARI) === "1";
                if (!cikisBekliyor && muzikAcik && audio.paused) {{
                    audio.play().catch(() => {{}});
                }}
            }} catch (e) {{}}
        }}, {{ passive: true }});
    }}
    return audio;
}}

function muzikArayuzGuncelle(acikMi) {{
    const btn = document.getElementById("muzikAnahtarBtn");
    const yazi = document.getElementById("muzikDurumYazi");
    if (!btn || !yazi) return;
    if (acikMi) {{
        btn.classList.add("acik");
        yazi.textContent = "Açık";
    }} else {{
        btn.classList.remove("acik");
        yazi.textContent = "Kapalı";
    }}
}}

function muzikSenkronizeEt() {{
    const hedefWin = ustPencereAl();
    const audio = ustAudioAl();
    let tercihAcik = false;
    let cikisBekliyor = false;
    try {{
        tercihAcik = hedefWin.localStorage.getItem(MUZIK_DEPO_ANAHTARI) === "1";
        cikisBekliyor = hedefWin.localStorage.getItem(CIKIS_BAYRAK_ANAHTARI) === "1";
    }} catch (e) {{}}

    if (cikisBekliyor) {{
        audio.pause();
        muzikArayuzGuncelle(false);
        return;
    }}

    if (tercihAcik) {{
        muzikArayuzGuncelle(true);
        if (audio.paused) {{
            audio.play().catch(() => {{}});
        }}
    }} else {{
        audio.pause();
        muzikArayuzGuncelle(false);
    }}
}}

function muzikAcKapat() {{
    const hedefWin = ustPencereAl();
    const audio = ustAudioAl();
    const durumEl = document.getElementById("durumMesaj");

    let suAnAcik = false;
    try {{
        suAnAcik = hedefWin.localStorage.getItem(MUZIK_DEPO_ANAHTARI) === "1" || !audio.paused;
    }} catch (e) {{
        suAnAcik = !audio.paused;
    }}

    if (suAnAcik) {{
        audio.pause();
        try {{
            hedefWin.localStorage.setItem(MUZIK_DEPO_ANAHTARI, "0");
            hedefWin.localStorage.setItem(CIKIS_BAYRAK_ANAHTARI, "0");
        }} catch (e) {{}}
        muzikArayuzGuncelle(false);
    }} else {{
        audio.volume = 0.30;
        try {{
            hedefWin.localStorage.setItem(MUZIK_DEPO_ANAHTARI, "1");
            hedefWin.localStorage.setItem(CIKIS_BAYRAK_ANAHTARI, "0");
        }} catch (e) {{}}
        muzikArayuzGuncelle(true);
        audio.play().then(() => {{
            if (durumEl && durumEl.classList.contains("durum-hata")) {{
                durumEl.textContent = "";
            }}
        }}).catch(() => {{
            if (durumEl) {{
                durumEl.className = "durum-mesaj durum-hata";
                durumEl.textContent = "Ses başlatılamadı; sayfa içinde bir yere tıklayıp tekrar deneyin.";
            }}
        }});
    }}
}}

function profilFotoSenkronizeEt() {{
    const hedefWin = ustPencereAl();
    try {{
        if (SUNUCU_FOTO) {{
            hedefWin.localStorage.setItem(FOTO_DEPO_ANAHTARI, SUNUCU_FOTO);
            return SUNUCU_FOTO;
        }} else {{
            const mevcut = hedefWin.localStorage.getItem(FOTO_DEPO_ANAHTARI) || "";
            if (mevcut) return mevcut;
            hedefWin.localStorage.removeItem(FOTO_DEPO_ANAHTARI);
        }}
    }} catch (e) {{}}
    return SUNUCU_FOTO || "";
}}

function profilFotoUygula(veriUrl) {{
    const avatarBtn = document.getElementById("avatarBtn");
    const sagUst = document.getElementById("sagUstProfil");
    const eylemBtn = document.getElementById("profilFotoEylemBtn");
    const silBtn = document.getElementById("profilFotoSilBtn");
    const guvenliUrl = attrGuvenli(veriUrl);
    const guvenliAd = attrGuvenli(AKTIF_KULLANICI);

    if (veriUrl) {{
        avatarBtn.innerHTML = `<img src="${{guvenliUrl}}" alt="${{guvenliAd}}">`;
        sagUst.innerHTML = `<img src="${{guvenliUrl}}" alt="${{guvenliAd}}">`;
        eylemBtn.textContent = "✏️ Fotoğrafı Güncelle";
        silBtn.style.display = "block";
    }} else {{
        avatarBtn.textContent = "👤";
        sagUst.textContent = "👤";
        eylemBtn.textContent = "➕ Profil Ekle";
        silBtn.style.display = "none";
    }}
}}

function profilMenusuAcKapat(e) {{
    e.stopPropagation();
    document.getElementById("profilMenu").classList.toggle("acik");
}}

document.addEventListener("click", () => {{
    document.getElementById("profilMenu").classList.remove("acik");
}});

function dosyaGezginiAc() {{
    document.getElementById("profilMenu").classList.remove("acik");
    const stFileInput = ustPencereAl().document.querySelector(
        '[data-testid="stFileUploader"] input[type="file"]'
    );
    if (stFileInput) {{
        stFileInput.click();
    }}
}}

function profilFotoKaldir() {{
    document.getElementById("profilMenu").classList.remove("acik");
    try {{
        ustPencereAl().localStorage.removeItem(FOTO_DEPO_ANAHTARI);
    }} catch (e) {{}}
    profilFotoUygula("");
    const silBtn = ustPencereAl().document.querySelector(".st-key-foto_sil_btn button");
    if (silBtn) silBtn.click();
}}

function sayfayaGit(hedef) {{
    muzikSenkronizeEt();
    const btn = ustPencereAl().document.querySelector(".st-key-gecis_" + hedef + " button");
    if (btn) btn.click();
}}

function sifreDegistir() {{
    const s1 = document.getElementById("yeniSifre").value;
    const s2 = document.getElementById("yeniSifreTekrar").value;
    const durumEl = document.getElementById("durumMesaj");
    const hedefWin = ustPencereAl();

    durumEl.className = "durum-mesaj durum-hata";

    if (!s1 || !s2) {{
        durumEl.textContent = "Lütfen yeni şifreyi iki alana da girin.";
        return;
    }}
    if (s1.length < 4) {{
        durumEl.textContent = "Yeni şifre en az 4 karakter olmalıdır.";
        return;
    }}
    if (s1 !== s2) {{
        durumEl.textContent = "Girilen şifreler birbiriyle eşleşmiyor.";
        return;
    }}

    try {{
        const ham = hedefWin.localStorage.getItem(SIFRE_DEPO_ANAHTARI);
        const kayitlar = ham ? JSON.parse(ham) : {{}};
        kayitlar[AKTIF_KULLANICI] = s1;
        hedefWin.localStorage.setItem(SIFRE_DEPO_ANAHTARI, JSON.stringify(kayitlar));
    }} catch (e) {{}}

    const kopruInput = hedefWin.document.querySelector(".st-key-kopru_sifre_girdi input");
    const kopruSubmit = hedefWin.document.querySelector(".st-key-kopru_kaydet_btn button");

    if (kopruInput && kopruSubmit) {{
        const setter = Object.getOwnPropertyDescriptor(hedefWin.HTMLInputElement.prototype, "value").set;
        setter.call(kopruInput, s1);
        kopruInput.dispatchEvent(new Event("input", {{ bubbles: true }}));
        kopruInput.dispatchEvent(new Event("change", {{ bubbles: true }}));
        setTimeout(() => kopruSubmit.click(), 50);
    }} else {{
        durumEl.textContent = "Şifre veritabanına aktarılamadı.";
    }}
}}

function cikisYap() {{
    const p = ustPencereAl();
    try {{
        const audio = p.document.getElementById("sanatPusulasiMuzik");
        if (audio) {{
            audio.pause();
            audio.currentTime = 0;
        }}
        p.localStorage.setItem(CIKIS_BAYRAK_ANAHTARI, "1");
        p.localStorage.removeItem("sanat_pusulasi_secili_eser");
    }} catch (e) {{}}
    muzikArayuzGuncelle(false);

    try {{
        document.body.style.transition = "opacity 0.12s ease";
        document.body.style.opacity = "0";
    }} catch (e) {{}}

    const btn = p.document.querySelector(".st-key-gecis_cikis button");
    if (btn) {{
        btn.click();
        return;
    }}
    try {{
        const url = new URL(p.location.href);
        url.searchParams.delete("gorsel");
        url.searchParams.set("cikis", "1");
        p.location.href = url.toString();
    }} catch (e) {{}}
}}

profilFotoUygula(profilFotoSenkronizeEt());
muzikSenkronizeEt();

const ilkDurumMesaj = {durum_js};
if (ilkDurumMesaj) {{
    const durumEl = document.getElementById("durumMesaj");
    durumEl.className = "durum-mesaj {durum_sinif}";
    durumEl.textContent = ilkDurumMesaj;
}}
</script>
</body>
</html>
"""

    components.html(html_icerik, height=940, scrolling=True)