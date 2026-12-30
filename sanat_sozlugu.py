import base64
import html
import json
import os
import streamlit as st
import streamlit.components.v1 as components

KLASOR = os.path.dirname(os.path.abspath(__file__))

# İstersen bu dosya adını assets klasöründeki istediğin görselle değiştirebilirsin
ARKA_PLAN_DOSYASI = "söz.png"


def _dosya_b64_ve_mime(dosya_adi):
  if not dosya_adi:
    return "", ""
  cache = st.session_state.setdefault("_sozluk_b64_cache", {})
  if dosya_adi in cache:
    return cache[dosya_adi]

  yol = os.path.join(KLASOR, "assets", dosya_adi)
  if not os.path.exists(yol):
    cache[dosya_adi] = ("", "")
    return "", ""

  with open(yol, "rb") as f:
    b64 = base64.b64encode(f.read()).decode()

  uzanti = os.path.splitext(dosya_adi)[1].lower()
  if uzanti == ".png":
    mime = "image/png"
  elif uzanti == ".webp":
    mime = "image/webp"
  else:
    mime = "image/jpeg"

  cache[dosya_adi] = (b64, mime)
  return b64, mime


def resim_b64(dosya_adi):
  b64, _ = _dosya_b64_ve_mime(dosya_adi)
  return b64


def _gorsel_etiketi(dosya_adi, ikon="📖", stil="", sinif="", hemen_yukle=False):
  b64, mime = _dosya_b64_ve_mime(dosya_adi)
  if not b64:
    return (
        f'<div class="{sinif}" style="{stil} display:flex; align-items:center;'
        ' justify-content:center; background:linear-gradient(145deg,'
        ' #2a211d, #161216); color:#d9b088; font-size:38px;">'
        f"{ikon}</div>"
    )
  veri_url = f"data:{mime};base64,{b64}"
  if hemen_yukle:
    return (
        f'<img class="{sinif}" src="{veri_url}" style="{stil}'
        ' object-fit:cover; display:block;">'
    )
  return (
      f'<img class="{sinif} gecikmeli-gorsel" data-src="{veri_url}"'
      f' src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"'
      f' style="{stil} object-fit:cover; display:block; background:#1c1614;">'
  )


def _sozluk_html_uret(kullanici):
  arka_b64, arka_mime = _dosya_b64_ve_mime(ARKA_PLAN_DOSYASI)
  if arka_b64:
    arka_plan_css = (
        "linear-gradient(180deg, rgba(19, 15, 16, 0.42) 0%, rgba(16, 12, 14,"
        " 0.50) 55%, rgba(13, 10, 13, 0.58) 100%),"
        f' url("data:{arka_mime};base64,{arka_b64}") center center / cover'
        " no-repeat fixed"
    )
  else:
    arka_plan_css = (
        "radial-gradient(ellipse at 50% 18%, rgba(214,160,110,.20) 0%,"
        " transparent 50%), linear-gradient(155deg, #2b211d 0%, #1a1518 55%,"
        " #120f14 100%)"
    )

  terimler = [
      # TEKNİKLER
      {
          "id": 0,
          "terim": "Chiaroscuro",
          "alt_not": "(Işık – Gölge Tekniği)",
          "kategori": "Teknikler",
          "dosya": "Chiaroscuro.jpg",
          "ikon": "🕯️",
          "ozet": (
              "Işık ve gölge arasındaki güçlü karşıtlıklarla figürlere hacim,"
              " derinlik ve dramatik vurgu kazandıran resim tekniğidir."
          ),
          "detay": (
              "İtalyanca 'chiaro' (aydınlık) ve 'oscuro' (karanlık)"
              " sözcüklerinden türeyen chiaroscuro, Rönesans ve özellikle"
              " Barok döneminde sahnedeki odak noktalarını belirginleştirmek ve"
              " üç boyutluluk hissini güçlendirmek için ustalıkla kullanılmıştır."
          ),
      },
      {
          "id": 1,
          "terim": "Sfumato",
          "alt_not": "(Rönesans Resim Tekniği)",
          "kategori": "Teknikler",
          "dosya": "Sfumato.jpg",
          "ikon": "🌫️",
          "ozet": (
              "Renkler ve tonlar arasındaki sınırları keskin çizgiler yerine"
              " duman gibi yumuşak geçişlerle kaynaştıran tekniktir."
          ),
          "detay": (
              "Leonardo da Vinci ile özdeşleşen sfumato tekniğinde ince sır"
              " tabakaları üst üste uygulanarak konturlar eritilir; böylece"
              " ifadelerde gizem, doğallık ve atmosferik derinlik elde edilir."
          ),
      },
      {
          "id": 2,
          "terim": "Fırça Ritmi ve Doku",
          "alt_not": "(Uygulama ve Yüzey Dokusu)",
          "kategori": "Teknikler",
          "dosya": "Fırca.jpg",
          "ikon": "🖌️",
          "ozet": (
              "Fırça darbelerinin yönü, kalınlığı ve tekrarıyla yüzeyde"
              " hareket ve dokusal yoğunluk oluşturan uygulama biçimidir."
          ),
          "detay": (
              "Fırça vuruşlarının ritmi ve boya katmanlarının dokusu,"
              " sanatçının el izini ve enerjisini görünür kılarak eser"
              " yüzeyine canlılık ve derinlik kazandırır."
          ),
      },
      {
          "id": 3,
          "terim": "Fresk",
          "alt_not": "(Islak Sıva Üzerine Boyama)",
          "kategori": "Teknikler",
          "dosya": "fresk.jpg",
          "ikon": "🏛️",
          "ozet": (
              "Henüz kurumamış kireç sıva üzerine suyla inceltilmiş"
              " pigmentlerin uygulanmasıyla yapılan duvar resmi tekniğidir."
          ),
          "detay": (
              "Boya sıva kururken kimyasal bir bağ kurarak duvarın parçası"
              " haline gelir; bu sayede son derece kalıcı ve mat bir yüzey"
              " elde edilir. Sanatçı çalışmayı sıva kurumadan tamamlamak"
              " zorundadır."
          ),
      },
      {
          "id": 4,
          "terim": "İmpasto",
          "alt_not": "(Kalın Boya Katmanı Tekniği)",
          "kategori": "Teknikler",
          "dosya": "impasto.jpg",
          "ikon": "🧁",
          "ozet": (
              "Boyanın fırça veya spatulayla yüzeye kalın katmanlar halinde"
              " sürülerek kabartılı bir doku oluşturması tekniğidir."
          ),
          "detay": (
              "Kalın boya tabakaları yüzeydeki ışığı kırarak eser üzerinde"
              " fiziksel bir kabartı ve güçlü bir dokunsal etki yaratır."
          ),
      },
      {
          "id": 5,
          "terim": "Sır Tekniği (Glazing)",
          "alt_not": "(Şeffaf Boya Katmanlama)",
          "kategori": "Teknikler",
          "dosya": "Glazing.jpg",
          "ikon": "💎",
          "ozet": (
              "Kurumuş boya katmanının üzerine ince ve saydam renk"
              " tabakaları sürülerek ışığın derinlik kazanması yöntemidir."
          ),
          "detay": (
              "Saydam katmanlar alt tonların görünmesini sağlarken ışığın"
              " boya içinde süzülüp yansımasıyla parlak ve canlı renk"
              " geçişleri üretir."
          ),
      },
      {
          "id": 6,
          "terim": "Tenebrizm",
          "alt_not": "(Dramatik Işık Karşıtlığı)",
          "kategori": "Teknikler",
          "dosya": "tez-tenebrizm.jpg",
          "ikon": "🔦",
          "ozet": (
              "Sahnenin büyük bölümünü karanlıkta bırakıp seçili figürlere"
              " güçlü tek bir ışık kaynağı yöneltme tekniğidir."
          ),
          "detay": (
              "Chiaroscuro'nun daha keskin ve tiyatral bir yorumudur; karanlık"
              " fon ile aydınlatılan figür arasındaki sert kontrast sahneye"
              " yoğun bir dramatik gerilim katar."
          ),
      },
      {
          "id": 7,
          "terim": "Gravür",
          "alt_not": "(Oyma Baskı Tekniği)",
          "kategori": "Teknikler",
          "dosya": "gravur.webp",
          "ikon": "🖨️",
          "ozet": (
              "Metal, ahşap veya taş yüzeyin oyulmasıyla hazırlanan kalıptan"
              " kağıda çoğaltılabilir baskı alma tekniğidir."
          ),
          "detay": (
              "Kazınmış çizgiler mürekkebi tutarken yüksek veya düz kalan"
              " alanlar baskıda farklı ton değerleri oluşturur; ince çizgi"
              " işçiliği gravürün temel karakteridir."
          ),
      },
      {
          "id": 8,
          "terim": "Kolaj",
          "alt_not": "(Parça Yapıştırma Tekniği)",
          "kategori": "Teknikler",
          "dosya": "kolaj.jpg",
          "ikon": "✂️",
          "ozet": (
              "Kağıt, gazete, kumaş veya farklı malzemelerin kesilip"
              " birleştirilerek yeni bir görsel bütün oluşturulmasıdır."
          ),
          "detay": (
              "Farklı doku ve kaynaklardan gelen parçaların yan yana"
              " getirilmesiyle hem biçimsel zıtlıklar hem de yeni çağrışım"
              " katmanları ortaya çıkar."
          ),
      },
      {
          "id": 9,
          "terim": "Mozaik",
          "alt_not": "(Küçük Parçalarla Bezeme)",
          "kategori": "Teknikler",
          "dosya": "mozaik.jpg",
          "ikon": "🧩",
          "ozet": (
              "Renkli taş, cam, seramik veya mermer parçalarının bir desen"
              " oluşturacak biçimde yan yana dizilmesi tekniğidir."
          ),
          "detay": (
              "Küçük parçaların (tessera) eğimli veya farklı açılı"
              " yerleşimi, ışığın yüzeyden farklı yönlerde yansımasını"
              " sağlayarak canlı bir parıltı kazandırır."
          ),
      },
      # TERİMLER
      {
          "id": 10,
          "terim": "Kompozisyon",
          "alt_not": "(Görsel Düzenleme)",
          "kategori": "Terimler",
          "dosya": "kompozisyon.jpg",
          "ikon": "📐",
          "ozet": (
              "Çizgi, renk, form, ışık ve boşluk gibi görsel unsurların eser"
              " içinde dengeli ve anlamlı biçimde yerleştirilmesidir."
          ),
          "detay": (
              "Başarılı bir kompozisyon, izleyicinin gözünü eser üzerinde"
              " yönlendirir, odak noktasını güçlendirir ve denge, ritim ya da"
              " gerilim yoluyla eserin duygusal etkisini pekiştirir."
          ),
      },
      {
          "id": 11,
          "terim": "Perspektif",
          "alt_not": "(Derinlik ve Uzam Kavramı)",
          "kategori": "Terimler",
          "dosya": "perspektif.jpg",
          "ikon": "📏",
          "ozet": (
              "Üç boyutlu mekanın ve derinliğin iki boyutlu yüzeyde"
              " gerçekçi biçimde algılanmasını sağlayan görsel kurgu"
              " kavramıdır."
          ),
          "detay": (
              "Uzaklaşan nesnelerin küçülmesi ve paralel çizgilerin ufuk"
              " çizgisindeki kaçış noktalarında birleşmesiyle izleyiciye"
              " mesafe ve mekan derinliği hissi verir."
          ),
      },
      {
          "id": 12,
          "terim": "İkonografi",
          "alt_not": "(Simge ve Anlam Bilimi)",
          "kategori": "Terimler",
          "dosya": "İkonografi.jpg",
          "ikon": "🕊️",
          "ozet": (
              "Sanat eserlerindeki figür, nesne ve sahnelerin taşıdığı"
              " simgesel, mitolojik ve kültürel anlamları inceleyen"
              " kavramdır."
          ),
          "detay": (
              "Bir eserde yer alan çiçek, hayvan, renk veya el hareketi gibi"
              " öğelerin hangi hikâyeyi, erdemi ya da inancı temsil ettiğini"
              " çözümlemeye yardımcı olur."
          ),
      },
      {
          "id": 13,
          "terim": "Kontrast",
          "alt_not": "(Zıtlık ve Görsel Vurgu)",
          "kategori": "Terimler",
          "dosya": "Kontrast.jpg",
          "ikon": "🌓",
          "ozet": (
              "Açık-koyu, sıcak-soğuk, büyük-küçük veya mat-parlak gibi"
              " karşıt unsurların yan yana getirilerek vurgu yaratılmasıdır."
          ),
          "detay": (
              "Karşıtlık kullanımı izleyicinin dikkatini eserin kilit"
              " noktasına toplar, biçimleri birbirinden ayırır ve görsel"
              " gerilim ile canlılık üretir."
          ),
      },
      {
          "id": 14,
          "terim": "Odak Noktası",
          "alt_not": "(Dikkat Merkezi)",
          "kategori": "Terimler",
          "dosya": "odakNoktası.jpg",
          "ikon": "🎯",
          "ozet": (
              "İzleyicinin bakışının eserde ilk yöneldiği ve en güçlü"
              " görsel ağırlığın toplandığı ana bölgedir."
          ),
          "detay": (
              "Işık, renk yoğunluğu, keskin detay veya çizgilerin kesişimi"
              " aracılığıyla oluşturulur; eserin anlatım merkezini netleştirir."
          ),
      },
      {
          "id": 15,
          "terim": "Palet",
          "alt_not": "(Renk Seçkisi ve Düzeni)",
          "kategori": "Terimler",
          "dosya": "palet.jpg",
          "ikon": "🌈",
          "ozet": (
              "Bir eserde veya sanatçının üretiminde tercih edilen renklerin"
              " genel seçkisini ve ton uyumunu ifade eden kavramdır."
          ),
          "detay": (
              "Sıcak, soğuk, pastel, monokrom veya canlı bir palet seçimi,"
              " eserin atmosferini, duygusal sıcaklığını ve görsel"
              " bütünlüğünü doğrudan belirler."
          ),
      },
      {
          "id": 16,
          "terim": "Alegori",
          "alt_not": "(Simgeci Anlatım)",
          "kategori": "Terimler",
          "dosya": "Alegori.jpg",
          "ikon": "🎭",
          "ozet": (
              "Soyut kavramların, erdemlerin veya tarihsel fikirlerin somut"
              " figürler ve sahneler aracılığıyla simgesel anlatımıdır."
          ),
          "detay": (
              "Adalet, zaman, savaş veya bilgelik gibi soyut düşünceler"
              " izleyicinin okuyabileceği sembolik karakter ve nesnelerle"
              " görünür kılınır."
          ),
      },
      {
          "id": 17,
          "terim": "Rölyef (Kabartma)",
          "alt_not": "(Yüzeyden Yükselen Form)",
          "kategori": "Terimler",
          "dosya": "Rolyef.jpg",
          "ikon": "🗿",
          "ozet": (
              "Figür ve bezemelerin düz bir arka plan yüzeyinden dışa doğru"
              " kabartılarak işlendiği üç boyutlu plastik anlatım biçimidir."
          ),
          "detay": (
              "Yüksek, alçak veya batık kabartma türleriyle mimari cephelerde"
              " ve panolarda ışık-gölge yardımıyla derinlik etkisi sağlar."
          ),
      },
      # MALZEMELER
      {
          "id": 18,
          "terim": "Tuval ve Boya Katmanı",
          "alt_not": "(Yüzey ve Boya Malzemesi)",
          "kategori": "Malzemeler",
          "dosya": "TuvalveBoyaKatmanı.jpg",
          "ikon": "🎨",
          "ozet": (
              "Astarlanmış bez yüzey ve pigmentlerin bağlayıcı ortamlarla"
              " birleşerek kalıcı bir resim dokusu oluşturmasıdır."
          ),
          "detay": (
              "Malzeme seçimi, yüzey gerginliği ve boya katmanlarının"
              " yoğunluğu; eserin dokusunu, ışık yansımalarını ve zamana"
              " karşı dayanıklılığını doğrudan etkileyen temel unsurlardır."
          ),
      },
      {
          "id": 19,
          "terim": "Pigment",
          "alt_not": "(Renk Veren Toz Madde)",
          "kategori": "Malzemeler",
          "dosya": "Pigment.jpg",
          "ikon": "🧪",
          "ozet": (
              "Mineral, bitkisel, hayvansal veya sentetik kaynaklı; boyalara"
              " rengini veren çözünmeyen ince toz malzemedir."
          ),
          "detay": (
              "Pigmentler tek başına kullanılmayıp yağ, su, yumurta veya"
              " akrilik gibi bağlayıcılarla karıştırılarak boya haline"
              " getirilir; ışığı soğurma ve yansıtma biçimi tonun karakterini"
              " belirler."
          ),
      },
      {
          "id": 20,
          "terim": "Astar (Gesso)",
          "alt_not": "(Yüzey Hazırlık Malzemesi)",
          "kategori": "Malzemeler",
          "dosya": "Astar.jpg",
          "ikon": "🪵",
          "ozet": (
              "Tuval, ahşap veya panel yüzeyini boyaya hazırlamak ve"
              " emiciliğini dengelemek için sürülen kaplama malzemesidir."
          ),
          "detay": (
              "Düzgün veya dokulu bir zemin oluşturarak boyanın yüzeye"
              " tutunmasını kolaylaştırır ve pigmentlerin alt katmanlara"
              " emilip matlaşmasını önler."
          ),
      },
      {
          "id": 21,
          "terim": "Vernik",
          "alt_not": "(Koruyucu Son Kat Malzemesi)",
          "kategori": "Malzemeler",
          "dosya": "vernik.jpg",
          "ikon": "✨",
          "ozet": (
              "Tamamen kuruyan eserin üzerine toz, nem ve dış etkenlere"
              " karşı koruyucu tabaka olarak sürülen saydam malzemedir."
          ),
          "detay": (
              "Eseri dış ortamdan korumanın yanı sıra mat, saten ya da"
              " parlak bitiş sağlayarak renklerin derinliğini ve doygunluğunu"
              " ortaya çıkarır."
          ),
      },
      {
          "id": 22,
          "terim": "Şövale",
          "alt_not": "(Çalışma Sehpası)",
          "kategori": "Malzemeler",
          "dosya": "sovele.jpg",
          "ikon": "🖼️",
          "ozet": (
              "Tuval, panel veya çizim yüzeyini çalışırken dik ya da eğimli"
              " konumda tutmaya yarayan ahşap veya metal destektir."
          ),
          "detay": (
              "Sanatçının esere mesafeli ve dengeli bir açıyla bakmasını"
              " sağlayarak perspektif ve oran kontrolünü kolaylaştırır."
          ),
      },
      {
          "id": 23,
          "terim": "Tempera",
          "alt_not": "(Su Bazlı Bağlayıcılı Boya)",
          "kategori": "Malzemeler",
          "dosya": "tempera.jpg",
          "ikon": "🥚",
          "ozet": (
              "Pigmentlerin yumurta sarısı, kazein veya bitki zamkı gibi"
              " bağlayıcılarla karıştırılmasıyla elde edilen boya türüdür."
          ),
          "detay": (
              "Hızlı kuruyan, kadifemsi ve dayanıklı bir yüzey sunar; ince ve"
              " katmanlı fırça dokunuşlarıyla ayrıntılı çalışmalara elverişlidir."
          ),
      },
      {
          "id": 24,
          "terim": "Guaj",
          "alt_not": "(Opak Su Bazlı Boya)",
          "kategori": "Malzemeler",
          "dosya": "guaj.jpg",
          "ikon": "🖌️",
          "ozet": (
              "Suluboyaya benzer şekilde suyla inceltilen ancak içindeki"
              " dolgu maddeleri sayesinde mat ve örtücü etki veren boyadır."
          ),
          "detay": (
              "Alt katmanı kapatabilme özelliği ve kadifemsi mat bitişi"
              " sayesinde illüstrasyon, eskiz ve taslak çalışmalarda sıkça"
              " tercih edilir."
          ),
      },
      {
          "id": 25,
          "terim": "Vitray",
          "alt_not": "(Renkli Cam Malzemesi)",
          "kategori": "Malzemeler",
          "dosya": "vitray.jpg",
          "ikon": "🪟",
          "ozet": (
              "Farklı renklerdeki cam parçalarının kurşun veya metal"
              " şeritlerle birleştirilerek ışık geçiren panolara"
              " dönüştürülmesidir."
          ),
          "detay": (
              "Doğal ışığın içinden süzülmesiyle mekanda renkli ışık"
              " oyunları yaratır; özellikle mimari pencerelerde ve dekoratif"
              " yüzeylerde kullanılır."
          ),
      },
  ]

  kart_gorsel_stil = "width:100%; height:100%; border-radius:11px;"

  zengin_terimler = []
  for idx, t in enumerate(terimler):
    zengin_terimler.append({
        **t,
        "kart_img": _gorsel_etiketi(
            t["dosya"], t["ikon"], kart_gorsel_stil, hemen_yukle=(idx < 2)
        ),
    })

  terimler_js = json.dumps(zengin_terimler, ensure_ascii=False)

  return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,500&display=swap" rel="stylesheet">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    background: {arka_plan_css};
    font-family: 'Cormorant Garamond', Georgia, serif;
    color: #f0dfc8;
    min-height: 100vh;
    width: 100%;
    display: flex;
    overflow-x: hidden;
}}

/* Sol Sabit Menü (diğer sayfalarla birebir aynı ölçü ve sıra) */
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
}}

/* Üst Pusula ve Başlık */
.ust-blok {{
    width: 100%;
    max-width: 820px;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    margin-top: 2px;
}}
.pusula-satir {{
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 14px;
    margin-bottom: 2px;
}}
.pusula-cizgi {{
    flex: 1;
    max-width: 280px;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(217,176,136,0.55), transparent);
}}
.sayfa-baslik {{
    font-size: 56px;
    color: #f3e2cc;
    font-weight: 600;
    line-height: 1.04;
    letter-spacing: 0.3px;
    text-shadow: 0 4px 18px rgba(0,0,0,0.65);
}}
.sayfa-alt {{
    font-style: italic;
    font-size: 20px;
    color: #e6c9a5;
    margin-top: 6px;
    text-shadow: 0 2px 10px rgba(0,0,0,0.7);
}}
.alt-cizgi {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    width: 310px;
    max-width: 100%;
    margin: 8px 0 18px 0;
    color: #d9b088;
    font-size: 12px;
}}
.alt-cizgi span {{
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(217,176,136,0.55), transparent);
}}

/* Arama Çubuğu */
.arama-sarici {{
    width: 100%;
    max-width: 780px;
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 18px;
}}
.arama-kutu {{
    flex: 1;
    display: flex;
    align-items: center;
    background: rgba(18, 14, 16, 0.80);
    border: 1px solid rgba(217, 176, 136, 0.45);
    border-radius: 999px;
    padding: 9px 20px;
    box-shadow: 0 8px 22px rgba(0,0,0,0.45);
}}
.arama-kutu input {{
    background: transparent;
    border: none;
    color: #f0dfc8;
    font-size: 17px;
    width: 100%;
    outline: none;
    font-family: 'Cormorant Garamond', Georgia, serif;
    margin-left: 11px;
}}
.arama-kutu input::placeholder {{
    color: #a88f72;
}}
.arama-ok-btn {{
    width: 42px;
    height: 42px;
    border-radius: 50%;
    border: 1px solid rgba(240, 213, 176, 0.65);
    background: linear-gradient(180deg, #e2be8d 0%, #c4975e 100%);
    color: #1a1315;
    font-size: 19px;
    font-weight: 600;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 6px 16px rgba(0,0,0,0.5);
    flex-shrink: 0;
}}

/* Kategori Filtre Butonları */
.filtre-satir {{
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 12px;
    margin-bottom: 22px;
    max-width: 780px;
}}
.filtre-btn {{
    background: rgba(18, 14, 16, 0.82);
    border: 1px solid rgba(217, 176, 136, 0.36);
    color: #e2c5a3;
    padding: 7px 24px;
    border-radius: 999px;
    font-size: 16.5px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    cursor: pointer;
    transition: all 0.22s ease;
    box-shadow: 0 4px 12px rgba(0,0,0,0.35);
}}
.filtre-btn:hover, .filtre-btn.aktif {{
    background: linear-gradient(180deg, #e2be8d 0%, #c4975e 100%);
    color: #1a1315;
    border-color: #f0d5b0;
    font-weight: 600;
}}

/* Sözlük Kartları Listesi */
.sozluk-liste {{
    width: 100%;
    max-width: 780px;
    display: flex;
    flex-direction: column;
    gap: 16px;
}}
.sozluk-kart {{
    background: rgba(18, 14, 16, 0.82);
    border: 1.5px solid rgba(217, 176, 136, 0.42);
    border-radius: 18px;
    padding: 16px 20px;
    display: grid;
    grid-template-columns: 205px 1fr;
    gap: 22px;
    align-items: center;
    box-shadow: 0 14px 32px rgba(0,0,0,0.58);
    transition: border-color 0.22s ease, transform 0.22s ease;
}}
.sozluk-kart:hover {{
    border-color: #ecd0ab;
    transform: translateY(-2px);
}}
.kart-gorsel-kutu {{
    width: 205px;
    height: 152px;
    border-radius: 12px;
    border: 2px solid #b88746;
    overflow: hidden;
    box-shadow: 0 6px 16px rgba(0,0,0,0.55);
}}
.kart-icerik {{
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 152px;
}}
.kart-baslik {{
    font-size: 31px;
    color: #f5e6d2;
    font-weight: 600;
    line-height: 1.1;
}}
.kart-alt-not {{
    font-style: italic;
    font-size: 16.5px;
    color: #d6b287;
    margin-top: 2px;
}}
.kart-ayrac {{
    display: flex;
    align-items: center;
    gap: 8px;
    width: 260px;
    max-width: 100%;
    margin: 7px 0 9px 0;
    color: #d9b088;
    font-size: 11px;
}}
.kart-ayrac span {{
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(217,176,136,0.5), transparent);
}}
.kart-ozet {{
    font-size: 16.5px;
    line-height: 1.38;
    color: #ebd9c0;
}}
.kart-alt-aksiyon {{
    display: flex;
    justify-content: flex-end;
    margin-top: 10px;
}}
.daha-fazla-btn {{
    background: rgba(20, 15, 18, 0.85);
    border: 1px solid rgba(217, 176, 136, 0.45);
    color: #ecd0ab;
    border-radius: 999px;
    padding: 6px 18px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 15px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    transition: all 0.2s ease;
}}
.daha-fazla-btn:hover {{
    background: linear-gradient(180deg, #e2be8d 0%, #c4975e 100%);
    color: #1a1315;
    font-weight: 600;
}}

.bos-sonuc {{
    background: rgba(18, 14, 16, 0.82);
    border: 1px dashed rgba(217, 176, 136, 0.4);
    border-radius: 16px;
    padding: 36px 24px;
    text-align: center;
    font-size: 19px;
    font-style: italic;
    color: #dfc2a0;
}}

/* Detay Modal */
.modal-arka {{
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(10, 8, 10, 0.80);
    z-index: 999;
    align-items: flex-start;
    justify-content: center;
    padding: 20px 20px 20px 280px;
    overflow-y: auto;
}}
.modal-arka.acik {{
    display: flex;
}}
.modal-kutu {{
    max-width: 540px;
    width: 100%;
    background: rgba(20, 15, 18, 0.97);
    border: 1.5px solid #c99d66;
    outline: 1px solid rgba(232, 201, 163, 0.25);
    outline-offset: -6px;
    border-radius: 18px;
    padding: 20px 22px;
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
#modalGorsel img, #modalGorsel > div {{
    width: 100% !important;
    height: 220px !important;
    border-radius: 11px !important;
}}
.modal-kategori {{
    text-align: center;
    font-size: 13px;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: #cfa982;
    margin-top: 10px;
}}
.modal-baslik {{
    font-size: 30px;
    color: #f3e2cc;
    font-weight: 600;
    text-align: center;
    line-height: 1.15;
}}
.modal-alt {{
    font-style: italic;
    font-size: 16.5px;
    color: #d6b287;
    text-align: center;
    margin-bottom: 10px;
}}
.modal-metin {{
    font-size: 15.5px;
    line-height: 1.52;
    color: #e8d6be;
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
            <div class="menu-item" onclick="sayfayaGit('favorilerim')"><span class="menu-ikon">⭐</span><span>Favorilerim</span></div>
            <div class="menu-item" onclick="sayfayaGit('yarisma')"><span class="menu-ikon">🏆</span><span>Bilgi Yarışması</span></div>
            <div class="menu-item aktif" onclick="sayfayaGit('sozluk')"><span class="menu-ikon">📖</span><span>Sanat Sözlüğü</span></div>
            <div class="menu-item" onclick="sayfayaGit('muzeler')"><span class="menu-ikon">🏛️</span><span>Müzeler</span></div>
            <div class="menu-item" onclick="sayfayaGit('ayarlar')"><span class="menu-ikon">⚙️</span><span>Ayarlar</span></div>
        </div>
        <div class="menu-alt-not">
            Sanat, keşfetmekle başlar...<br><strong>Hoş geldin, {kullanici}</strong>
        </div>
    </aside>

    <div class="ana-icerik" title="{kullanici}">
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
            <div class="sayfa-baslik">Sanat Sözlüğü</div>
            <div class="sayfa-alt">Sanat dünyasına dair kavramları keşfedin.</div>
            <div class="alt-cizgi"><span></span>✦<span></span></div>
        </div>

        <div class="arama-sarici">
            <div class="arama-kutu">
                <span style="color:#d9b088; font-size:16px;">🔍</span>
                <input id="sozlukArama" type="text" placeholder="Aradığınız sanat terimini yazın..." oninput="filtrele()">
            </div>
            <button class="arama-ok-btn" onclick="filtrele()" title="Ara">→</button>
        </div>

        <div class="filtre-satir">
            <button class="filtre-btn aktif" onclick="kategoriSec('Tümü', this)">Tümü</button>
            <button class="filtre-btn" onclick="kategoriSec('Teknikler', this)">Teknikler</button>
            <button class="filtre-btn" onclick="kategoriSec('Terimler', this)">Terimler</button>
            <button class="filtre-btn" onclick="kategoriSec('Malzemeler', this)">Malzemeler</button>
        </div>

        <div class="sozluk-liste" id="sozlukListe"></div>
    </div>

    <div class="modal-arka" id="detayModal" onclick="modalKapatArka(event)">
        <div class="modal-kutu">
            <button class="modal-kapat" onclick="modalKapat()">✕</button>
            <div id="modalGorsel"></div>
            <div class="modal-kategori" id="modalKategori"></div>
            <div class="modal-baslik" id="modalBaslik"></div>
            <div class="modal-alt" id="modalAlt"></div>
            <div class="modal-metin" id="modalMetin"></div>
        </div>
    </div>

<script>
const sozlukVerileri = {terimler_js};
let aktifKategori = "Tümü";
let gorselGozlemci = null;

function sayfayaGit(hedef) {{
    const btn = window.parent.document.querySelector(".st-key-gecis_" + hedef + " button");
    if (btn) btn.click();
}}

function kategoriSec(kategori, btn) {{
    aktifKategori = kategori;
    document.querySelectorAll(".filtre-btn").forEach(b => b.classList.remove("aktif"));
    btn.classList.add("aktif");
    filtrele();
}}

function gorselleriBagla() {{
    const imgs = document.querySelectorAll("img.gecikmeli-gorsel[data-src]");
    if (gorselGozlemci) gorselGozlemci.disconnect();

    if ("IntersectionObserver" in window) {{
        gorselGozlemci = new IntersectionObserver((entries) => {{
            entries.forEach(entry => {{
                if (entry.isIntersecting) {{
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.removeAttribute("data-src");
                    img.classList.remove("gecikmeli-gorsel");
                    gorselGozlemci.unobserve(img);
                }}
            }});
        }}, {{ rootMargin: "200px 0px" }});

        imgs.forEach(img => gorselGozlemci.observe(img));
    }} else {{
        imgs.forEach(img => {{
            img.src = img.dataset.src;
            img.removeAttribute("data-src");
        }});
    }}
}}

function filtrele() {{
    const q = document.getElementById("sozlukArama").value.toLowerCase().trim();
    const liste = sozlukVerileri.filter(item => {{
        const katUygun = (aktifKategori === "Tümü") || (item.kategori === aktifKategori);
        const aramaUygun = !q || item.terim.toLowerCase().includes(q);
        return katUygun && aramaUygun;
    }});

    const kapsayici = document.getElementById("sozlukListe");
    if (liste.length === 0) {{
        kapsayici.innerHTML = `<div class="bos-sonuc">Aradığınız kritere uygun sanat kavramı bulunamadı.</div>`;
        return;
    }}

    kapsayici.innerHTML = liste.map(item => `
        <div class="sozluk-kart">
            <div class="kart-gorsel-kutu">
                ${{item.kart_img}}
            </div>
            <div class="kart-icerik">
                <div>
                    <div class="kart-baslik">${{item.terim}}</div>
                    <div class="kart-alt-not">${{item.alt_not}}</div>
                    <div class="kart-ayrac"><span></span>✦<span></span></div>
                    <div class="kart-ozet">${{item.ozet}}</div>
                </div>
                <div class="kart-alt-aksiyon">
                    <button class="daha-fazla-btn" onclick="detayAc(${{item.id}})">Daha Fazla Oku  →</button>
                </div>
            </div>
        </div>
    `).join("");

    gorselleriBagla();
}}

function modalOrtala() {{
    const modal = document.getElementById("detayModal");
    const kutu = modal ? modal.querySelector(".modal-kutu") : null;
    if (!modal || !kutu) return;

    let gorunenUst = 0;
    let gorunenYukseklik = window.innerHeight || document.documentElement.clientHeight || 800;

    try {{
        const p = window.parent;
        const iframe = Array.from(p.document.querySelectorAll("iframe")).find(f => f.contentWindow === window)
            || p.document.querySelector('iframe[srcdoc]');

        if (iframe) {{
            const rect = iframe.getBoundingClientRect();
            const pYukseklik = p.innerHeight || p.document.documentElement.clientHeight || gorunenYukseklik;
            const gorunenTop = Math.max(0, -rect.top);
            const gorunenBottom = Math.min(rect.height, pYukseklik - rect.top);

            if (gorunenBottom > gorunenTop) {{
                gorunenUst = gorunenTop;
                gorunenYukseklik = gorunenBottom - gorunenTop;
            }} else {{
                gorunenUst = Math.max(0, (p.scrollY || p.pageYOffset || 0) - iframe.offsetTop);
                gorunenYukseklik = pYukseklik;
            }}
        }}
    }} catch (e) {{
        gorunenUst = window.scrollY || document.documentElement.scrollTop || 0;
    }}

    const kutuYukseklik = kutu.offsetHeight || 460;
    const ustBosluk = Math.max(16, gorunenUst + (gorunenYukseklik - kutuYukseklik) / 2);
    modal.style.paddingTop = ustBosluk + "px";
}}

function detayAc(id) {{
    const item = sozlukVerileri.find(x => x.id === id);
    if (!item) return;
    let gorselHtml = item.kart_img || "";
    const match = gorselHtml.match(/data-src="([^"]+)"/);
    if (match) {{
        gorselHtml = `<img src="${{match[1]}}" style="width:100%; height:220px; border-radius:11px; object-fit:cover; display:block;">`;
    }}
    document.getElementById("modalGorsel").innerHTML = gorselHtml;
    document.getElementById("modalKategori").textContent = item.kategori;
    document.getElementById("modalBaslik").textContent = item.terim;
    document.getElementById("modalAlt").textContent = item.alt_not;
    document.getElementById("modalMetin").textContent = item.detay;
    document.getElementById("detayModal").classList.add("acik");
    modalOrtala();
    requestAnimationFrame(modalOrtala);
}}

function modalKapat() {{
    document.getElementById("detayModal").classList.remove("acik");
}}

function modalKapatArka(e) {{
    if (e.target.id === "detayModal") modalKapat();
}}

window.addEventListener("resize", () => {{
    if (document.getElementById("detayModal").classList.contains("acik")) modalOrtala();
}});
try {{
    window.parent.addEventListener("scroll", () => {{
        if (document.getElementById("detayModal").classList.contains("acik")) modalOrtala();
    }}, {{ passive: true }});
}} catch (e) {{}}

filtrele();
</script>
</body>
</html>
"""


def render_sanat_sozlugu():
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

  kullanici = html.escape(st.session_state.get("kullanici", "Elif"))
  html_icerik = _sozluk_html_uret(kullanici)
  components.html(html_icerik, height=960, scrolling=True)