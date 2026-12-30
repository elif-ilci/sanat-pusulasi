import json
import os
import re
import sqlite3
import time
import urllib.error
import urllib.request

from google import genai
from google.genai import types

from veritabani import VERITABANI_YOLU, veritabanini_olustur

MODEL_ADI = "gemini-3.5-flash-lite"
USER_AGENT = "SanatPusulasi/1.0 (ders projesi)"
ISTEK_BEKLEME_SN = 2.0
GECERLI_MIME_TURLERI = {"image/jpeg", "image/png", "image/webp", "image/gif"}


def _istemci_al():
  api_anahtari = (os.environ.get("GEMINI_API_KEY") or "").strip()
  if not api_anahtari:
    return None
  return genai.Client(api_key=api_anahtari)


def _mime_tahmin_et(url, icerik_turu):
  temiz_tur = (icerik_turu or "").split(";")[0].strip().lower()
  if temiz_tur in GECERLI_MIME_TURLERI:
    return temiz_tur
  if temiz_tur == "image/jpg":
    return "image/jpeg"

  kucuk_url = (url or "").lower()
  if ".png" in kucuk_url:
    return "image/png"
  if ".webp" in kucuk_url:
    return "image/webp"
  if ".gif" in kucuk_url:
    return "image/gif"
  if ".jpg" in kucuk_url or ".jpeg" in kucuk_url:
    return "image/jpeg"
  return ""


def _gorsel_indir(url, zaman_asimi=25):
  temiz_url = (url or "").strip().replace("width=600", "width=500")
  if not temiz_url or not (
      temiz_url.startswith("http://") or temiz_url.startswith("https://")
  ):
    return None, ""
  try:
    istek = urllib.request.Request(
        temiz_url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "image/*,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit:
      ham_tur = yanit.headers.get("Content-Type") or ""
      mime_turu = _mime_tahmin_et(temiz_url, ham_tur)
      veri = yanit.read()
      if mime_turu and veri and len(veri) <= 8 * 1024 * 1024:
        return veri, mime_turu
  except Exception:
    pass
  return None, ""


def _istem_hazirla(
    eser_adi, sanatci_adi, yil, akim, muze, mevcut_aciklama, gorsel_var
):
  yil_metni = yil.strip() if yil and yil.strip() else "Bilinmiyor"
  muze_metni = muze.strip() if muze and muze.strip() else "Bilinmiyor"
  akim_metni = akim.strip() if akim and akim.strip() else "Bilinmiyor"
  ozet_metni = (
      mevcut_aciklama.strip()
      if mevcut_aciklama and mevcut_aciklama.strip()
      else "Yok"
  )
  gorsel_durumu = (
      "Görsel dosyası eklendi."
      if gorsel_var
      else "Görsel indirilemedi, yalnızca metin bilgileri verildi."
  )

  return (
      "Sen bir sanat tarihi asistanısın. Aşağıdaki sanat eseri için Türkçe,"
      " akıcı, anlaşılır ve ders projesine uygun detaylı bir sanat yorumu"
      " yaz.\n\n"
      f"Eser Adı: {eser_adi}\n"
      f"Sanatçı: {sanatci_adi}\n"
      f"Yapım Yılı: {yil_metni}\n"
      f"Sanat Akımı: {akim_metni}\n"
      f"Bulunduğu Müze/Koleksiyon: {muze_metni}\n"
      f"Mevcut Kısa Bilgi/Özet: {ozet_metni}\n"
      f"Görsel Durumu: {gorsel_durumu}\n\n"
      "Yazım Kuralları:\n"
      "1. Toplam uzunluk yaklaşık 280-400 kelime olsun; özellikle 'Tabloda"
      " Ne Anlatılmak İsteniyor?' bölümünü daha uzun, dolu ve iki paragraf"
      " halinde yaz.\n"
      "2. Yanıtını tam olarak şu 3 alt başlık altında düzenle:\n"
      "### Eser Hakkında ve Dönem Bağlamı\n"
      "(Eserin adı, sanatçısı, yapım yılı, bulunduğu müze/koleksiyon ve sanat"
      " akımı içindeki yeri hakkında bilgi ver.)\n\n"
      "### Kompozisyon, Renk ve Görsel Dil\n"
      "(Görselde gerçekten görülenleri, kompozisyonu, ışık-gölge kullanımını,"
      " figürleri veya sembolik ögeleri açıkla.)\n\n"
      "### Tabloda Ne Anlatılmak İsteniyor?\n"
      "(Eserin temel mesajını, tema/hikayesini, duygu dünyasını, sembolik"
      " karşıtlıklarını ve izleyiciye aktarmak istediği anlamı kapsamlı ve"
      " anlaşılır biçimde açıkla.)\n\n"
      "3. Yalnızca verilen bilgilerden, görselde gerçekten görülenlerden ve"
      " kesin bilinen sanat tarihi bilgilerinden yaz.\n"
      "4. Emin olmadığın hiçbir tarih, müze, olay veya anekdot yazma. Eser"
      " hakkında kesin bilgin yoksa genel akım ve sanatçı üslubu üzerinden"
      " temkinli bir dille anlat, uydurma ayrıntı ekleme."
  )


def _cagri_yap(istemci, icerikler, eser_adi=""):
  for deneme in range(3):
    try:
      yanit = istemci.models.generate_content(
          model=MODEL_ADI,
          contents=icerikler,
      )
      metin = (getattr(yanit, "text", None) or "").strip()
      if metin:
        return metin
      raise RuntimeError("Boş yanıt döndü.")
    except Exception as hata:
      hata_metni = str(hata).lower()
      gecici_hata = (
          "429" in hata_metni
          or "resource_exhausted" in hata_metni
          or "503" in hata_metni
          or "unavailable" in hata_metni
      )
      if gecici_hata and deneme < 2:
        bekleme = 10 * (deneme + 1)
        print(f"  [Bekleme] {eser_adi} için {bekleme} sn bekleniyor...")
        time.sleep(bekleme)
        continue
      raise


def yorum_uret(kayit, istemci=None):
  """Tek bir eser kaydı için alt başlıklı sanat yorumu üretir."""
  _, eser_adi, sanatci_adi, yil, akim, muze, aciklama, gorsel_url = kayit
  aktif_istemci = istemci or _istemci_al()
  if not aktif_istemci:
    raise RuntimeError("GEMINI_API_KEY tanımlı değil.")

  gorsel_bayt, mime_turu = _gorsel_indir(gorsel_url)
  istem = _istem_hazirla(
      eser_adi=eser_adi,
      sanatci_adi=sanatci_adi,
      yil=yil,
      akim=akim,
      muze=muze,
      mevcut_aciklama=aciklama,
      gorsel_var=bool(gorsel_bayt),
  )

  icerikler = []
  if gorsel_bayt and mime_turu:
    icerikler.append(
        types.Part.from_bytes(data=gorsel_bayt, mime_type=mime_turu)
    )
  icerikler.append(istem)
  return _cagri_yap(aktif_istemci, icerikler, eser_adi=eser_adi)


def sanatci_detay_uret(
    isim, dogum_olum="", ulke="", akim="", mevcut_biyografi="", istemci=None
):
  """Sanatçı için doğum-ölüm, ülke, akım ve detaylı biyografi üretir."""
  aktif_istemci = istemci or _istemci_al()
  if not aktif_istemci:
    return None

  istem = (
      "Sen bir sanat tarihi asistanısın. Aşağıdaki sanatçı için Türkçe,"
      " güvenilir ve ders projesine uygun kapsamlı bilgi hazırla.\n\n"
      f"Sanatçı Adı: {isim}\n"
      f"Mevcut Doğum - Ölüm: {dogum_olum or 'Bilinmiyor'}\n"
      f"Mevcut Ülke/Uyruk: {ulke or 'Bilinmiyor'}\n"
      f"Mevcut Dönem/Akım: {akim or 'Bilinmiyor'}\n"
      f"Mevcut Kısa Bilgi: {mevcut_biyografi or 'Yok'}\n\n"
      "Yanıtını YALNIZCA geçerli bir JSON nesnesi olarak döndür (markdown"
      " kod bloğu kullanma):\n"
      "{\n"
      '  "dogum_olum": "ör. 1452 – 1519",\n'
      '  "ulke": "ör. İtalya",\n'
      '  "akim": "ör. Rönesans",\n'
      '  "biyografi": "Sanatçının yaşam öyküsünü, yetiştiği ve çalıştığı'
      " ortamı, üslubunu, kullandığı teknikleri ve sanata katkısını anlatan"
      " en az 3 paragraflık, uzun ve detaylı Türkçe metin.\"\n"
      "}\n"
      "Kesin bilmediğin tarih veya bilgi uydurma; emin olmadığın alanlarda"
      ' "Bilinmiyor" yaz.'
  )

  ham = _cagri_yap(aktif_istemci, [istem], eser_adi=isim)
  temiz = re.sub(r"^```(?:json)?\s*|\s*```$", "", ham.strip(), flags=re.IGNORECASE)
  try:
    veri = json.loads(temiz)
    if isinstance(veri, dict):
      return {
          "dogum_olum": str(veri.get("dogum_olum") or dogum_olum or "").strip(),
          "ulke": str(veri.get("ulke") or ulke or "").strip(),
          "akim": str(veri.get("akim") or akim or "").strip(),
          "biyografi": str(
              veri.get("biyografi") or mevcut_biyografi or ""
          ).strip(),
      }
  except Exception:
    pass

  return {
      "dogum_olum": dogum_olum,
      "ulke": ulke,
      "akim": akim,
      "biyografi": temiz or mevcut_biyografi,
  }


def yorumlari_guncelle():
  veritabanini_olustur()

  istemci = _istemci_al()
  if not istemci:
    print(
        "HATA: GEMINI_API_KEY ortam değişkeni tanımlı değil. İşlem durduruldu."
    )
    return

  baglanti = sqlite3.connect(VERITABANI_YOLU)
  cursor = baglanti.cursor()

  try:
    cursor.execute("SELECT COUNT(*) FROM tablolar")
    toplam_eser = cursor.fetchone()[0]

    cursor.execute("""
      SELECT
        t.id,
        COALESCE(t.eser_adi, ''),
        COALESCE(s.isim, 'Bilinmeyen Sanatçı'),
        COALESCE(t.yapilis_yili, ''),
        COALESCE(t.akim, ''),
        COALESCE(t.muze, ''),
        COALESCE(t.aciklama, ''),
        COALESCE(t.gorsel_url, '')
      FROM tablolar t
      LEFT JOIN sanatcilar s ON t.sanatci_id = s.id
      WHERE TRIM(COALESCE(t.yorum, '')) = ''
      ORDER BY t.id ASC
    """)
    bekleyenler = cursor.fetchall()
    zaten_dolu = toplam_eser - len(bekleyenler)

    for idx, kayit in enumerate(bekleyenler, start=1):
      eser_id = kayit[0]
      eser_adi = kayit[1]
      try:
        yeni_yorum = yorum_uret(kayit, istemci=istemci)
        cursor.execute(
            "UPDATE tablolar SET yorum = ? WHERE id = ?",
            (yeni_yorum, eser_id),
        )
        baglanti.commit()
        ilerleme = zaten_dolu + idx
        print(f"{ilerleme} / {toplam_eser} | {eser_adi}")
      except Exception as hata:
        baglanti.rollback()
        print(
            f"Uyarı: '{eser_adi}' (id={eser_id}) için yorum üretilemedi"
            f" ({hata}); atlandı."
        )
      time.sleep(ISTEK_BEKLEME_SN)

    print("Yorum üretme süreci tamamlandı.")
  finally:
    baglanti.close()


if __name__ == "__main__":
  yorumlari_guncelle()