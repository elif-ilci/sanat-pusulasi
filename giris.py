import base64
import hashlib
import html
import json
import os
import sqlite3
import streamlit as st
import streamlit.components.v1 as components

KLASOR = os.path.dirname(os.path.abspath(__file__))
VERITABANI_YOLU = os.path.join(KLASOR, "sanat_pusulasi.db")
ARKA_PLAN_DOSYASI = "Altın Işıklı Klasik Sanat Galerisi.png"
MUZIK_DOSYASI = "chopin.aac"
MUZIK_VARSAYILAN_URL = (
    "https://upload.wikimedia.org/wikipedia/commons/5/5c/"
    "Frederic_Chopin_-_Nocturne_Eb_major_Opus_9%2C_number_2.ogg"
)
SES_UZANTI_MIME = {
    ".aac": "audio/aac",
    ".m4a": "audio/mp4",
    ".mp3": "audio/mpeg",
    ".ogg": "audio/ogg",
    ".wav": "audio/wav",
}


def sifre_ozeti(sifre: str) -> str:
  return hashlib.sha256(sifre.encode("utf-8")).hexdigest()


def baglanti_kur():
  return sqlite3.connect(
      VERITABANI_YOLU, timeout=30, check_same_thread=False
  )


def tablo_olustur():
  conn = baglanti_kur()
  cursor = conn.cursor()
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS kullanici_gecmis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kullanici_adi TEXT,
            giris_zamani TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS kullanicilar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kullanici_adi TEXT UNIQUE NOT NULL,
            sifre_hash TEXT NOT NULL,
            olusturma_zamani TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS kullanici_favorileri (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kullanici_adi TEXT NOT NULL,
            anahtar TEXT NOT NULL,
            tur TEXT,
            ad TEXT,
            alt_bilgi TEXT,
            yil TEXT,
            dosya TEXT,
            ikon TEXT,
            aciklama TEXT,
            UNIQUE(kullanici_adi, anahtar)
        )
    """)
  conn.commit()
  conn.close()


def sifre_guncelle(kullanici_adi: str, yeni_sifre: str) -> tuple[bool, str]:
  tablo_olustur()
  k_adi = (kullanici_adi or "").strip()
  if not k_adi:
    return False, "Kullanıcı adı bulunamadı."
  if not yeni_sifre or len(yeni_sifre) < 4:
    return False, "Yeni şifre en az 4 karakter olmalıdır."

  conn = baglanti_kur()
  cursor = conn.cursor()
  cursor.execute(
      """
        SELECT kullanici_adi
        FROM kullanicilar
        WHERE LOWER(kullanici_adi) = LOWER(?)
        """,
      (k_adi,),
  )
  kayit = cursor.fetchone()
  if not kayit:
    conn.close()
    return False, "Kullanıcı kaydı veritabanında bulunamadı."

  yeni_hash = sifre_ozeti(yeni_sifre)
  cursor.execute(
      """
        UPDATE kullanicilar
        SET sifre_hash = ?
        WHERE LOWER(kullanici_adi) = LOWER(?)
        """,
      (yeni_hash, k_adi),
  )
  conn.commit()
  conn.close()
  return True, f"{kayit[0]} için şifreniz güncellendi. Artık yeni şifrenizle girebilirsiniz."


tablo_olustur()

ALINTI = "“Sanat, gökyüzüne açılan sessiz bir penceredir.”"
YAZAR = "Leonardo da Vinci"

PUSULA_SVG = """
<svg width="84" height="84" viewBox="0 0 100 100" aria-hidden="true">
  <circle cx="50" cy="50" r="30" fill="none" stroke="#d9b088" stroke-width="1.5"/>
  <circle cx="50" cy="50" r="24" fill="none" stroke="#d9b088" stroke-width="0.6" stroke-dasharray="2 3"/>
  <polygon points="50,14 54,46 86,50 54,54 50,86 46,54 14,50 46,46" transform="rotate(45 50 50)" fill="#b98a55" opacity="0.8"/>
  <polygon points="50,2 56,44 98,50 56,56 50,98 44,56 2,50 44,44" fill="#ecd0ab"/>
  <polygon points="50,2 56,44 50,50" fill="#b98a55"/>
  <circle cx="50" cy="50" r="3" fill="#241f22"/>
</svg>
"""


def resim_b64(dosya_adi):
  yol = os.path.join(KLASOR, "assets", dosya_adi)
  if os.path.exists(yol):
    with open(yol, "rb") as f:
      return base64.b64encode(f.read()).decode()
  return None


def _muzik_kaynagi_getir() -> str:
  yol = os.path.join(KLASOR, "assets", MUZIK_DOSYASI)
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


def _muzik_giris_sonrasi_baslat():
  muzik_url = _muzik_kaynagi_getir()
  components.html(
      f"""
      <script>
      (function() {{
          const kaynakUrl = {json.dumps(muzik_url, ensure_ascii=False)};
          let hedefWin = window;
          try {{
              if (window.parent && window.parent.document) {{
                  hedefWin = window.parent;
              }}
          }} catch (e) {{}}

          try {{
              hedefWin.localStorage.setItem("sanat_pusulasi_cikis_bekliyor_v1", "0");
              hedefWin.localStorage.setItem("sanat_pusulasi_muzik_acik_v1", "1");
          }} catch (e) {{}}

          const hedefDoc = hedefWin.document;
          let audio = hedefDoc.getElementById("sanatPusulasiMuzik");
          if (!audio) {{
              audio = hedefDoc.createElement("audio");
              audio.id = "sanatPusulasiMuzik";
              audio.loop = true;
              audio.preload = "auto";
              audio.volume = 0.30;
              audio.src = kaynakUrl;
              hedefDoc.body.appendChild(audio);
          }} else if (kaynakUrl && audio.src !== kaynakUrl) {{
              audio.src = kaynakUrl;
          }}

          audio.volume = 0.30;
          audio.loop = true;
          audio.play().catch(() => {{}});

          if (!hedefWin._sanatMuzikTiklamaDinleyici) {{
              hedefWin._sanatMuzikTiklamaDinleyici = true;
              hedefDoc.addEventListener("click", () => {{
                  try {{
                      const cikisBekliyor = hedefWin.localStorage.getItem("sanat_pusulasi_cikis_bekliyor_v1") === "1";
                      const muzikAcik = hedefWin.localStorage.getItem("sanat_pusulasi_muzik_acik_v1") === "1";
                      if (!cikisBekliyor && muzikAcik && audio.paused) {{
                          audio.play().catch(() => {{}});
                      }}
                  }} catch (e) {{}}
              }}, {{ passive: true }});
          }}
      }})();
      </script>
      """,
      height=0,
      width=0,
  )


def css_olustur():
  arka_veri = resim_b64(ARKA_PLAN_DOSYASI)
  if arka_veri:
    uzanti = "png" if ARKA_PLAN_DOSYASI.lower().endswith(".png") else "jpeg"
    arkaplan_kurali = (
        f"background: linear-gradient(rgba(18, 14, 17, 0.24), rgba(18, 14,"
        f" 17, 0.38)), url('data:image/{uzanti};base64,{arka_veri}') center"
        " center / cover no-repeat fixed;"
    )
  else:
    arkaplan_kurali = (
        "background: radial-gradient(ellipse at 12% 35%,"
        " rgba(214,160,110,.35) 0%, transparent 45%), linear-gradient(160deg,"
        " #3a2f2b 0%, #241f22 45%, #17141a 100%);"
    )

  return f"""
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,500&display=swap');
#MainMenu, header, footer {{visibility: hidden;}}
.stApp {{
    {arkaplan_kurali}
    font-family: 'Cormorant Garamond', Georgia, serif;
}}
.stApp::before {{
    content: "";
    position: fixed;
    inset: 0;
    background: inherit;
    filter: contrast(1.08) saturate(1.18) brightness(1.03);
    z-index: 0;
    pointer-events: none;
}}
.block-container {{max-width: 620px; padding-top: 1.8rem; position: relative; z-index: 1;}}
.ust {{text-align: center; color: #f0dfc8; text-shadow: 0 2px 18px rgba(0,0,0,.85);}}
.cizgi-satir {{display: flex; align-items: center; justify-content: center; gap: 16px;}}
.cizgi {{width: 150px; height: 1px; background: linear-gradient(90deg, transparent, #d9b088, transparent);}}
.baslik {{font-family: 'Cormorant Garamond', Georgia, serif; font-style: italic; letter-spacing: 1.5px; font-size: 82px; line-height: 1.05; font-weight: 500; margin-top: 4px; color: #f3e2cc;}}
.alt {{font-style: italic; font-size: 24px; color: #e6cfae; margin-top: 2px;}}
.alinti {{font-style: italic; font-size: 22px; line-height: 1.3; color: #ecd9bf; margin: 20px auto 4px; max-width: 420px;}}
.yazar {{font-size: 16px; color: #c9b08f; margin-bottom: 6px; font-style: italic;}}

[data-testid="stForm"] {{
    border: 1px solid rgba(232,201,163,.35);
    border-radius: 24px;
    padding: 22px 30px;
    background: rgba(18,14,17,.74);
    backdrop-filter: blur(6px);
}}
.stTextInput [data-baseweb="input"] {{
    background: #ffffff !important;
    border: 1px solid rgba(232,201,163,.25) !important;
    border-radius: 999px !important;
    height: 52px;
}}
.stTextInput [data-baseweb="base-input"] {{background: transparent !important;}}
.stTextInput input {{
    background-color: transparent !important;
    color: #000000 !important;
    font-family: 'Cormorant Garamond', Georgia, serif !important;
    font-size: 20px !important;
    padding-left: 60px !important;
    background-repeat: no-repeat !important;
    background-position: 20px center !important;
    background-size: 24px 24px !important;
}}
.stTextInput input::placeholder {{color: #7a7a7a !important; opacity: 1;}}
.st-key-kullanici_adi input, .st-key-kayit_kullanici input {{
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23666666'><circle cx='12' cy='8' r='4.5'/><path d='M3.5 21c0-5 4-7.5 8.5-7.5s8.5 2.5 8.5 7.5z'/></svg>") !important;
}}
.st-key-sifre input, .st-key-kayit_sifre input, .st-key-kayit_sifre_tekrar input {{
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23666666'><path d='M18 8h-1V6c0-2.76-2.24-5-5-5S7 3.24 7 6v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2-2-2zm-6 9c-1.1 0-2-.9-2-2s.9-2 2-2 2 .9 2 2-.9 2-2 2zm3.1-9H8.9V6c0-1.71 1.39-3.1 3.1-3.1 1.71 0 3.1 1.39 3.1 3.1v2z'/></svg>") !important;
}}
[data-testid="stFormSubmitButton"] button {{
    width: 100%; height: 52px; border: none; border-radius: 999px;
    background: linear-gradient(180deg, #ecd0ab, #d8b186);
}}
[data-testid="stFormSubmitButton"] button p {{
    color: #2a1d14 !important; font-size: 22px; font-weight: 600;
    font-family: 'Cormorant Garamond', Georgia, serif;
}}
.stButton button {{
    border-radius: 999px !important;
    border: 1px solid rgba(232,201,163,.45) !important;
    background: rgba(18,14,17,.82) !important;
    color: #ecd0ab !important;
    font-family: 'Cormorant Garamond', Georgia, serif !important;
    font-size: 17px !important;
}}
"""


def _giris_kaydet_ve_ac(k_adi: str):
  st.session_state["kullanici"] = k_adi
  st.session_state["muzik_acik"] = True
  _muzik_giris_sonrasi_baslat()
  try:
    conn = baglanti_kur()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO kullanici_gecmis (kullanici_adi) VALUES (?)", (k_adi,)
    )
    cursor.execute(
        """
        SELECT anahtar, tur, ad, alt_bilgi, yil, dosya, ikon, aciklama
        FROM kullanici_favorileri
        WHERE kullanici_adi = ?
        """,
        (k_adi,),
    )
    satirlar = cursor.fetchall()
    st.session_state["favoriler"] = [
        {
            "anahtar": r[0],
            "tur": r[1] or "",
            "ad": r[2] or "",
            "alt_bilgi": r[3] or "",
            "yil": r[4] or "",
            "dosya": r[5] or "",
            "ikon": r[6] or "★",
            "aciklama": r[7] or "",
        }
        for r in satirlar
    ]
    conn.commit()
    conn.close()
  except Exception:
    st.session_state["favoriler"] = []
  st.rerun()


def render_giris():
  tablo_olustur()
  st.markdown(f"<style>{css_olustur()}</style>", unsafe_allow_html=True)

  if "giris_modu" not in st.session_state:
    st.session_state["giris_modu"] = "giris"

  st.markdown(
      f"""
        <div class="ust">
            <div class="cizgi-satir"><span class="cizgi"></span>{PUSULA_SVG}<span class="cizgi"></span></div>
            <div class="baslik">Sanat Pusulası</div>
            <div class="alt">İnteraktif Sanat Keşif Platformu</div>
            <div class="alinti">{ALINTI}</div>
            <div class="yazar">– {html.escape(YAZAR)} –</div>
        </div>
        """,
      unsafe_allow_html=True,
  )

  if st.session_state["giris_modu"] != "kayit":
    if st.button("Kayıt Ol", use_container_width=True, key="mod_kayit"):
      st.session_state["giris_modu"] = "kayit"
      st.rerun()

  if st.session_state["giris_modu"] == "kayit":
    with st.form("kayit_formu"):
      k_adi_ham = st.text_input(
          "Kullanıcı Adı",
          placeholder="Yeni Kullanıcı Adı",
          label_visibility="collapsed",
          key="kayit_kullanici",
      )
      s1 = st.text_input(
          "Şifre",
          placeholder="Şifre Belirleyin (en az 4 karakter)",
          type="password",
          label_visibility="collapsed",
          key="kayit_sifre",
      )
      s2 = st.text_input(
          "Şifre Tekrar",
          placeholder="Şifreyi Tekrar Girin",
          type="password",
          label_visibility="collapsed",
          key="kayit_sifre_tekrar",
      )
      kayit_gonder = st.form_submit_button("Kayıt Ol")

    if kayit_gonder:
      k_adi = k_adi_ham.strip()
      if not k_adi or not s1 or not s2:
        st.warning("Lütfen kullanıcı adı ve şifre alanlarını eksiksiz doldurun.")
      elif len(s1) < 4:
        st.warning("Şifre en az 4 karakter olmalıdır.")
      elif s1 != s2:
        st.error("Şifreler birbiriyle uyuşmuyor.")
      else:
        conn = baglanti_kur()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM kullanicilar WHERE LOWER(kullanici_adi) = LOWER(?)",
            (k_adi,),
        )
        mevcut = cursor.fetchone()
        if mevcut:
          conn.close()
          st.error(
              "Bu kullanıcı adı zaten kayıtlı. Giriş ekranından giriş yapın."
          )
        else:
          cursor.execute(
              "INSERT INTO kullanicilar (kullanici_adi, sifre_hash) VALUES (?,"
              " ?)",
              (k_adi, sifre_ozeti(s1)),
          )
          conn.commit()
          conn.close()
          st.session_state["giris_modu"] = "giris"
          st.session_state["kayit_basarili_mesaj"] = (
              "Kaydınız oluşturuldu. Şimdi kullanıcı adı ve şifrenizle giriş"
              " yapabilirsiniz."
          )
          st.rerun()
  else:
    if st.session_state.get("kayit_basarili_mesaj"):
      st.success(st.session_state.pop("kayit_basarili_mesaj"))

    with st.form("giris_formu"):
      kullanici_adi = st.text_input(
          "Kullanıcı Adı",
          placeholder="Kullanıcı Adı",
          label_visibility="collapsed",
          key="kullanici_adi",
      )
      sifre = st.text_input(
          "Şifre",
          placeholder="Şifre",
          type="password",
          label_visibility="collapsed",
          key="sifre",
      )
      gonder = st.form_submit_button("Giriş Yap  →")

    if gonder:
      k_adi = kullanici_adi.strip()
      if not k_adi or not sifre:
        st.warning("Lütfen kullanıcı adını ve şifreyi girin.")
      else:
        conn = baglanti_kur()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT kullanici_adi, sifre_hash
            FROM kullanicilar
            WHERE LOWER(kullanici_adi) = LOWER(?)
            """,
            (k_adi,),
        )
        kayit = cursor.fetchone()
        conn.close()

        if not kayit:
          st.error(
              "Bu kullanıcı adı kayıtlı değil. Önce 'Kayıt Ol' seçeneğinden"
              " kayıt olun."
          )
        elif kayit[1] != sifre_ozeti(sifre):
          st.error("Kullanıcı adı veya şifre yanlış.")
        else:
          _giris_kaydet_ve_ac(kayit[0])