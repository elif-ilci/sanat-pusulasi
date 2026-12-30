import json
import os
import sqlite3
import time
import urllib.parse
import urllib.request

KLASOR = os.path.dirname(os.path.abspath(__file__))
VERITABANI_YOLU = os.path.join(KLASOR, "sanat_pusulasi.db")


def _sutun_varsa_gec(cursor, tablo_adi, sutun_adi, tanim):
  cursor.execute(f"PRAGMA table_info({tablo_adi})")
  mevcut_sutunlar = {satir[1] for satir in cursor.fetchall()}
  if sutun_adi not in mevcut_sutunlar:
    cursor.execute(f"ALTER TABLE {tablo_adi} ADD COLUMN {sutun_adi} {tanim}")


def veritabanini_olustur():
  baglanti = sqlite3.connect(VERITABANI_YOLU)
  cursor = baglanti.cursor()

  try:
    cursor.execute("""
      CREATE TABLE IF NOT EXISTS sanatcilar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        isim TEXT UNIQUE NOT NULL,
        dogum_yili TEXT DEFAULT '',
        olum_yili TEXT DEFAULT '',
        ulke TEXT DEFAULT '',
        donem TEXT DEFAULT '',
        biyografi TEXT DEFAULT '',
        gorsel_url TEXT DEFAULT '',
        portre_url TEXT DEFAULT '',
        wikidata_uri TEXT DEFAULT '',
        oncelik INTEGER DEFAULT 100
      )
    """)

    cursor.execute("""
      CREATE TABLE IF NOT EXISTS tablolar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        eser_adi TEXT NOT NULL,
        yapilis_yili TEXT DEFAULT '',
        muze TEXT DEFAULT 'Bilinmiyor',
        akim TEXT DEFAULT '',
        aciklama TEXT DEFAULT '',
        yorum TEXT DEFAULT '',
        gorsel_url TEXT DEFAULT '',
        sanatci_id INTEGER,
        FOREIGN KEY (sanatci_id) REFERENCES sanatcilar(id)
      )
    """)

    _sutun_varsa_gec(cursor, "sanatcilar", "portre_url", "TEXT DEFAULT ''")
    _sutun_varsa_gec(cursor, "sanatcilar", "wikidata_uri", "TEXT DEFAULT ''")
    _sutun_varsa_gec(cursor, "sanatcilar", "oncelik", "INTEGER DEFAULT 100")

    _sutun_varsa_gec(cursor, "tablolar", "yapilis_yili", "TEXT DEFAULT ''")
    _sutun_varsa_gec(cursor, "tablolar", "muze", "TEXT DEFAULT 'Bilinmiyor'")
    _sutun_varsa_gec(cursor, "tablolar", "akim", "TEXT DEFAULT ''")
    _sutun_varsa_gec(cursor, "tablolar", "aciklama", "TEXT DEFAULT ''")
    _sutun_varsa_gec(cursor, "tablolar", "yorum", "TEXT DEFAULT ''")
    _sutun_varsa_gec(cursor, "tablolar", "gorsel_url", "TEXT DEFAULT ''")
    _sutun_varsa_gec(cursor, "tablolar", "sanatci_id", "INTEGER")

    baglanti.commit()
  finally:
    baglanti.close()


def _json_get(url, timeout=10, tekrar=1):
  istek = urllib.request.Request(
      url,
      headers={
          "User-Agent": "SanatPusulasi/1.0 (student-project@example.com)",
          "Accept": "application/json",
      },
  )
  son_hata = None
  for _ in range(tekrar + 1):
    try:
      with urllib.request.urlopen(istek, timeout=timeout) as yanit:
        return json.loads(yanit.read().decode("utf-8"))
    except Exception as exc:
      son_hata = exc
      time.sleep(0.3)
  raise son_hata


def _yil_ayikla(zaman_degeri):
  if not zaman_degeri:
    return ""
  metin = str(zaman_degeri).lstrip("+").strip()
  parcalar = metin.split("-")
  yil = parcalar[0] if parcalar else ""
  if metin.startswith("-") and yil:
    return f"-{yil}"
  return yil


def _commons_gorsel_url(dosya_adi):
  if not dosya_adi:
    return ""
  temiz = urllib.parse.quote(str(dosya_adi).replace(" ", "_"))
  return f"https://commons.wikimedia.org/wiki/Special:FilePath/{temiz}?width=500"


def wikidatadan_sanatci_aktar(hedef_sayi=1000):
  veritabanini_olustur()

  toplanan_idler = []
  gorulen_idler = set()
  sorgular = [
      "painter",
      "artist",
      "sculptor",
      "printmaker",
      "illustrator",
      "ressam",
      "sanatçı",
      "heykeltıraş",
  ]

  for terim in sorgular:
    if len(toplanan_idler) >= hedef_sayi * 2:
      break
    for sroffset in range(0, 1000, 100):
      if len(toplanan_idler) >= hedef_sayi * 2:
        break
      q = urllib.parse.quote(terim)
      url = (
          f"https://www.wikidata.org/w/api.php?action=query&list=search"
          f"&srsearch={q}&srnamespace=0&srlimit=100&sroffset={sroffset}&format=json"
      )
      try:
        veri = _json_get(url)
      except Exception as exc:
        print(f"Arama atlandı ({terim}, offset={sroffset}): {exc}")
        break

      sonuclar = veri.get("query", {}).get("search", [])
      if not sonuclar:
        break

      for item in sonuclar:
        qid = (item.get("title") or "").strip()
        if qid.startswith("Q") and qid not in gorulen_idler:
          gorulen_idler.add(qid)
          toplanan_idler.append(qid)
          if len(toplanan_idler) >= hedef_sayi * 2:
            break

      print(f"Aday ID toplandı: {len(toplanan_idler)} (terim: {terim})")

  baglanti = sqlite3.connect(VERITABANI_YOLU)
  cursor = baglanti.cursor()
  eklenen = 0

  try:
    for i in range(0, len(toplanan_idler), 50):
      if eklenen >= hedef_sayi:
        break

      grup = toplanan_idler[i : i + 50]
      ids_str = "|".join(grup)
      detay_url = (
          f"https://www.wikidata.org/w/api.php?action=wbgetentities"
          f"&ids={ids_str}&languages=tr|en&props=labels|descriptions|claims&format=json"
      )
      try:
        detay_veri = _json_get(detay_url)
      except Exception as exc:
        print(f"Detay grubu atlandı: {exc}")
        continue

      entities = detay_veri.get("entities", {})
      for qid in grup:
        if eklenen >= hedef_sayi:
          break

        ent = entities.get(qid) or {}
        labels = ent.get("labels", {})
        isim = (
            (labels.get("tr") or {}).get("value")
            or (labels.get("en") or {}).get("value")
            or ""
        ).strip()
        if not isim:
          continue

        descs = ent.get("descriptions", {})
        biyo = (
            (descs.get("tr") or {}).get("value")
            or (descs.get("en") or {}).get("value")
            or ""
        ).strip()

        claims = ent.get("claims", {})

        dogum = ""
        p569 = claims.get("P569") or []
        if p569:
          zaman = (
              ((p569[0].get("mainsnak") or {}).get("datavalue") or {})
              .get("value", {})
              .get("time")
          )
          dogum = _yil_ayikla(zaman)

        olum = ""
        p570 = claims.get("P570") or []
        if p570:
          zaman = (
              ((p570[0].get("mainsnak") or {}).get("datavalue") or {})
              .get("value", {})
              .get("time")
          )
          olum = _yil_ayikla(zaman)

        gorsel = ""
        p18 = claims.get("P18") or []
        if p18:
          dosya_adi = (
              ((p18[0].get("mainsnak") or {}).get("datavalue") or {}).get(
                  "value"
              )
          )
          gorsel = _commons_gorsel_url(dosya_adi)

        uri = f"http://www.wikidata.org/entity/{qid}"

        cursor.execute(
            """
            INSERT OR IGNORE INTO sanatcilar
              (isim, dogum_yili, olum_yili, biyografi, gorsel_url, portre_url, wikidata_uri, oncelik)
            VALUES (?, ?, ?, ?, ?, ?, ?, 100)
            """,
            (isim, dogum, olum, biyo, gorsel, gorsel, uri),
        )
        if cursor.rowcount > 0:
          eklenen += 1

      baglanti.commit()
      print(f"İlerleme: {eklenen}/{hedef_sayi} yeni sanatçı eklendi...")
  finally:
    baglanti.close()

  print(f"İşlem tamamlandı. Yeni eklenen sanatçı sayısı: {eklenen}")
  return eklenen


if __name__ == "__main__":
  wikidatadan_sanatci_aktar(hedef_sayi=1000)