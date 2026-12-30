import base64
import html
import json
import os
import sqlite3
import streamlit as st
import streamlit.components.v1 as components

KLASOR = os.path.dirname(os.path.abspath(__file__))
VERITABANI_YOLU = os.path.join(KLASOR, "sanat_pusulasi.db")
ARA_BANT_GORSELI = "adem.png"
ALT_BANT_GORSELI = "nniluferler.png"

GECICI_ESER_GORSELLERI = [
    ("monalisa.webp", "galeri.png", "res.jpg", "sanat.png"),
    ("yıldızlıgece.webp", "yildizligece.webp", "gem.jpg", "galeri.png"),
    ("niluferler.jpg", "kart_akim.png", "galeri.png", "sanat.png"),
    ("büyükdalga.jpg", "res.jpg", "galeri.png", "sanat.png"),
    ("ayçiçekleri.jpg", "gem.jpg", "res.jpg", "sanat.png"),
]

AKIM_DETAY_BILGILERI = {
    "Rönesans": {
        "donem": "14. – 16. Yüzyıl • İtalya (Floransa & Roma)",
        "dosya": "ronesans.jpg",
        "aciklama": (
            "Antik Yunan ve Roma estetiğinin yeniden keşfiyle doğrusal"
            " perspektif, insan anatomisi, oran-orantı ve ışık-gölge dengesi"
            " sanatta bilimsel bir titizlikle uygulanmıştır. Leonardo da Vinci,"
            " Michelangelo ve Botticelli bu dönemin başlıca ustalarıdır."
        ),
    },
    "Empresyonizm": {
        "donem": "19. Yüzyıl İkinci Yarısı • Fransa (Paris)",
        "dosya": "niluferler.jpg",
        "aciklama": (
            "Doğadaki anlık ışık ve atmosfer değişimlerini açık havada, görünür"
            " ve canlı fırça darbeleriyle yakalamayı amaçlayan akımdır. Claude"
            " Monet, Edgar Degas ve Pierre-Auguste Renoir öne çıkan"
            " temsilcileridir."
        ),
    },
    "İzlenimcilik": {
        "donem": "19. Yüzyıl Sonu • Fransa",
        "dosya": "niluferler.jpg",
        "aciklama": (
            "Nesnenin kalıcı formundan ziyade gözde bıraktığı ilk izlenimi ve"
            " ışığın renkler üzerindeki titreşimini merkeze alan sanat"
            " anlayışıdır."
        ),
    },
    "Post-Empresyonizm": {
        "donem": "1880 – 1905 • Fransa ve Avrupa",
        "dosya": "yildizligece.webp",
        "aciklama": (
            "İzlenimciliğin ışık ve renk zenginliğini korurken daha güçlü"
            " yapı, sembolizm ve yoğun duygusal ifade arayışına yönelen"
            " akımdır. Vincent van Gogh, Paul Cézanne ve Paul Gauguin başlıca"
            " isimlerdir."
        ),
    },
    "Sürrealizm": {
        "donem": "1920'ler – 20. Yüzyıl • Avrupa",
        "dosya": "sürrealizm.webp",
        "aciklama": (
            "Bilinçaltını, düşleri, serbest çağrışımları ve mantığın ötesindeki"
            " imgeleri görünür kılan sanat akımıdır. René Magritte, Salvador"
            " Dalí ve Joan Miró öne çıkar."
        ),
    },
    "Barok": {
        "donem": "17. – 18. Yüzyıl Başları • İtalya ve Avrupa",
        "dosya": "barok.jpg",
        "aciklama": (
            "Dramatik ışık-gölge (chiaroscuro) karşıtlıkları, hareket, teatral"
            " kompozisyon ve güçlü duygusal etkiyle öne çıkan görkemli sanat"
            " dönemidir. Caravaggio, Rembrandt ve Bernini önemli"
            " temsilcileridir."
        ),
    },
    "Rokoko": {
        "donem": "18. Yüzyıl • Fransa",
        "dosya": "rokoko.webp",
        "aciklama": (
            "Zarif kıvrımlar, pastel tonlar, neşeli sahneler ve saray içi"
            " incelikli süslemelerle karakterize edilen sanat üslubudur."
        ),
    },
    "Neoklasisizm": {
        "donem": "18. Yüzyıl Sonu – 19. Yüzyıl Başı • Avrupa",
        "dosya": "neoklasisizm.jpg",
        "aciklama": (
            "Antik klasisizmin yalınlığını, ölçülülüğünü, erdem temasını ve"
            " net çizgilerini Rokoko'nun süslemeciliğine karşı öne çıkaran"
            " akımdır."
        ),
    },
    "Romantizm": {
        "donem": "18. Yüzyıl Sonu – 19. Yüzyıl Ortası • Avrupa",
        "dosya": "romantizm.jpg",
        "aciklama": (
            "Doğa karşısındaki yücelik duygusunu, tutkuyu, bireysel hayal"
            " gücünü, tarihi ve dramatik anlatımı akılcılığın önüne koyan"
            " akımdır."
        ),
    },
    "Realizm": {
        "donem": "19. Yüzyıl Ortası • Fransa",
        "dosya": "realizm.jpg",
        "aciklama": (
            "İdealize edilmiş mitolojik veya romantik sahneler yerine gündelik"
            " yaşamı, emeği ve toplumsal gerçeği olduğu gibi yansıtan"
            " akımdır."
        ),
    },
    "Kübizm": {
        "donem": "20. Yüzyıl Başları (1907 – 1920'ler) • Fransa",
        "dosya": "kübizm.jpg",
        "aciklama": (
            "Nesneleri tek bir bakış açısı yerine geometrik düzlemlere ve çoklu"
            " açılara bölerek aynı anda farklı yönlerden gösteren öncü"
            " akımdır. Pablo Picasso ve Georges Braque öncüleridir."
        ),
    },
    "Ekspresyonizm": {
        "donem": "20. Yüzyıl Başları • Almanya ve Orta Avrupa",
        "dosya": "ekspresyonizm.jpg",
        "aciklama": (
            "Dış dünyayı nesnel biçimde kopyalamak yerine içsel kaygıyı,"
            " ruhsal gerilimi ve duyguyu çarpıcı renk ve biçimlerle dışa vuran"
            " akımdır."
        ),
    },
    "Modern Sanat": {
        "donem": "19. Yüzyıl Sonu – 20. Yüzyıl Ortası • Küresel",
        "dosya": "modernizm.jpg",
        "aciklama": (
            "Geleneksel kalıpları sorgulayan, deneysel biçim, malzeme ve"
            " özgür ifade arayışıyla sanatın sınırlarını genişleten dönem"
            " anlayışıdır."
        ),
    },
}


def _mime_turu(dosya_adi):
  uzanti = os.path.splitext(str(dosya_adi or ""))[1].lower()
  if uzanti == ".png":
    return "image/png"
  if uzanti == ".webp":
    return "image/webp"
  return "image/jpeg"


def _yerel_dosya_yolu(dosya_adi):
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


@st.cache_data(show_spinner=False)
def resim_b64(dosya_adi):
  yol = _yerel_dosya_yolu(dosya_adi)
  if yol:
    with open(yol, "rb") as f:
      return base64.b64encode(f.read()).decode()
  return ""


def _yerel_data_uri(dosya_adi):
  if not dosya_adi:
    return ""
  if str(dosya_adi).startswith("http://") or str(dosya_adi).startswith(
      "https://"
  ):
    return str(dosya_adi)
  b64 = resim_b64(dosya_adi)
  if b64:
    return f"data:{_mime_turu(dosya_adi)};base64,{b64}"
  return ""


def _ilk_mevcut_b64(*dosya_adlari):
  for ad in dosya_adlari:
    if not ad:
      continue
    b64 = resim_b64(ad)
    if b64:
      return b64, _mime_turu(ad)
  return "", "image/jpeg"


def _gorsel_etiketi(dosya_adi, ikon="🖼️", stil=""):
  b64 = resim_b64(dosya_adi)
  if not b64:
    return (
        f'<div style="{stil} display:flex; align-items:center;'
        ' justify-content:center; background:linear-gradient(145deg,'
        ' #2e2521, #191418); color:#d9b088; font-size:36px;">'
        f"{ikon}</div>"
    )
  mime = _mime_turu(dosya_adi)
  return (
      f'<img src="data:{mime};base64,{b64}" style="{stil} object-fit:cover;'
      ' display:block;">'
  )


def _eser_kutu_gorseli(aday_dosyalar, ikon="🖼️", odak="center"):
  b64, mime = _ilk_mevcut_b64(*aday_dosyalar)
  if not b64:
    return (
        '<div style="width:100%; height:185px; display:flex;'
        ' align-items:center; justify-content:center; font-size:32px;'
        f' background:#2a2225;">{ikon}</div>'
    )
  return (
      f'<img src="data:{mime};base64,{b64}" style="width:100%;'
      f' height:185px; object-fit:cover; object-position:{odak};'
      ' display:block;">'
  )


def _tr_normalize(metin):
  s = str(metin or "").strip()
  s = s.replace("İ", "i").replace("I", "ı").lower()
  harf_ceviri = str.maketrans({
      "ğ": "g",
      "ü": "u",
      "ş": "s",
      "ı": "i",
      "ö": "o",
      "ç": "c",
  })
  return s.translate(harf_ceviri)


def _portre_kaynagi_al(isim, ham_url=""):
  try:
    from sanatcilar import _portre_kaynagi_coz as _coz

    sonuc = _coz(isim, ham_url)
    if sonuc:
      return str(sonuc).strip()
  except Exception:
    pass

  temiz_url = str(ham_url or "").strip()
  if temiz_url.startswith("http://") or temiz_url.startswith("https://"):
    return temiz_url

  if temiz_url:
    yerel = _yerel_data_uri(temiz_url)
    if yerel:
      return yerel

  isim_temiz = str(isim or "").strip()
  if isim_temiz:
    for uzanti in (".jpg", ".jpeg", ".png", ".webp"):
      for aday in (
          f"portreler/{isim_temiz}{uzanti}",
          f"portreler/{isim_temiz.lower()}{uzanti}",
          f"{isim_temiz}{uzanti}",
      ):
        yerel = _yerel_data_uri(aday)
        if yerel:
          return yerel
  return ""


def _akim_svg_data_uri(akim_adi):
  guvenli_ad = html.escape(str(akim_adi or "Sanat Akımı").strip()[:36])
  svg = (
      '<svg xmlns="http://www.w3.org/2000/svg" width="240" height="160"'
      ' viewBox="0 0 240 160">'
      '<rect width="240" height="160" fill="#231c20"/>'
      '<rect x="8" y="8" width="224" height="144" rx="12" fill="none"'
      ' stroke="#c99d66" stroke-width="1.5" stroke-opacity="0.55"/>'
      '<text x="120" y="64" text-anchor="middle" font-size="30"'
      ' fill="#e6c69c">🏛️</text>'
      '<text x="120" y="106" text-anchor="middle"'
      ' font-family="Georgia, serif" font-size="15" font-weight="bold"'
      f' fill="#f3e2cc">{guvenli_ad}</text>'
      "</svg>"
  )
  b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
  return f"data:image/svg+xml;base64,{b64}"


def _akim_gorseli_coz(akim_adi, tablo_eser_gorselleri):
  ozel = AKIM_DETAY_BILGILERI.get(akim_adi, {})
  yerel_dosya = (ozel.get("dosya") or "").strip()
  if yerel_dosya:
    uri = _yerel_data_uri(yerel_dosya)
    if uri:
      return uri, yerel_dosya

  hedef_norm = _tr_normalize(akim_adi)
  try:
    import akimlar as _akim_mod

    akim_listesi = getattr(_akim_mod, "AKIMLAR", None) or getattr(
        _akim_mod, "AKIM_LISTESI", None
    )
    if isinstance(akim_listesi, (list, tuple)):
      for kayit in akim_listesi:
        if not isinstance(kayit, dict):
          continue
        aday_ad = str(
            kayit.get("ad") or kayit.get("isim") or kayit.get("baslik") or ""
        ).strip()
        aday_dosya = str(
            kayit.get("dosya")
            or kayit.get("gorsel")
            or kayit.get("resim")
            or ""
        ).strip()
        if not aday_ad or not aday_dosya:
          continue
        aday_norm = _tr_normalize(aday_ad)
        aday_ana = aday_norm.split("(", 1)[0].strip()
        hedef_ana = hedef_norm.split("(", 1)[0].strip()
        if (
            aday_norm == hedef_norm
            or aday_ana == hedef_ana
            or (hedef_ana and hedef_ana in aday_norm)
            or (aday_ana and aday_ana in hedef_norm)
        ):
          uri = _yerel_data_uri(aday_dosya)
          if uri:
            return uri, aday_dosya
  except Exception:
    pass

  eser_uri = tablo_eser_gorselleri.get(hedef_norm, "")
  if eser_uri:
    return eser_uri, f"eser_akim:{hedef_norm}"

  return _akim_svg_data_uri(akim_adi), f"svg_akim:{hedef_norm}"


def _arama_verilerini_yukle():
  eser_kayitlari = []
  sanatci_kayitlari = []
  akim_kumesi = set(AKIM_DETAY_BILGILERI.keys())
  tablo_eser_gorselleri = {}
  gorsel_haritasi = {}

  def gorsel_kaydet(anahtar, uri):
    if anahtar and uri:
      if anahtar not in gorsel_haritasi:
        gorsel_haritasi[anahtar] = uri
      return anahtar
    return ""

  if os.path.isfile(VERITABANI_YOLU):
    try:
      conn = sqlite3.connect(VERITABANI_YOLU)
      cur = conn.cursor()

      try:
        cur.execute("""
            SELECT
                t.id,
                t.eser_adi,
                COALESCE(s.isim, 'Bilinmeyen Sanatçı') AS sanatci_adi,
                COALESCE(t.yapilis_yili, '') AS yapilis_yili,
                COALESCE(t.akim, '') AS akim,
                COALESCE(t.muze, 'Sanat Pusulası Koleksiyonu') AS muze,
                COALESCE(t.gorsel_url, '') AS gorsel_url,
                COALESCE(t.aciklama, '') AS aciklama,
                COALESCE(t.yorum, '') AS yorum
            FROM tablolar t
            LEFT JOIN sanatcilar s ON t.sanatci_id = s.id
            ORDER BY t.rowid ASC
        """)
        for idx, r in enumerate(cur.fetchall(), start=1):
          eid = int(r[0]) if r[0] and int(r[0]) > 0 else idx
          ad = (r[1] or "").strip()
          if not ad:
            continue
          sanatci = (r[2] or "Bilinmeyen Sanatçı").strip()
          yil = str(r[3] or "").strip() or "Tarih belirtilmemiş"
          akim = (r[4] or "").strip()
          muze = (r[5] or "Sanat Pusulası Koleksiyonu").strip()
          gorsel_ham = (r[6] or "").strip()
          aciklama = (r[8] or "").strip() or (r[7] or "").strip()

          if akim:
            akim_kumesi.add(akim)

          ad_kucuk = ad.lower()
          aday_yerel = []
          if "mona lisa" in ad_kucuk:
            aday_yerel = ["monalisa.webp", "galeri.png"]
          elif "yıldızlı gece" in ad_kucuk or "yildizli gece" in ad_kucuk:
            aday_yerel = ["yildizligece.webp", "yıldızlıgece.webp", "galeri.png"]
          elif "nilüfer" in ad_kucuk or "nilufer" in ad_kucuk:
            aday_yerel = ["niluferler.jpg", "niluferler.png"]
          elif "büyük dalga" in ad_kucuk or "buyuk dalga" in ad_kucuk:
            aday_yerel = ["büyükdalga.jpg"]
          elif "ayçiçek" in ad_kucuk or "aycicek" in ad_kucuk:
            aday_yerel = ["ayçiçekleri.jpg"]
          else:
            aday_yerel = ["galeri.png", "sanat.png"]

          uri = ""
          anahtar = ""
          if gorsel_ham.startswith("http://") or gorsel_ham.startswith(
              "https://"
          ):
            uri = gorsel_ham
            anahtar = gorsel_ham
          else:
            for aday in ([gorsel_ham] if gorsel_ham else []) + aday_yerel:
              u = _yerel_data_uri(aday)
              if u:
                uri = u
                anahtar = aday
                break

          if akim and uri:
            akim_norm = _tr_normalize(akim)
            if akim_norm not in tablo_eser_gorselleri:
              tablo_eser_gorselleri[akim_norm] = uri

          eser_kayitlari.append({
              "tur": "eser",
              "id": eid,
              "ad": ad,
              "sanatci": sanatci,
              "yil": yil,
              "akim": akim,
              "muze": muze,
              "dosya": gorsel_ham,
              "g_key": gorsel_kaydet(anahtar, uri),
              "aciklama": aciklama,
          })
      except sqlite3.OperationalError:
        pass

      try:
        cur.execute("PRAGMA table_info(sanatcilar)")
        kolonlar = {row[1].lower() for row in cur.fetchall()}
        isim_kol = (
            "isim" if "isim" in kolonlar else ("ad" if "ad" in kolonlar else None)
        )
        if isim_kol:
          ulke_kol = (
              "ulke"
              if "ulke" in kolonlar
              else ("uyruk" if "uyruk" in kolonlar else None)
          )
          akim_kol = (
              "akim"
              if "akim" in kolonlar
              else ("donem" if "donem" in kolonlar else None)
          )
          dogum_kol = (
              "dogum_yili"
              if "dogum_yili" in kolonlar
              else ("dogum" if "dogum" in kolonlar else None)
          )
          olum_kol = (
              "olum_yili"
              if "olum_yili" in kolonlar
              else ("olum" if "olum" in kolonlar else None)
          )
          biyografi_kol = (
              "biyografi"
              if "biyografi" in kolonlar
              else ("aciklama" if "aciklama" in kolonlar else None)
          )
          if "portre_url" in kolonlar:
            gorsel_kol = "portre_url"
          elif "gorsel_url" in kolonlar:
            gorsel_kol = "gorsel_url"
          elif "gorsel" in kolonlar:
            gorsel_kol = "gorsel"
          else:
            gorsel_kol = None

          sec_parcalari = [
              "id" if "id" in kolonlar else "rowid",
              isim_kol,
              ulke_kol if ulke_kol else "''",
              akim_kol if akim_kol else "''",
              dogum_kol if dogum_kol else "''",
              olum_kol if olum_kol else "''",
              biyografi_kol if biyografi_kol else "''",
              gorsel_kol if gorsel_kol else "''",
          ]
          cur.execute(
              f"SELECT {', '.join(sec_parcalari)} FROM sanatcilar ORDER BY"
              " rowid ASC"
          )
          for idx, r in enumerate(cur.fetchall(), start=1):
            sid = int(r[0]) if r[0] and int(r[0]) > 0 else idx
            isim = (r[1] or "").strip()
            if not isim:
              continue
            ulke = (r[2] or "").strip()
            akim = (r[3] or "").strip()
            dogum = str(r[4] or "").strip()
            olum = str(r[5] or "").strip()
            biyografi = (r[6] or "").strip()
            portre_ham = (r[7] or "").strip()

            cozulmus_portre = _portre_kaynagi_al(isim, portre_ham)
            if cozulmus_portre:
              if (
                  cozulmus_portre.startswith("http://")
                  or cozulmus_portre.startswith("https://")
                  or cozulmus_portre.startswith("data:")
              ):
                portre_anahtar = cozulmus_portre
              else:
                portre_anahtar = f"portre:{_tr_normalize(isim)}:{sid}"
              g_key = gorsel_kaydet(portre_anahtar, cozulmus_portre)
            else:
              g_key = ""

            sanatci_kayitlari.append({
                "tur": "sanatci",
                "id": sid,
                "isim": isim,
                "ulke": ulke,
                "akim": akim,
                "dogum_yili": dogum,
                "olum_yili": olum,
                "biyografi": biyo,
                "g_key": g_key,
            })
      except sqlite3.OperationalError:
        pass

      conn.close()
    except Exception:
      pass

  if not eser_kayitlari:
    varsayilan_eserler = [
        (
            "Mona Lisa",
            "Leonardo da Vinci",
            "1503",
            "Rönesans",
            "Louvre Müzesi",
            "monalisa.webp",
        ),
        (
            "Yıldızlı Gece",
            "Vincent van Gogh",
            "1889",
            "Post-Empresyonizm",
            "MoMA",
            "yildizligece.webp",
        ),
        (
            "Nilüferler",
            "Claude Monet",
            "1906",
            "Empresyonizm",
            "Musée de l'Orangerie",
            "niluferler.jpg",
        ),
        (
            "Büyük Dalga",
            "Katsushika Hokusai",
            "1831",
            "Ukiyo-e",
            "Metropolitan Sanat Müzesi",
            "büyükdalga.jpg",
        ),
        (
            "Ayçiçekleri",
            "Vincent van Gogh",
            "1888",
            "Post-Empresyonizm",
            "Van Gogh Müzesi",
            "ayçiçekleri.jpg",
        ),
    ]
    for idx, (ad, san, yil, akim, muze, dosya) in enumerate(
        varsayilan_eserler, start=1
    ):
      uri = _yerel_data_uri(dosya) or _yerel_data_uri("galeri.png")
      if akim:
        akim_kumesi.add(akim)
        if uri:
          tablo_eser_gorselleri.setdefault(_tr_normalize(akim), uri)
      eser_kayitlari.append({
          "tur": "eser",
          "id": idx,
          "ad": ad,
          "sanatci": san,
          "yil": yil,
          "akim": akim,
          "muze": muze,
          "dosya": dosya,
          "g_key": gorsel_kaydet(dosya, uri),
          "aciklama": (
              f"{ad}, {san} tarafından ({yil}) üretilmiş tanınmış bir sanat"
              " eseridir."
          ),
      })

  if not sanatci_kayitlari:
    varsayilan_sanatcilar = [
        (
            "Leonardo da Vinci",
            "İtalya",
            "Rönesans",
            "1452",
            "1519",
            "Rönesans döneminin çok yönlü sanatçısı ve düşünürüdür.",
        ),
        (
            "Vincent van Gogh",
            "Hollanda",
            "Post-Empresyonizm",
            "1853",
            "1890",
            (
                "Yoğun fırça darbeleri ve canlı renkleriyle tanınan"
                " Post-Empresyonist ressamdır."
            ),
        ),
        (
            "Claude Monet",
            "Fransa",
            "Empresyonizm",
            "1840",
            "1926",
            "İzlenimcilik akımının öncü ressamlarındandır.",
        ),
        (
            "Pablo Picasso",
            "İspanya",
            "Kübizm",
            "1881",
            "1973",
            (
                "Kübizmin kurucularından biri olarak 20. yüzyıl sanatını"
                " derinden etkilemiştir."
            ),
        ),
    ]
    for idx, (isim, ulke, akim, d, o, biyo) in enumerate(
        varsayilan_sanatcilar, start=1
    ):
      cozulmus_portre = _portre_kaynagi_al(isim, "")
      g_key = (
          gorsel_kaydet(f"portre:{_tr_normalize(isim)}:{idx}", cozulmus_portre)
          if cozulmus_portre
          else ""
      )
      sanatci_kayitlari.append({
          "tur": "sanatci",
          "id": idx,
          "isim": isim,
          "ulke": ulke,
          "akim": akim,
          "dogum_yili": d,
          "olum_yili": o,
          "biyografi": biyo,
          "g_key": g_key,
      })

  akim_kayitlari = []
  for idx, akim_adi in enumerate(
      sorted(akim_kumesi, key=lambda x: x.lower()), start=1
  ):
    ozel = AKIM_DETAY_BILGILERI.get(akim_adi, {})
    donem = ozel.get("donem") or "Sanat Tarihi Akımı"
    aciklama = ozel.get("aciklama") or (
        f"{akim_adi}, sanat tarihinde kendine özgü biçim dili, estetik"
        " yaklaşımı ve dönem özellikleriyle öne çıkan önemli bir akımdır."
    )
    akim_uri, akim_anahtar = _akim_gorseli_coz(akim_adi, tablo_eser_gorselleri)
    akim_kayitlari.append({
        "tur": "akim",
        "id": idx,
        "ad": akim_adi,
        "donem": donem,
        "g_key": gorsel_kaydet(akim_anahtar, akim_uri),
        "aciklama": aciklama,
    })

  return eser_kayitlari, sanatci_kayitlari, akim_kayitlari, gorsel_haritasi


def render_anasayfa():
  kullanici_ham = str(st.session_state.get("kullanici", "Elif"))
  kullanici = html.escape(kullanici_ham)
  kullanici_js = json.dumps(kullanici_ham, ensure_ascii=False)

  st.markdown(
      """
      <style>
      #MainMenu, header, footer, [data-testid="stHeader"] {display: none !important;}
      html, body, .stApp, [data-testid="stAppViewContainer"], .main, [data-testid="stMain"] {
          background: #17141a !important;
          padding: 0 !important;
          margin: 0 !important;
          max-width: 100vw !important;
          width: 100vw !important;
          height: 100vh !important;
          overflow: hidden !important;
      }
      .block-container, [data-testid="stMainBlockContainer"] {
          padding: 0 !important;
          margin: 0 !important;
          max-width: 100vw !important;
          width: 100vw !important;
          height: 100vh !important;
          overflow: hidden !important;
      }
      [data-testid="stVerticalBlock"], .element-container {
          width: 100% !important;
          max-width: 100vw !important;
          height: 100vh !important;
          padding: 0 !important;
          margin: 0 !important;
      }
      iframe {
          width: 100% !important;
          max-width: 100vw !important;
          height: 100vh !important;
          min-height: 100vh !important;
          display: block !important;
      }
      </style>
      """,
      unsafe_allow_html=True,
  )

  banner_bg = resim_b64("Yıldızlı Gece Galerisinde Zamansız Zarafet.png")
  kat_1 = resim_b64("akımmm.jpg")
  kat_2 = resim_b64("davinci.jpg")
  kat_3 = resim_b64("eser.webp")
  kat_4 = resim_b64("muze.jpeg")

  e1_img = _eser_kutu_gorseli(GECICI_ESER_GORSELLERI[0], "🖼️", "center top")
  e2_img = _eser_kutu_gorseli(GECICI_ESER_GORSELLERI[1], "🌌", "center")
  e3_img = _eser_kutu_gorseli(GECICI_ESER_GORSELLERI[2], "🪷", "center")
  e4_img = _eser_kutu_gorseli(GECICI_ESER_GORSELLERI[3], "🌊", "center")
  e5_img = _eser_kutu_gorseli(GECICI_ESER_GORSELLERI[4], "🌻", "center")

  ara_b64, ara_mime = _ilk_mevcut_b64(
      ARA_BANT_GORSELI, "niluferler.jpg", "yıldızlıgece.webp", "galeri.png"
  )
  ara_bant_style = (
      f"background-image: linear-gradient(90deg, rgba(16,13,16,0.34) 0%,"
      f" rgba(16,13,16,0.22) 50%, rgba(16,13,16,0.34) 100%),"
      f' url("data:{ara_mime};base64,{ara_b64}"); background-size: cover;'
      " background-position: center; filter: saturate(1.12) contrast(1.05);"
      if ara_b64
      else (
          "background: linear-gradient(135deg, rgba(38,44,34,0.88),"
          " rgba(20,16,19,0.95));"
      )
  )

  alt_b64, alt_mime = _ilk_mevcut_b64(
      ALT_BANT_GORSELI, "niluferler.jpg", "yıldızlıgece.webp", "galeri.png"
  )
  alt_bant_style = (
      f"background-image: linear-gradient(180deg, rgba(16,13,16,0.24) 0%,"
      f" rgba(16,13,16,0.38) 100%),"
      f' url("data:{alt_mime};base64,{alt_b64}"); background-size: cover;'
      " background-position: center bottom; filter: saturate(1.12)"
      " contrast(1.05);"
      if alt_b64
      else (
          "background: linear-gradient(135deg, rgba(42,33,28,0.88),"
          " rgba(20,16,19,0.95));"
      )
  )

  haberler = [
      {
          "id": 0,
          "baslik": "Louvre Müzesi'nde Yeni Sergi",
          "ozet": (
              "Paris'teki Louvre Müzesi, bu yıl sanatseverleri büyüleyecek yeni"
              " bir sergiye ev sahipliği yapıyor."
          ),
          "tarih": "Sanat Dünyası • Güncel",
          "dosya": "louvre.jpg",
          "ikon": "🏛️",
          "detay": (
              "Paris'teki Louvre Müzesi, klasik dönemden modern anlatılara uzanan"
              " seçkin yapıtları bir araya getiren yeni sergisiyle ziyaretçilerini"
              " ağırlıyor. Sergi kapsamında küratoryal seçki, restorasyon"
              " notları ve dönemin ışık-mekân anlayışına dair özel bölümler"
              " öne çıkıyor."
          ),
      },
      {
          "id": 1,
          "baslik": "Van Gogh'un Eserleri Yeniden Keşfediliyor",
          "ozet": (
              "Sanatçının bilinmeyen mektupları, eserleri hakkında yeni"
              " ipuçları sunuyor."
          ),
          "tarih": "Sanat Dünyası • Arşiv & Araştırma",
          "dosya": "yıldızlıgece.webp",
          "ikon": "🌌",
          "detay": (
              "Vincent van Gogh'un fırça dokularına, renk tercihlerine ve üretim"
              " süreçlerine ışık tutan mektuplar ve teknik incelemeler, ünlü"
              " tabloların ardındaki duygusal ve estetik bağlamı daha görünür"
              " kılıyor."
          ),
      },
      {
          "id": 2,
          "baslik": "Modern Sanatın Yükselişi",
          "ozet": (
              "20. yüzyılın modern sanat akımı, günümüzde hâlâ ilham vermeye"
              " devam ediyor."
          ),
          "tarih": "Sanat Dünyası • Akımlar",
          "dosya": "akımmm.jpg",
          "ikon": "🎨",
          "detay": (
              "Geleneksel kalıpları dönüştüren 20. yüzyıl modern sanat anlayışı;"
              " renk, biçim ve özgür ifade arayışıyla çağdaş galerilerde ve"
              " tasarım dünyasında etkisini sürdürmeye devam ediyor."
          ),
      },
  ]

  eser_kayitlari, sanatci_kayitlari, akim_kayitlari, gorsel_haritasi = (
      _arama_verilerini_yukle()
  )
  arama_verileri = {
      "eserler": eser_kayitlari,
      "sanatcilar": sanatci_kayitlari,
      "akimlar": akim_kayitlari,
  }
  arama_verileri_js = json.dumps(arama_verileri, ensure_ascii=False)
  gorsel_haritasi_js = json.dumps(gorsel_haritasi, ensure_ascii=False)

  haberler_js = json.dumps(haberler, ensure_ascii=False)
  haber_gorselleri_js = json.dumps(
      [
          _gorsel_etiketi(h["dosya"], h["ikon"], "width:100%; height:210px;")
          for h in haberler
      ],
      ensure_ascii=False,
  )

  haber_kartlari_html = ""
  for h in haberler:
    h_img = _gorsel_etiketi(
        h["dosya"],
        h["ikon"],
        "width:100%; height:205px; object-position:center 22%;",
    )
    haber_kartlari_html += f"""
        <div class="haber-kart" onclick="haberDetayAc({h['id']})">
            <div class="haber-gorsel">{h_img}</div>
            <div class="haber-govde">
                <div class="haber-baslik">{h['baslik']}</div>
                <div class="haber-ozet">{h['ozet']}</div>
            </div>
        </div>
        """

  banner_style = (
      f"background-image: linear-gradient(90deg, rgba(18,14,17,0.34) 0%,"
      f" rgba(18,14,17,0.12) 55%, rgba(18,14,17,0.0) 100%),"
      f" url('data:image/png;base64,{banner_bg}'); background-size: cover;"
      " background-position: center; filter: saturate(1.10) contrast(1.04);"
      if banner_bg
      else (
          "background: linear-gradient(135deg, rgba(42,33,28,0.85),"
          " rgba(20,16,19,0.95));"
      )
  )

  c1_img = (
      f'<img src="data:image/jpeg;base64,{kat_1}" style="width:100%;'
      ' height:100%; object-fit:cover; border-radius:10px;">'
      if kat_1
      else '<span style="font-size:24px;">🎨</span>'
  )
  c2_img = (
      f'<img src="data:image/jpeg;base64,{kat_2}" style="width:100%;'
      ' height:100%; object-fit:cover; border-radius:10px;">'
      if kat_2
      else '<span style="font-size:24px;">🖼️</span>'
  )
  c3_img = (
      f'<img src="data:image/webp;base64,{kat_3}" style="width:100%;'
      ' height:100%; object-fit:cover; border-radius:10px;">'
      if kat_3
      else '<span style="font-size:24px;">🏛️</span>'
  )
  c4_img = (
      f'<img src="data:image/jpeg;base64,{kat_4}" style="width:100%;'
      ' height:100%; object-fit:cover; border-radius:10px;">'
      if kat_4
      else '<span style="font-size:24px;">🏛️</span>'
  )

  html_icerik = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,500&display=swap" rel="stylesheet">
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
    background: radial-gradient(ellipse at 12% 35%, rgba(214,160,110,.28) 0%, transparent 45%), linear-gradient(160deg, #3f332f 0%, #262024 45%, #17141a 100%);
    font-family: 'Cormorant Garamond', Georgia, serif;
    color: #f0dfc8;
    height: 100vh;
    width: 100%;
    display: flex;
    overflow: hidden;
}}
.sol-menu {{
    width: 260px;
    height: 100vh;
    overflow-y: auto;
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
    padding: 24px 32px 36px 32px;
    width: calc(100% - 260px);
    height: 100vh;
    overflow-y: auto;
}}
.galeri-banner {{
    {banner_style}
    border: 1px solid rgba(232,201,163,.35);
    border-radius: 22px;
    padding: 28px 48px;
    text-align: left;
    box-shadow: 0 20px 40px rgba(0,0,0,0.6);
    position: relative;
}}
.banner-baslik {{
    font-size: 60px;
    color: #f3e2cc;
    font-weight: 600;
    margin: 8px 0 2px 0;
    letter-spacing: 1px;
    text-shadow: 0 2px 14px rgba(0,0,0,0.75);
}}
.banner-alt {{
    font-style: italic;
    font-size: 20px;
    color: #e6cfae;
    margin-bottom: 20px;
    text-shadow: 0 2px 10px rgba(0,0,0,0.75);
}}
.quote-box {{
    max-width: 520px;
    margin: 0;
    background: rgba(18, 14, 17, 0.72);
    border: 1px solid rgba(232, 201, 163, 0.3);
    border-radius: 12px;
    padding: 10px 20px;
    backdrop-filter: blur(6px);
}}
.arama-bolumu {{
    position: relative;
    max-width: 100%;
    margin: 20px auto;
    z-index: 250;
}}
.arama-kapsayici {{
    max-width: 100%;
    display: flex;
    align-items: center;
    background: rgba(18, 14, 17, 0.88);
    border: 1px solid rgba(232, 201, 163, 0.35);
    border-radius: 999px;
    padding: 8px 15px 8px 22px;
    box-shadow: 0 10px 25px rgba(0,0,0,0.4);
}}
.arama-kapsayici input {{
    background: transparent;
    border: none;
    color: #f0dfc8;
    font-size: 18px;
    width: 100%;
    outline: none;
    font-family: 'Cormorant Garamond', Georgia, serif;
}}
.arama-kapsayici input::placeholder {{ color: #8c765d; }}
.arama-btn {{
    width: 40px;
    height: 40px;
    background: #ecd0ab;
    border: none;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    color: #241f22;
    font-size: 18px;
    flex-shrink: 0;
    transition: background 0.3s;
}}
.arama-btn:hover {{ background: #f3e2cc; }}

/* Canlı Arama Öneri Listesi */
.arama-onerileri {{
    display: none;
    position: absolute;
    top: calc(100% + 8px);
    left: 0;
    right: 0;
    background: rgba(18, 14, 17, 0.98);
    border: 1px solid rgba(232, 201, 163, 0.42);
    border-radius: 16px;
    padding: 8px;
    box-shadow: 0 20px 44px rgba(0, 0, 0, 0.78);
    max-height: 360px;
    overflow-y: auto;
}}
.arama-onerileri.acik {{
    display: block;
}}
.arama-grup-baslik {{
    font-size: 12.5px;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    color: #c8a274;
    padding: 6px 12px 4px 12px;
    font-weight: 600;
}}
.arama-oneri-satir {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 8px 12px;
    border-radius: 11px;
    cursor: pointer;
    transition: background 0.15s ease;
}}
.arama-oneri-satir:hover {{
    background: rgba(214, 173, 124, 0.16);
}}
.arama-oneri-sol {{
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
}}
.arama-oneri-gorsel {{
    width: 42px;
    height: 42px;
    border-radius: 8px;
    overflow: hidden;
    background: #271f22;
    border: 1px solid rgba(217, 176, 136, 0.32);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    font-size: 19px;
    color: #e6c69c;
}}
.arama-oneri-gorsel img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}}
.arama-oneri-metin {{
    min-width: 0;
}}
.arama-oneri-ad {{
    font-size: 17px;
    font-weight: 600;
    color: #f3e2cc;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.arama-oneri-alt {{
    font-style: italic;
    font-size: 13.5px;
    color: #c4a37d;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.arama-oneri-etiket {{
    font-size: 12.5px;
    padding: 3px 10px;
    border-radius: 999px;
    background: rgba(214, 173, 124, 0.14);
    border: 1px solid rgba(214, 173, 124, 0.28);
    color: #e6c69c;
    flex-shrink: 0;
}}
.arama-bos {{
    padding: 16px;
    text-align: center;
    color: #cfa97c;
    font-style: italic;
    font-size: 16px;
}}

.kategori-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 24px;
}}
.kategori-kart {{
    background: rgba(18, 14, 17, 0.6);
    border: 1px solid rgba(232, 201, 163, 0.25);
    border-radius: 16px;
    padding: 14px 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    cursor: pointer;
    transition: all 0.3s ease;
    box-shadow: 0 6px 15px rgba(0,0,0,0.3);
}}
.kategori-kart:hover {{
    transform: translateY(-3px);
    border-color: rgba(232, 201, 163, 0.6);
    background: rgba(26, 20, 23, 0.9);
}}
.kart-sol {{
    display: flex;
    align-items: center;
    gap: 12px;
}}
.kart-gorsel {{
    width: 50px;
    height: 50px;
    border-radius: 10px;
    border: 1px solid rgba(217, 176, 136, 0.4);
    background: #3a2f2b;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    flex-shrink: 0;
}}
.kart-metin {{
    font-size: 17px;
    color: #f3e2cc;
    font-weight: 600;
    line-height: 1.15;
}}
.kart-ok {{
    color: #d9b088;
    font-size: 18px;
}}
.eserler-baslik-satir {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}}
.eserler-grid {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 14px;
    margin-bottom: 24px;
}}
.eser-kart {{
    background: rgba(18, 14, 17, 0.6);
    border: 1px solid rgba(232, 201, 163, 0.25);
    border-radius: 14px;
    overflow: hidden;
    text-align: center;
    transition: transform 0.3s ease;
    box-shadow: 0 6px 15px rgba(0,0,0,0.3);
    cursor: pointer;
}}
.eser-kart:hover {{
    transform: translateY(-4px);
    border-color: rgba(232, 201, 163, 0.6);
}}
.eser-gorsel-kutu {{
    width: 100%;
    height: 185px;
    overflow: hidden;
    background: #221c20;
}}
.eser-isim {{
    font-size: 15px;
    color: #f3e2cc;
    padding: 10px 6px;
    font-weight: 600;
}}

/* Orta Alıntı Bandı */
.ara-alinti-bant {{
    {ara_bant_style}
    border: 1px solid rgba(232, 201, 163, 0.38);
    border-radius: 18px;
    padding: 28px 24px;
    text-align: center;
    margin-bottom: 26px;
    box-shadow: 0 12px 28px rgba(0,0,0,0.45);
}}
.ara-alinti-metin {{
    font-style: italic;
    font-size: 27px;
    color: #f5e6d1;
    line-height: 1.25;
    text-shadow: 0 2px 14px rgba(0,0,0,0.9);
}}
.ara-alinti-yildiz {{
    color: #d9b088;
    font-size: 13px;
    margin-top: 6px;
    letter-spacing: 6px;
    text-shadow: 0 2px 10px rgba(0,0,0,0.9);
}}

/* Sanat Dünyasından Bölümü */
.haber-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-bottom: 26px;
}}
.haber-kart {{
    background: rgba(18, 14, 17, 0.78);
    border: 1px solid rgba(232, 201, 163, 0.28);
    border-radius: 16px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    transition: transform 0.25s ease, border-color 0.25s ease;
    box-shadow: 0 10px 24px rgba(0,0,0,0.45);
    cursor: pointer;
}}
.haber-kart:hover {{
    transform: translateY(-3px);
    border-color: rgba(232, 201, 163, 0.65);
}}
.haber-gorsel {{
    width: 100%;
    height: 205px;
    overflow: hidden;
    border-bottom: 1px solid rgba(232, 201, 163, 0.2);
}}
.haber-govde {{
    padding: 14px 16px 16px 16px;
    text-align: left;
}}
.haber-baslik {{
    font-size: 20px;
    font-weight: 600;
    color: #f3e2cc;
    line-height: 1.2;
    margin-bottom: 7px;
}}
.haber-ozet {{
    font-size: 14.5px;
    line-height: 1.4;
    color: #d4be9f;
}}

/* Alt Çağrı Banner'ı */
.alt-cagri-bant {{
    {alt_bant_style}
    border: 1px solid rgba(232, 201, 163, 0.38);
    border-radius: 20px;
    padding: 28px 24px;
    text-align: center;
    box-shadow: 0 14px 32px rgba(0,0,0,0.5);
}}
.alt-cagri-kutu {{
    max-width: 440px;
    margin: 0 auto;
    background: rgba(18, 14, 17, 0.76);
    border: 1px solid rgba(232, 201, 163, 0.32);
    border-radius: 18px;
    padding: 18px 24px;
    backdrop-filter: blur(5px);
}}
.alt-cagri-baslik {{
    font-size: 28px;
    font-weight: 600;
    color: #f3e2cc;
    margin-top: 4px;
}}
.alt-cagri-alt {{
    font-style: italic;
    font-size: 16px;
    color: #d8bc96;
    margin: 4px 0 14px 0;
}}
.hemen-kesfet-btn {{
    background: linear-gradient(90deg, #b5844c 0%, #dec094 50%, #b5844c 100%);
    color: #1c1517;
    border: 1px solid rgba(240, 213, 176, 0.6);
    border-radius: 999px;
    padding: 7px 22px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 15.5px;
    font-weight: 600;
    cursor: pointer;
    transition: transform 0.2s ease;
}}
.hemen-kesfet-btn:hover {{
    transform: scale(1.03);
}}

/* Haber ve Sanat Akımı Modalı */
.modal-arka {{
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(10, 8, 10, 0.78);
    z-index: 999;
    align-items: center;
    justify-content: center;
    padding: 20px;
}}
.modal-arka.acik {{
    display: flex;
}}
.modal-kutu {{
    max-width: 560px;
    width: 100%;
    background: rgba(20, 15, 18, 0.97);
    border: 1.5px solid #c99d66;
    outline: 1px solid rgba(232, 201, 163, 0.25);
    outline-offset: -6px;
    border-radius: 18px;
    padding: 22px 24px;
    box-shadow: 0 22px 48px rgba(0,0,0,0.75);
    position: relative;
}}
.modal-kapat {{
    position: absolute;
    top: 14px;
    right: 16px;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    border: 1px solid rgba(232, 201, 163, 0.45);
    background: rgba(30, 23, 27, 0.9);
    color: #f3e2cc;
    font-size: 16px;
    cursor: pointer;
}}
.modal-gorsel {{
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(232, 201, 163, 0.3);
    margin-bottom: 14px;
    max-height: 250px;
}}
.modal-gorsel img {{
    width: 100%;
    height: 230px;
    object-fit: cover;
    display: block;
}}
.modal-baslik {{
    font-size: 28px;
    color: #f3e2cc;
    font-weight: 600;
    text-align: center;
}}
.modal-meta {{
    font-size: 14.5px;
    font-style: italic;
    color: #d6b287;
    text-align: center;
    margin: 4px 0 12px 0;
}}
.modal-detay {{
    font-size: 15.5px;
    line-height: 1.52;
    color: #e8d6be;
}}
</style>
</head>
<body>
    <aside class="sol-menu" id="solMenu">
        <div>
            <div class="menu-logo">
                <svg width="40" height="40" viewBox="0 0 100 100" style="margin-bottom:4px;">
                    <circle cx="50" cy="50" r="32" fill="none" stroke="#d9b088" stroke-width="1.6"/>
                    <polygon points="50,3 56,44 97,50 56,56 50,97 44,56 3,50 44,44" fill="#ecd0ab"/>
                    <circle cx="50" cy="50" r="4" fill="#241f22"/>
                </svg><br>
                Sanat Pusulası
            </div>
            <div class="menu-item aktif" onclick="sayfayaGit('anasayfa')"><span class="menu-ikon">🏠</span><span>Ana Sayfa</span></div>
            <div class="menu-item" onclick="sayfayaGit('galeri')"><span class="menu-ikon">🎨</span><span>Sanat Galerisi</span></div>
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
        <div class="galeri-banner">
            <div style="margin-bottom: 6px;">
                <svg width="38" height="38" viewBox="0 0 100 100"><polygon points="50,2 56,44 98,50 56,56 50,98 44,56 2,50 44,44" fill="#ecd0ab"/><circle cx="50" cy="50" r="4" fill="#241f22"/></svg>
            </div>
            <div class="banner-baslik">Sanat Pusulası</div>
            <div class="banner-alt">Sanatın büyüülü dünyasında keşif yolculuğuna hoş geldin, {kullanici}!</div>
            <div class="quote-box">
                <div style="font-style: italic; font-size: 19px; color: #ecd9bf;">“Sanat, hayatı daha anlamlı kılar.”</div>
                <div style="font-size: 14px; color: #c9b08f; margin-top: 3px; font-style: italic;">– Leonardo da Vinci –</div>
            </div>
        </div>

        <div class="arama-bolumu" id="aramaBolumu">
            <div class="arama-kapsayici">
                <span style="color: #d9b088; font-size: 19px; margin-right: 12px;">🔍</span>
                <input
                    id="anaAramaInput"
                    type="text"
                    autocomplete="off"
                    placeholder="Aradığın sanat eserini, sanatçıyı veya akımı yaz..."
                    oninput="aramaZamanla()"
                    onfocus="aramaOnerileriniGuncelle()"
                    onkeydown="aramaKlavyeKontrol(event)"
                >
                <button type="button" class="arama-btn" onclick="ilkSonucuAc()">→</button>
            </div>
            <div class="arama-onerileri" id="aramaOnerileri"></div>
        </div>

        <div class="kategori-grid">
            <div class="kategori-kart" onclick="sayfayaGit('akimlar')">
                <div class="kart-sol">
                    <div class="kart-gorsel">{c1_img}</div>
                    <div class="kart-metin">Sanat<br>Akımları</div>
                </div>
                <div class="kart-ok">›</div>
            </div>
            <div class="kategori-kart" onclick="sayfayaGit('sanatcilar')">
                <div class="kart-sol">
                    <div class="kart-gorsel">{c2_img}</div>
                    <div class="kart-metin">Ünlü<br>Sanatçılar</div>
                </div>
                <div class="kart-ok">›</div>
            </div>
            <div class="kategori-kart" onclick="sayfayaGit('galeri')">
                <div class="kart-sol">
                    <div class="kart-gorsel">{c3_img}</div>
                    <div class="kart-metin">Eserler</div>
                </div>
                <div class="kart-ok">›</div>
            </div>
            <div class="kategori-kart" onclick="sayfayaGit('muzeler')">
                <div class="kart-sol">
                    <div class="kart-gorsel">{c4_img}</div>
                    <div class="kart-metin">Müzeler</div>
                </div>
                <div class="kart-ok">›</div>
            </div>
        </div>

        <div class="eserler-baslik-satir">
            <h3 style="color: #f3e2cc; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 26px; margin:0;">✨ Öne Çıkan Eserler</h3>
            <span style="color: #d9b088; cursor: pointer; font-style: italic; font-size: 17px;" onclick="sayfayaGit('galeri')">Tümünü Gör →</span>
        </div>

        <div class="eserler-grid">
            <div class="eser-kart" onclick="oneCikanEserAc('Mona Lisa')">
                <div class="eser-gorsel-kutu">{e1_img}</div>
                <div class="eser-isim">Mona Lisa</div>
            </div>
            <div class="eser-kart" onclick="oneCikanEserAc('Yıldızlı Gece')">
                <div class="eser-gorsel-kutu">{e2_img}</div>
                <div class="eser-isim">Yıldızlı Gece</div>
            </div>
            <div class="eser-kart" onclick="oneCikanEserAc('Nilüferler')">
                <div class="eser-gorsel-kutu">{e3_img}</div>
                <div class="eser-isim">Nilüferler</div>
            </div>
            <div class="eser-kart" onclick="oneCikanEserAc('Büyük Dalga')">
                <div class="eser-gorsel-kutu">{e4_img}</div>
                <div class="eser-isim">Büyük Dalga</div>
            </div>
            <div class="eser-kart" onclick="oneCikanEserAc('Ayçiçekleri')">
                <div class="eser-gorsel-kutu">{e5_img}</div>
                <div class="eser-isim">Ayçiçekleri</div>
            </div>
        </div>

        <div class="ara-alinti-bant">
            <div class="ara-alinti-metin">“Sanat, insanın iç dünyasına<br>uzanan bir köprüdür.”</div>
            <div class="ara-alinti-yildiz">✦</div>
        </div>

        <div class="eserler-baslik-satir">
            <h3 style="color: #f3e2cc; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 26px; margin:0;">🗞️ Sanat Dünyasından</h3>
            <span style="color: #d9b088; cursor: pointer; font-style: italic; font-size: 17px;" onclick="haberDetayAc(0)">Tüm Haberleri Gör →</span>
        </div>

        <div class="haber-grid">
            {haber_kartlari_html}
        </div>

        <div class="alt-cagri-bant">
            <div class="alt-cagri-kutu">
                <div style="color:#d9b088; font-size:15px;">✦</div>
                <div class="alt-cagri-baslik">Sanat Yolculuğuna Başla</div>
                <div class="alt-cagri-alt">Keşfet, öğren, ilham al...</div>
                <button class="hemen-kesfet-btn" onclick="sayfayaGit('galeri')">Hemen Keşfet  →</button>
            </div>
        </div>
    </div>

    <div class="modal-arka" id="haberModal" onclick="haberModalKapatArka(event)">
        <div class="modal-kutu">
            <button class="modal-kapat" onclick="haberModalKapat()">✕</button>
            <div class="modal-gorsel" id="haberModalGorsel"></div>
            <div class="modal-baslik" id="haberModalBaslik"></div>
            <div class="modal-meta" id="haberModalMeta"></div>
            <div class="modal-detay" id="haberModalDetay"></div>
        </div>
    </div>

<script>
const haberVerileri = {haberler_js};
const haberGorselleri = {haber_gorselleri_js};
const ARAMA_VERILERI = {arama_verileri_js};
const GORSEL_HARITASI = {gorsel_haritasi_js};
const AKTIF_KULLANICI = {kullanici_js};

let sonAramaSonuclari = [];
let aramaZamanlayici = null;

function sayfayaGit(hedef) {{
    const btn = window.parent.document.querySelector(".st-key-gecis_" + hedef + " button");
    if (btn) btn.click();
}}

function metinEsc(str) {{
    return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}}

function trKucuk(str) {{
    return String(str || "").toLocaleLowerCase("tr").trim();
}}

function gorselGetir(item) {{
    if (!item || !item.g_key) return "";
    return GORSEL_HARITASI[item.g_key] || "";
}}

function eserDetayAc(item) {{
    if (!item) return;
    const eid = String(item.id || 0);
    const ead = String(item.ad || "");
    const esan = String(item.sanatci || "");
    const payload = Object.assign({{}}, item, {{ gorsel: gorselGetir(item) }});
    try {{
        window.parent.localStorage.setItem("sanat_pusulasi_geri_sayfa_" + AKTIF_KULLANICI, "anasayfa");
        window.parent.localStorage.setItem("sanat_pusulasi_secili_eser_" + AKTIF_KULLANICI, JSON.stringify(payload));
        window.parent.localStorage.setItem("sanat_pusulasi_secili_eser_id_" + AKTIF_KULLANICI, eid);
        window.parent.localStorage.setItem("sanat_pusulasi_secili_eser_ad_" + AKTIF_KULLANICI, ead);
        if (esan) {{
            window.parent.localStorage.setItem("sanat_pusulasi_secili_sanatci_adi_" + AKTIF_KULLANICI, esan);
        }}
        window.parent.localStorage.removeItem("sanat_pusulasi_sanatci_mod_" + AKTIF_KULLANICI);
    }} catch (e) {{}}

    try {{
        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        u.searchParams.delete("sanatci_mod");
        u.searchParams.delete("sanatci_id");
        u.searchParams.set("detay", "1");
        u.searchParams.set("eser_id", eid);
        u.searchParams.set("eser_ad", ead);
        u.searchParams.set("sanatci", esan);
        window.parent.history.replaceState({{}}, "", u.toString());
    }} catch (e) {{}}

    const btn = window.parent.document.querySelector(".st-key-gecis_eser_detay button");
    if (btn) btn.click();
}}

function oneCikanEserAc(eserAdi) {{
    const hedefNorm = trKucuk(eserAdi);
    const eserler = ARAMA_VERILERI.eserler || [];
    const eslesme =
        eserler.find(e => trKucuk(e.ad) === hedefNorm) ||
        eserler.find(e => trKucuk(e.ad).includes(hedefNorm) || hedefNorm.includes(trKucuk(e.ad)));

    if (eslesme) {{
        eserDetayAc(eslesme);
        return;
    }}

    eserDetayAc({{
        tur: "eser",
        id: 0,
        ad: eserAdi,
        sanatci: "",
        yil: "",
        akim: "",
        muze: "Sanat Pusulası Koleksiyonu",
        dosya: "",
        g_key: "",
        aciklama: ""
    }});
}}

function sanatciDetayAc(item) {{
    if (!item) return;
    const sid = String(item.id || 0);
    const sisim = String(item.isim || "");
    const payload = Object.assign({{}}, item, {{ gorsel: gorselGetir(item) }});
    try {{
        window.parent.localStorage.setItem("sanat_pusulasi_geri_sayfa_" + AKTIF_KULLANICI, "anasayfa");
        window.parent.localStorage.setItem("sanat_pusulasi_sanatci_mod_" + AKTIF_KULLANICI, "1");
        window.parent.localStorage.setItem("sanat_pusulasi_secili_sanatci_adi_" + AKTIF_KULLANICI, sisim);
        window.parent.localStorage.setItem("sanat_pusulasi_secili_sanatci_id_" + AKTIF_KULLANICI, sid);
        window.parent.localStorage.setItem("sanat_pusulasi_secili_sanatci_" + AKTIF_KULLANICI, JSON.stringify(payload));
    }} catch (e) {{}}

    try {{
        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        u.searchParams.delete("eser_id");
        u.searchParams.delete("eser_ad");
        u.searchParams.set("detay", "1");
        u.searchParams.set("sanatci_mod", "1");
        u.searchParams.set("sanatci_id", sid);
        u.searchParams.set("sanatci", sisim);
        window.parent.history.replaceState({{}}, "", u.toString());
    }} catch (e) {{}}

    const btn = window.parent.document.querySelector(".st-key-gecis_eser_detay button");
    if (btn) btn.click();
}}

function akimPopupAc(item) {{
    if (!item) return;
    const src = gorselGetir(item);
    const gorselHtml = src
        ? `<img src="${{metinEsc(src)}}" alt="${{metinEsc(item.ad)}}">`
        : `<div style="height:210px; display:flex; align-items:center; justify-content:center; font-size:40px; background:#251f21;">🏛️</div>`;
    document.getElementById("haberModalGorsel").innerHTML = gorselHtml;
    document.getElementById("haberModalBaslik").textContent = item.ad || "";
    document.getElementById("haberModalMeta").textContent = item.donem || "Sanat Akımı";
    document.getElementById("haberModalDetay").textContent = item.aciklama || "";
    document.getElementById("haberModal").classList.add("acik");
}}

function aramaSecimiCalistir(index) {{
    const secilen = sonAramaSonuclari[index];
    if (!secilen) return;
    document.getElementById("aramaOnerileri").classList.remove("acik");
    if (secilen.tur === "eser") {{
        eserDetayAc(secilen);
    }} else if (secilen.tur === "sanatci") {{
        sanatciDetayAc(secilen);
    }} else if (secilen.tur === "akim") {{
        akimPopupAc(secilen);
    }}
}}

function aramaZamanla() {{
    if (aramaZamanlayici) clearTimeout(aramaZamanlayici);
    aramaZamanlayici = setTimeout(aramaOnerileriniGuncelle, 55);
}}

function aramaOnerileriniGuncelle() {{
    const input = document.getElementById("anaAramaInput");
    const kutu = document.getElementById("aramaOnerileri");
    const q = trKucuk(input ? input.value : "");

    if (!q) {{
        sonAramaSonuclari = [];
        kutu.classList.remove("acik");
        kutu.innerHTML = "";
        return;
    }}

    const eserEslesmeler = (ARAMA_VERILERI.eserler || []).filter(e =>
        trKucuk(e.ad).includes(q) ||
        trKucuk(e.sanatci).includes(q) ||
        trKucuk(e.akim).includes(q)
    ).slice(0, 4);

    const sanatciEslesmeler = (ARAMA_VERILERI.sanatcilar || []).filter(s =>
        trKucuk(s.isim).includes(q) ||
        trKucuk(s.akim).includes(q) ||
        trKucuk(s.ulke).includes(q)
    ).slice(0, 4);

    const akimEslesmeler = (ARAMA_VERILERI.akimlar || []).filter(a =>
        trKucuk(a.ad).includes(q) ||
        trKucuk(a.donem).includes(q)
    ).slice(0, 4);

    sonAramaSonuclari = [
        ...eserEslesmeler,
        ...sanatciEslesmeler,
        ...akimEslesmeler,
    ];

    if (sonAramaSonuclari.length === 0) {{
        kutu.innerHTML = `<div class="arama-bos">"${{metinEsc(input.value.trim())}}" için eşleşen eser, sanatçı veya akım bulunamadı.</div>`;
        kutu.classList.add("acik");
        return;
    }}

    let htmlParcalari = [];
    let globalIdx = 0;

    function grupOlustur(baslik, liste, etiket, altBilgiFunc, baslikFunc, ikon) {{
        if (!liste.length) return;
        let satirlar = `<div class="arama-grup-baslik">${{metinEsc(baslik)}}</div>`;
        for (const item of liste) {{
            const idx = globalIdx++;
            const src = gorselGetir(item);
            const gorselIc = src
                ? `<img src="${{metinEsc(src)}}" alt="${{metinEsc(baslikFunc(item))}}" referrerpolicy="no-referrer" loading="lazy" onerror="this.style.display='none';this.parentNode.textContent='${{ikon}}';">`
                : `<span>${{ikon}}</span>`;
            satirlar += `
                <div class="arama-oneri-satir" onclick="aramaSecimiCalistir(${{idx}})">
                    <div class="arama-oneri-sol">
                        <div class="arama-oneri-gorsel">${{gorselIc}}</div>
                        <div class="arama-oneri-metin">
                            <div class="arama-oneri-ad">${{metinEsc(baslikFunc(item))}}</div>
                            <div class="arama-oneri-alt">${{metinEsc(altBilgiFunc(item))}}</div>
                        </div>
                    </div>
                    <span class="arama-oneri-etiket">${{metinEsc(etiket)}}</span>
                </div>
            `;
        }}
        htmlParcalari.push(satirlar);
    }}

    grupOlustur(
        "Eserler",
        eserEslesmeler,
        "Eser Detayı",
        x => `${{x.sanatci || "Bilinmeyen Sanatçı"}}${{x.yil ? " • " + x.yil : ""}}`,
        x => x.ad,
        "🖼️"
    );
    grupOlustur(
        "Sanatçılar",
        sanatciEslesmeler,
        "Sanatçı Detayı",
        x => `${{x.akim || x.ulke || "Sanatçı Profili"}}${{x.dogum_yili ? " • " + x.dogum_yili + (x.olum_yili ? " – " + x.olum_yili : "") : ""}}`,
        x => x.isim,
        "👤"
    );
    grupOlustur(
        "Sanat Akımları",
        akimEslesmeler,
        "Akım Detayı",
        x => x.donem || "Sanat Akımı",
        x => x.ad,
        "🏛️"
    );

    kutu.innerHTML = htmlParcalari.join("");
    kutu.classList.add("acik");
}}

function ilkSonucuAc() {{
    if (aramaZamanlayici) {{
        clearTimeout(aramaZamanlayici);
        aramaZamanlayici = null;
    }}
    if (!sonAramaSonuclari.length) {{
        aramaOnerileriniGuncelle();
    }}
    if (sonAramaSonuclari.length > 0) {{
        aramaSecimiCalistir(0);
    }}
}}

function aramaKlavyeKontrol(e) {{
    if (e.key === "Enter") {{
        e.preventDefault();
        ilkSonucuAc();
    }} else if (e.key === "Escape") {{
        document.getElementById("aramaOnerileri").classList.remove("acik");
    }}
}}

document.addEventListener("click", function(e) {{
    const bolum = document.getElementById("aramaBolumu");
    if (bolum && !bolum.contains(e.target)) {{
        document.getElementById("aramaOnerileri").classList.remove("acik");
    }}
}});

function haberDetayAc(id) {{
    const item = haberVerileri.find(x => x.id === id);
    if (!item) return;
    document.getElementById("haberModalGorsel").innerHTML = haberGorselleri[id] || "";
    document.getElementById("haberModalBaslik").textContent = item.baslik;
    document.getElementById("haberModalMeta").textContent = item.tarih;
    document.getElementById("haberModalDetay").textContent = item.detay;
    document.getElementById("haberModal").classList.add("acik");
}}

function haberModalKapat() {{
    document.getElementById("haberModal").classList.remove("acik");
}}

function haberModalKapatArka(e) {{
    if (e.target.id === "haberModal") {{
        haberModalKapat();
    }}
}}
</script>
</body>
</html>
"""

  components.html(html_icerik, height=900, scrolling=True)