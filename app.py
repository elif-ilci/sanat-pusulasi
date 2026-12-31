import base64
import json
import os
import sqlite3
import subprocess
import sys
import streamlit as st
from akimlar import render_akimlar
from anasayfa import render_anasayfa
from ayarlar import render_ayarlar
from eser_detay import render_eser_detay
from favorilerim import render_favorilerim
from galeri import render_galeri
from giris import render_giris
from muzeler import render_muzeler
from sanat_sozlugu import render_sanat_sozlugu
from sanatcilar import render_sanatcilar
from yarisma import render_yarisma

KLASOR = os.path.dirname(os.path.abspath(__file__))
VERITABANI_YOLU = os.path.join(KLASOR, "sanat_pusulasi.db")

SAYFA_RENDERLARI = {
    "galeri": render_galeri,
    "eser_detay": render_eser_detay,
    "sanatcilar": render_sanatcilar,
    "akimlar": render_akimlar,
    "muzeler": render_muzeler,
    "favorilerim": render_favorilerim,
    "yarisma": render_yarisma,
    "sozluk": render_sanat_sozlugu,
    "ayarlar": render_ayarlar,
    "anasayfa": render_anasayfa,
}

GECIS_BUTONLARI = [
    ("a", "gecis_anasayfa", "anasayfa"),
    ("g", "gecis_galeri", "galeri"),
    ("s", "gecis_sanatcilar", "sanatcilar"),
    ("k", "gecis_akimlar", "akimlar"),
    ("m", "gecis_muzeler", "muzeler"),
    ("f", "gecis_favorilerim", "favorilerim"),
    ("w", "gecis_yarisma", "yarisma"),
    ("z", "gecis_sozluk", "sozluk"),
    ("y", "gecis_ayarlar", "ayarlar"),
]

if os.environ.get("STREAMLIT_RUN_GUARD") != "1":
  env = os.environ.copy()
  env["STREAMLIT_RUN_GUARD"] = "1"
  env["STREAMLIT_SERVER_ENABLE_STATIC_SERVING"] = "true"
  sonuc = subprocess.run(
      [sys.executable, "-m", "streamlit", "run", __file__], env=env, check=False
  )
  sys.exit(sonuc.returncode)

st.set_page_config(
    page_title="Sanat Pusulası",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def _baglanti_kur() -> sqlite3.Connection:
  conn = sqlite3.connect(VERITABANI_YOLU, timeout=30, check_same_thread=False)
  cur = conn.cursor()
  cur.execute("PRAGMA journal_mode=WAL;")
  cur.execute("""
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
  return conn


def _kullanici_favorilerini_yukle(kullanici_adi: str) -> list[dict]:
  try:
    with _baglanti_kur() as conn:
      cur = conn.cursor()
      cur.execute(
          """
          SELECT anahtar, tur, ad, alt_bilgi, yil, dosya, ikon, aciklama
          FROM kullanici_favorileri
          WHERE kullanici_adi = ?
          """,
          (kullanici_adi,),
      )
      satirlar = cur.fetchall()
    return [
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
  except sqlite3.Error as exc:
    st.toast(f"Favoriler yüklenemedi: {exc}", icon="⚠️")
    return []


def _favori_kaydini_temizle(kayit: dict) -> dict:
  temiz = dict(kayit)
  for alan in ("dosya", "gorsel", "portre"):
    deger = str(temiz.get(alan) or "").strip()
    if deger.startswith("data:") or len(deger) > 300:
      temiz[alan] = ""
  if not temiz.get("dosya") and temiz.get("gorsel"):
    temiz["dosya"] = temiz["gorsel"]
  temiz.pop("gorsel", None)
  temiz.pop("portre", None)
  return temiz


def _favori_db_kaydet(
    islem: str, kullanici_adi: str, kayit: dict | None = None, anahtar: str | None = None
) -> None:
  try:
    with _baglanti_kur() as conn:
      cur = conn.cursor()
      if islem == "ekle" and kayit and kayit.get("anahtar"):
        temiz_kayit = _favori_kaydini_temizle(kayit)
        cur.execute(
            """
            INSERT INTO kullanici_favorileri
            (kullanici_adi, anahtar, tur, ad, alt_bilgi, yil, dosya, ikon, aciklama)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(kullanici_adi, anahtar) DO UPDATE SET
                tur = excluded.tur,
                ad = excluded.ad,
                alt_bilgi = excluded.alt_bilgi,
                yil = excluded.yil,
                dosya = excluded.dosya,
                ikon = excluded.ikon,
                aciklama = excluded.aciklama
            """,
            (
                kullanici_adi,
                temiz_kayit["anahtar"],
                temiz_kayit.get("tur", ""),
                temiz_kayit.get("ad", ""),
                temiz_kayit.get("alt_bilgi", ""),
                temiz_kayit.get("yil", ""),
                temiz_kayit.get("dosya", ""),
                temiz_kayit.get("ikon", "★"),
                temiz_kayit.get("aciklama", ""),
            ),
        )
      elif islem == "sil" and anahtar:
        cur.execute(
            "DELETE FROM kullanici_favorileri WHERE kullanici_adi = ? AND anahtar = ?",
            (kullanici_adi, anahtar),
        )
      elif islem == "temizle":
        cur.execute(
            "DELETE FROM kullanici_favorileri WHERE kullanici_adi = ?",
            (kullanici_adi,),
        )
      conn.commit()
  except sqlite3.Error as exc:
    st.toast(f"Favori işlemi kaydedilemedi: {exc}", icon="⚠️")


def _detay_parametrelerini_temizle(hedef_muzesini_koru: bool = False) -> None:
  for anahtar in (
      "detay",
      "detay_anahtar",
      "eser",
      "eser_id",
      "eser_ad",
      "sanatci",
      "sanatci_id",
      "sanatci_mod",
      "sanatci_geri_don",
      "gorsel",
      "dosya",
      "portre",
  ):
    st.query_params.pop(anahtar, None)
  for key in (
      "secili_eser",
      "secili_eser_id",
      "secili_eser_ad",
      "secili_eser_sanatci",
  ):
    st.session_state.pop(key, None)
  if not hedef_muzesini_koru:
    st.session_state.pop("hedef_muze_adi", None)


def _query_parametrelerini_guvenle() -> None:
  for yasakli in ("gorsel", "dosya", "portre"):
    st.query_params.pop(yasakli, None)
  for k, v in list(st.query_params.items()):
    deger = str(v or "")
    if deger.startswith("data:") or len(deger) > 300:
      st.query_params.pop(k, None)


def _cikis_yap() -> None:
  st.session_state.pop("kullanici", None)
  st.session_state.pop("favoriler", None)
  _detay_parametrelerini_temizle()
  st.session_state["sayfa"] = "anasayfa"
  st.query_params.clear()
  st.rerun()


def _b64_coz_utf8(deger: str) -> str | None:
  try:
    return base64.urlsafe_b64decode(deger.encode("ascii")).decode("utf-8")
  except (ValueError, UnicodeDecodeError):
    return None


_query_parametrelerini_guvenle()

if st.query_params.get("cikis") == "1":
  _cikis_yap()

if "kullanici" not in st.session_state:
  u_param = st.query_params.get("u")
  if u_param:
    cozulmus = _b64_coz_utf8(str(u_param))
    if cozulmus:
      st.session_state["kullanici"] = cozulmus
      st.session_state["favoriler"] = _kullanici_favorilerini_yukle(cozulmus)

if "kullanici" not in st.session_state:
  render_giris()
else:
  aktif_kullanici = str(st.session_state["kullanici"])
  kodlu_kullanici = base64.urlsafe_b64encode(
      aktif_kullanici.encode("utf-8")
  ).decode("ascii")
  if st.query_params.get("u") != kodlu_kullanici:
    st.query_params["u"] = kodlu_kullanici

  st.session_state.setdefault("sayfa", "anasayfa")
  if "favoriler" not in st.session_state:
    st.session_state["favoriler"] = _kullanici_favorilerini_yukle(aktif_kullanici)

  # Favori query parametrelerini işle
  fav_degisti = False
  fav_ekle_param = st.query_params.pop("fav_ekle", None)
  if fav_ekle_param:
    cozulmus_fav = _b64_coz_utf8(str(fav_ekle_param))
    if cozulmus_fav:
      try:
        kayit = json.loads(cozulmus_fav)
        if isinstance(kayit, dict) and kayit.get("anahtar"):
          _favori_db_kaydet("ekle", aktif_kullanici, kayit=kayit)
          fav_degisti = True
      except json.JSONDecodeError:
        pass

  fav_sil_param = st.query_params.pop("fav_sil", None)
  if fav_sil_param:
    _favori_db_kaydet("sil", aktif_kullanici, anahtar=str(fav_sil_param))
    fav_degisti = True

  if st.query_params.pop("fav_temizle", None) == "1":
    _favori_db_kaydet("temizle", aktif_kullanici)
    fav_degisti = True

  if fav_degisti:
    st.session_state["favoriler"] = _kullanici_favorilerini_yukle(aktif_kullanici)

  # Eser detayından müzeye doğrudan açılış parametresini işle
  muze_adi_param = st.query_params.pop("muze_adi", None)
  if muze_adi_param:
    st.session_state["hedef_muze_adi"] = str(muze_adi_param).strip()
    st.session_state["sayfa"] = "muzeler"
    _detay_parametrelerini_temizle(hedef_muzesini_koru=True)

  # Detay query parametrelerini işle
  eser_id_param = st.query_params.get("eser_id")
  if eser_id_param and str(eser_id_param).isdigit():
    yeni_id = int(eser_id_param)
    if st.session_state.get("secili_eser_id") != yeni_id:
      st.session_state.pop("secili_eser", None)
      st.session_state.pop("secili_eser_ad", None)
      st.session_state.pop("secili_eser_sanatci", None)
    st.session_state["secili_eser_id"] = yeni_id

  for param_adi, state_adi in (
      ("eser_ad", "secili_eser_ad"),
      ("sanatci", "secili_eser_sanatci"),
  ):
    deger = st.query_params.get(param_adi)
    if deger:
      st.session_state[state_adi] = str(deger)
    elif eser_id_param:
      st.session_state.pop(state_adi, None)

  if st.query_params.get("detay") == "1" and not muze_adi_param:
    st.session_state["sayfa"] = "eser_detay"

  gizli_anahtarlar = ", ".join(f".st-key-{key}" for _, key, _ in GECIS_BUTONLARI)
  st.markdown(
      f"""
      <style>
      {gizli_anahtarlar},
      .st-key-gecis_eser_detay,
      .st-key-gecis_cikis,
      .st-key-secili_eser_kopru {{
          position: fixed;
          left: -9999px;
          top: -9999px;
          opacity: 0;
          pointer-events: none;
      }}
      </style>
      """,
      unsafe_allow_html=True,
  )

  kopru_degeri = st.text_input(
      "__secili_eser_json__",
      key="secili_eser_kopru",
      label_visibility="collapsed",
  )

  for etiket, key, hedef_sayfa in GECIS_BUTONLARI:
    if st.button(etiket, key=key):
      _detay_parametrelerini_temizle(hedef_muzesini_koru=(hedef_sayfa == "muzeler"))
      st.session_state["sayfa"] = hedef_sayfa
      st.rerun()

  if st.button("d", key="gecis_eser_detay"):
    ham_json = st.session_state.get("secili_eser_kopru") or kopru_degeri or ""
    if ham_json:
      try:
        secili_veri = json.loads(ham_json)
        if isinstance(secili_veri, dict):
          st.session_state["secili_eser"] = _favori_kaydini_temizle(secili_veri)
          raw_id = secili_veri.get("id")
          if raw_id is not None and str(raw_id).isdigit():
            st.session_state["secili_eser_id"] = int(raw_id)
          if secili_veri.get("ad"):
            st.session_state["secili_eser_ad"] = str(secili_veri["ad"])
          if secili_veri.get("sanatci"):
            st.session_state["secili_eser_sanatci"] = str(secili_veri["sanatci"])
      except json.JSONDecodeError:
        pass
    st.session_state["sayfa"] = "eser_detay"
    st.rerun()

  if st.button("x", key="gecis_cikis"):
    _cikis_yap()

  if st.session_state["sayfa"] != "eser_detay":
    st.session_state["son_liste_sayfasi"] = st.session_state["sayfa"]

  render_fn = SAYFA_RENDERLARI.get(st.session_state["sayfa"], render_anasayfa)
  try:
    render_fn()
  except Exception as exc:
    st.error(f"Sayfa yüklenirken hata oluştu: {exc}")