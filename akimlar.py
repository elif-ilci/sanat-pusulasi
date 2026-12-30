import base64
import html
import json
import os
import streamlit as st
import streamlit.components.v1 as components

KLASOR = os.path.dirname(os.path.abspath(__file__))
ARKA_PLAN_DOSYASI = "akı.png"


def resim_b64(dosya_adi):
  if not dosya_adi:
    return ""
  adaylar = [
      os.path.join(KLASOR, "assets", dosya_adi),
      os.path.join(KLASOR, dosya_adi),
  ]
  for yol in adaylar:
    if os.path.exists(yol):
      with open(yol, "rb") as f:
        return base64.b64encode(f.read()).decode()
  return ""


def _gecici_gorsel_b64(
    baslik: str, alt_etiket: str, ikon: str, renk_idx: int
) -> str:
  paletler = [
      ("#2e221b", "#171210", "#e2b884", "#b88752"),
      ("#242933", "#13161c", "#d8c3a5", "#7f92a8"),
      ("#311f24", "#181013", "#e6b89c", "#a86b63"),
      ("#1f2e28", "#111815", "#cde0c8", "#6f9682"),
      ("#2b2333", "#15111a", "#dec8eb", "#8e73a6"),
      ("#33291b", "#19140e", "#ebd09c", "#b58d48"),
  ]
  bg1, bg2, vurgu, cerceve = paletler[renk_idx % len(paletler)]
  guvenli_baslik = html.escape(baslik[:24])
  guvenli_alt = html.escape(alt_etiket[:28])
  guvenli_ikon = html.escape(ikon)

  svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="600" height="360" viewBox="0 0 600 360">
    <defs>
      <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="{bg1}"/>
        <stop offset="100%" stop-color="{bg2}"/>
      </linearGradient>
    </defs>
    <rect width="600" height="360" fill="url(#g)"/>
    <rect x="16" y="16" width="568" height="328" rx="14" fill="none" stroke="{cerceve}" stroke-opacity="0.45" stroke-width="2"/>
    <circle cx="300" cy="132" r="54" fill="{bg2}" fill-opacity="0.72" stroke="{vurgu}" stroke-opacity="0.55" stroke-width="2"/>
    <text x="300" y="150" text-anchor="middle" font-size="48" font-family="Apple Color Emoji, Segoe UI Emoji, sans-serif">{guvenli_ikon}</text>
    <text x="300" y="232" text-anchor="middle" fill="{vurgu}" font-size="30" font-weight="600" font-family="Georgia, serif">{guvenli_baslik}</text>
    <text x="300" y="268" text-anchor="middle" fill="#dfd0ba" fill-opacity="0.82" font-size="18" font-style="italic" font-family="Georgia, serif">{guvenli_alt}</text>
  </svg>"""
  return base64.b64encode(svg.encode("utf-8")).decode("utf-8")


def _gorsel_etiketi(
    dosya_adi, ikon="🏛️", stil="", gecici_baslik="", gecici_alt="", renk_idx=0
):
  b64 = resim_b64(dosya_adi)
  if b64:
    uzanti = os.path.splitext(dosya_adi)[1].lower()
    if uzanti == ".png":
      mime = "image/png"
    elif uzanti == ".webp":
      mime = "image/webp"
    else:
      mime = "image/jpeg"
    return (
        f'<img src="data:{mime};base64,{b64}"'
        f' alt="{html.escape(gecici_baslik)}" style="width:100%; height:100%;'
        f' max-width:100%; max-height:100%; object-fit:cover; display:block; {stil}">'
    )

  svg_b64 = _gecici_gorsel_b64(gecici_baslik, gecici_alt, ikon, renk_idx)
  return (
      f'<img src="data:image/svg+xml;base64,{svg_b64}"'
      f' alt="{html.escape(gecici_baslik)}" style="width:100%; height:100%;'
      f' max-width:100%; max-height:100%; object-fit:cover; display:block; {stil}">'
  )


AKIMLAR = [
    {
        "id": 0,
        "ad": "Rönesans",
        "donem": "14. – 16. Yüzyıl",
        "merkez": "İtalya (Floransa & Roma)",
        "dosya": "ronesans.jpg",
        "ikon": "🏛️",
        "ozet": (
            "Sanatın yeniden doğuşu olarak kabul edilen bu dönem, insanı ve"
            " doğayı merkeze alır."
        ),
        "detay": (
            "Antik Yunan ve Roma estetiğinin yeniden keşfiyle doğrusal"
            " perspektif, insan anatomisi, oran-orantı ve ışık-gölge dengesi"
            " sanatta bilimsel bir titizlikle uygulanmıştır. Leonardo da"
            " Vinci, Michelangelo ve Botticelli bu dönemin başlıca"
            " ustalarıdır."
        ),
    },
    {
        "id": 1,
        "ad": "Barok",
        "donem": "17. – 18. Yüzyıl Başları",
        "merkez": "İtalya & Avrupa",
        "dosya": "barok.jpg",
        "ikon": "🕯️",
        "ozet": (
            "Yoğun duyguların, hareketin ve dramatik ışık-gölge oyunlarının"
            " ön planda olduğu dönemdir."
        ),
        "detay": (
            "Tiyatral sahneleme, dinamik kompozisyonlar, zengin dokular ve"
            " keskin chiaroscuro (ışık-karanlık) kontrastıyla izleyiciyi"
            " doğrudan duygu dünyasına çeker. Caravaggio, Rembrandt ve"
            " Vermeer akımın önde gelen isimlerindendir."
        ),
    },
    {
        "id": 2,
        "ad": "Empresyonizm",
        "donem": "19. Yüzyıl Sonları",
        "merkez": "Fransa (Paris)",
        "dosya": "empresyonizm.jpg",
        "ikon": "🪷",
        "ozet": (
            "Işık ve anlık izlenimleri yansıtan, doğayı farklı bir bakışla"
            " ele alan akımdır."
        ),
        "detay": (
            "Kapalı atölyeler yerine açık havada çalışmayı öne çıkaran"
            " sanatçılar, doğal ışığın ve atmosferin nesneler üzerindeki"
            " anlık değişimini görünür ve canlı fırça darbeleriyle"
            " yakalamıştır. Claude Monet, Renoir ve Degas öne çıkar."
        ),
    },
    {
        "id": 3,
        "ad": "Sürrealizm",
        "donem": "1920'ler – 1950'ler",
        "merkez": "Paris & Avrupa",
        "dosya": "sürrealizm.webp",
        "ikon": "⏳",
        "ozet": (
            "Bilinçaltını ve düşleri konu alan, gerçeküstü bir sanat"
            " anlayışıdır."
        ),
        "detay": (
            "Mantığın, gündelik alışkanlıkların ve katı gerçekliğin"
            " sınırlarını aşarak rüyaların, çağrışımların ve bilinçdışının"
            " imgelerini görünür kılar. Salvador Dalí, René Magritte ve Frida"
            " Kahlo bu yaklaşımın en bilinen temsilcilerindendir."
        ),
    },
    {
        "id": 4,
        "ad": "Soyut Sanat",
        "donem": "20. Yüzyıl Başları",
        "merkez": "Avrupa & Amerika",
        "dosya": "soyutSanat.jpg",
        "ikon": "🔷",
        "ozet": (
            "Gerçek nesneleri doğrudan taklit etmeyen, duyguları ve fikirleri"
            " biçimlerle ifade eden akımdır."
        ),
        "detay": (
            "Biçim, çizgi, renk ve geometrik düzenlemeleri doğadaki bir"
            " karşılığa bağlı kalmadan bağımsız anlatım araçları olarak"
            " kullanır. Wassily Kandinsky, Piet Mondrian ve Kazimir Malevich"
            " soyut dilin gelişiminde belirleyici rol oynamıştır."
        ),
    },
    {
        "id": 5,
        "ad": "Modernizm",
        "donem": "19. Yüzyıl Sonu – 20. Yüzyıl Ortası",
        "merkez": "Avrupa & Kuzey Amerika",
        "dosya": "modernizmm.webp",
        "ikon": "🎭",
        "ozet": (
            "Geleneksel kuralları sorgulayan, deneysel biçim ve anlatım"
            " arayışındaki yenilikçi dönemdir."
        ),
        "detay": (
            "Akademik kalıpların ve birebir taklitçi gerçekçiliğin ötesine"
            " geçerek malzeme, yüzey ve biçimle deneyler yapmayı öne çıkarır."
            " Pablo Picasso, Henri Matisse ve Gustav Klimt modern dönüşümün"
            " simgelerindendir."
        ),
    },
    {
        "id": 6,
        "ad": "Natürmort",
        "donem": "16. Yüzyıldan Günümüze",
        "merkez": "Hollanda & Avrupa",
        "dosya": "naturmort.jpg",
        "ikon": "🍇",
        "ozet": (
            "Cansız ve gündelik nesnelerin kompozisyon ve ışıkla resmedildiği"
            " sanat türüdür."
        ),
        "detay": (
            "Meyveler, çiçekler, cam-seramik eşyalar, kitaplar ve mutfak"
            " nesnelerinin doku, form ve ışık ilişkisiyle incelenmesine"
            " dayanır. Hem teknik gözlem gücü hem de simgesel alt metinler"
            " barındırır."
        ),
    },
    {
        "id": 7,
        "ad": "Realizm",
        "donem": "19. Yüzyıl Ortaları",
        "merkez": "Fransa",
        "dosya": "realizm.jpg",
        "ikon": "🌾",
        "ozet": (
            "Günlük yaşamı ve toplumsal gerçekliği olduğu gibi, sade bir dille"
            " anlatan akımdır."
        ),
        "detay": (
            "Romantizmin abartılı kahramanlık ve düşselliğine karşı sıradan"
            " insanların emeğini, kır yaşamını ve kent gerçeklerini"
            " süslemeden ve idealize etmeden betimler. Gustave Courbet ve"
            " Jean-François Millet öncüleridir."
        ),
    },
    {
        "id": 8,
        "ad": "Antik Sanat",
        "donem": "MÖ 3000 – MS 4. Yüzyıl",
        "merkez": "Akdeniz, Mezopotamya & Mısır",
        "dosya": "antikSanat.jpg",
        "ikon": "🏺",
        "ozet": (
            "Eski uygarlıkların mitoloji, inanç ve ideal insan oranlarına"
            " dayanan temel sanat geleneğidir."
        ),
        "detay": (
            "Mısır kabartmalarındaki katı kuralcı anlatımdan Antik Yunan"
            " heykellerindeki idealize edilmiş anatomi ve dengeye, Roma"
            " mimarisindeki kemer ve kubbe mühendisliğine uzanan geniş bir"
            " mirası kapsar."
        ),
    },
    {
        "id": 9,
        "ad": "Bizans Sanatı",
        "donem": "4. – 15. Yüzyıl",
        "merkez": "Konstantinopolis & Doğu Akdeniz",
        "dosya": "bizansSanatı.jpg",
        "ikon": "✨",
        "ozet": (
            "Altın yaldızlı mozaikleri ve ikonalarıyla ruhani ve kutsal bir"
            " atmosfer kuran dönemdir."
        ),
        "detay": (
            "Fiziksel mekan derinliğinden çok ilahi ve sembolik anlamı"
            " önceleyen düzlemsel figürler, altın zeminler ve renk"
            " yoğunluğu öne çıkar. Kilise mimarisi ve mozaik işçiliği bu"
            " dönemin en belirgin özelliklerindendir."
        ),
    },
    {
        "id": 10,
        "ad": "Romanesk",
        "donem": "10. – 12. Yüzyıl",
        "merkez": "Batı Avrupa",
        "dosya": "romanesk.jpg",
        "ikon": "🏰",
        "ozet": (
            "Kalın duvarları, yuvarlak kemerleri ve sade-sembolik taş"
            " oymalarıyla tanınan ortaçağ üslubudur."
        ),
        "detay": (
            "Manastır ve hac kiliselerinin yaygınlaştığı bu dönemde ağır taş"
            " yapılar, dar pencereler ve dini sahneleri öğretici bir dille"
            " aktaran duvar resimleri ile portal heykelleri öne çıkar."
        ),
    },
    {
        "id": 11,
        "ad": "Gotik",
        "donem": "12. – 16. Yüzyıl",
        "merkez": "Fransa & Avrupa",
        "dosya": "gotik.jpg",
        "ikon": "⛪",
        "ozet": (
            "Yükselen sivri kemerleri, uçan payandaları ve renkli"
            " vitraylarıyla göğe yönelen üsluptur."
        ),
        "detay": (
            "Katedral mimarisinde taş yükünün payandalara aktarılması"
            " sayesinde geniş vitray pencereler açılmış, iç mekanlara kutsal"
            " bir ışık girmiştir. Heykelde ise figürler zamanla daha zarif ve"
            " insani bir duruş kazanmıştır."
        ),
    },
    {
        "id": 12,
        "ad": "Maniyerizm",
        "donem": "1520 – 1600",
        "merkez": "İtalya (Floransa & Roma)",
        "dosya": "maniyerizm.jpg",
        "ikon": "🌀",
        "ozet": (
            "Yüksek Rönesans'ın dengeli kurallarını zorlayan, zarif ama"
            " gerilimli ve yapay bir üsluptur."
        ),
        "detay": (
            "Uzatılmış insan bedenleri, karmaşık burgu (serpentinata)"
            " duruşları, alışılmadık renk uyumları ve dengesiz mekan"
            " kurgularıyla dikkat çeker. Pontormo, Parmigianino ve Bronzino"
            " önemli temsilcilerindendir."
        ),
    },
    {
        "id": 13,
        "ad": "Rokoko",
        "donem": "18. Yüzyıl",
        "merkez": "Fransa (Paris)",
        "dosya": "rokoko.webp",
        "ikon": "🎀",
        "ozet": (
            "Pastel tonların, kıvrımlı süslemelerin, zarafetin ve neşeli"
            " saray yaşamının öne çıktığı akımdır."
        ),
        "detay": (
            "Barok'un ağır ve görkemli ciddiyetine karşılık daha samimi,"
            " süslü ve oyunbaz bir estetik sunar. İç mekan bezemeleri,"
            " porselenler ve romantik-eğlenceli sahneler akımın karakterini"
            " belirler. Watteau, Boucher ve Fragonard öne çıkar."
        ),
    },
    {
        "id": 14,
        "ad": "Neoklasisizm",
        "donem": "18. Yüzyıl Ortası – 19. Yüzyıl Başları",
        "merkez": "Fransa, İtalya & Avrupa",
        "dosya": "neoklasisizm.jpg",
        "ikon": "🏛️",
        "ozet": (
            "Akıl, düzen, ölçülülük ve Antik Yunan-Roma idealini yeniden"
            " canlandıran akımdır."
        ),
        "detay": (
            "Rokoko'nun süslü aşırılıklarına tepki olarak net çizgiler, sade"
            " kompozisyonlar, erdem, yurttaşlık bilinci ve tarihsel/mitolojik"
            " temalar ön plana çıkar. Jacques-Louis David ve Antonio Canova"
            " başlıca sanatçılarıdır."
        ),
    },
    {
        "id": 15,
        "ad": "Romantizm",
        "donem": "18. Yüzyıl Sonu – 19. Yüzyıl Ortası",
        "merkez": "Avrupa",
        "dosya": "romantizm.jpg",
        "ikon": "🌪️",
        "ozet": (
            "Duyguyu, tutkuyu, bireysel hayal gücünü ve doğanın yüceliğini"
            " aklın önüne koyan akımdır."
        ),
        "detay": (
            "Fırtınalı manzaralar, tarihsel dramlar, egzotik düşler ve"
            " insanın doğa karşısındaki küçüklüğü coşkulu fırça kullanımıyla"
            " işlenir. Eugène Delacroix, Théodore Géricault, Caspar David"
            " Friedrich ve Turner öne çıkar."
        ),
    },
    {
        "id": 16,
        "ad": "Post-Empresyonizm",
        "donem": "1880'ler – 1905",
        "merkez": "Fransa",
        "dosya": "postEmpresyonizm.jpg",
        "ikon": "🌻",
        "ozet": (
            "Empresyonizmin ışık ve renk kazanımlarını alıp yapı, duygu ve"
            " simgeyle derinleştiren akımdır."
        ),
        "detay": (
            "Anlık izlenimlerin ötesine geçerek biçimsel sağlamlık, yoğun"
            " içsel duygu veya renk-doku düzeni arar. Vincent van Gogh, Paul"
            " Cézanne, Paul Gauguin ve Georges Seurat bu dönemin kurucu"
            " isimlerindendir."
        ),
    },
    {
        "id": 17,
        "ad": "Noktacılık (Puantilizm)",
        "donem": "1880'ler Sonu",
        "merkez": "Fransa",
        "dosya": "noktacılık.jpg",
        "ikon": "🔴",
        "ozet": (
            "Saf renk noktalarının yan yana dizilerek gözde karışmasını"
            " sağlayan bilimsel renk tekniğidir."
        ),
        "detay": (
            "Pallette renk karıştırmak yerine küçük, düzenli renk benekleri"
            " uygulanır; izleyici eserden belirli bir mesafede durduğunda"
            " renkler optik olarak birleşir. Georges Seurat ve Paul Signac"
            " akımın öncüleridir."
        ),
    },
    {
        "id": 18,
        "ad": "Sembolizm",
        "donem": "19. Yüzyıl Sonları",
        "merkez": "Fransa, Belçika & Rusya",
        "dosya": "sembolizm.webp",
        "ikon": "🌙",
        "ozet": (
            "Görünür dünyanın ardındaki gizemli anlamları, mitleri ve ruh"
            " hallerini simgelerle anlatan akımdır."
        ),
        "detay": (
            "Nesnel gerçekçilikten uzaklaşarak düşsel, mistik, melankolik"
            " veya düşündürücü imgelerle iç dünyayı çağrıştırır. Gustave"
            " Moreau, Odilon Redon ve Edvard Munch sembolist duyarlılıkla"
            " ilişkilendirilir."
        ),
    },
    {
        "id": 19,
        "ad": "Art Nouveau",
        "donem": "1890 – 1910",
        "merkez": "Avrupa",
        "dosya": "artNouveau.jpg",
        "ikon": "🌿",
        "ozet": (
            "Doğa kaynaklı kıvrımlı ve bitkisel hatları mimari, afiş,"
            " mobilya ve takıda birleştiren üsluptur."
        ),
        "detay": (
            "Sanat ve zanaat arasındaki ayrımı yumuşatarak asimetrik eğriler,"
            " sarmaşık formları ve dekoratif zarafet sunar. Alphonse Mucha,"
            " Antoni Gaudí ve Victor Horta bu üslubun en tanınmış"
            " yaratıcılarındandır."
        ),
    },
    {
        "id": 20,
        "ad": "Fovizm",
        "donem": "1904 – 1908",
        "merkez": "Fransa (Paris)",
        "dosya": "fovizm.jpg",
        "ikon": "🔥",
        "ozet": (
            "Doğal renkleri hiçe sayan, çiğ ve yoğun renklerle güçlü bir"
            " enerji yaratan akımdır."
        ),
        "detay": (
            "Kısa ömürlü ama etkisi büyük olan bu akımda renkler"
            " betimleyici olmaktan çıkarak doğrudan duygusal ve yapısal güç"
            " kazanır. Henri Matisse ve André Derain başlıca"
            " temsilcileridir."
        ),
    },
    {
        "id": 21,
        "ad": "Ekspresyonizm (Dışavurumculuk)",
        "donem": "20. Yüzyıl Başları",
        "merkez": "Almanya & Avusturya",
        "dosya": "ekspresyonizm.jpg",
        "ikon": "⚡",
        "ozet": (
            "Sanatçının içsel kaygı, öfke ve duygularını çarpıtılmış biçimler"
            " ve sert renklerle dışa vuran akımdır."
        ),
        "detay": (
            "Dış dünyayı olduğu gibi yansıtmak yerine iç dünyadaki gerilimi"
            " öne çıkarır; keskin konturlar, bozulmuş perspektif ve yoğun"
            " fırça izleri kullanılır. Edvard Munch, Egon Schiele ve Die"
            " Brücke grubu öne çıkar."
        ),
    },
    {
        "id": 22,
        "ad": "Kübizm",
        "donem": "1907 – 1914",
        "merkez": "Fransa (Paris)",
        "dosya": "kubizm.jpg",
        "ikon": "🧊",
        "ozet": (
            "Nesneleri geometrik düzlemlere bölen ve aynı anda birden fazla"
            " açıdan gösteren devrimci akımdır."
        ),
        "detay": (
            "Tek noktalı Rönesans perspektifini kırarak konuyu parçalar"
            " halinde ve farklı bakış noktalarından bir arada sunar;"
            " Analitik ve Sentetik Kübizm aşamalarından geçer. Pablo Picasso"
            " ve Georges Braque öncüleridir."
        ),
    },
    {
        "id": 23,
        "ad": "Fütürizm (Gelecekçilik)",
        "donem": "1909 – 1920'ler",
        "merkez": "İtalya",
        "dosya": "futurizm.webp",
        "ikon": "🚀",
        "ozet": (
            "Hızı, makineleşmeyi, modern kenti ve dinamizmi yücelten avangard"
            " akımdır."
        ),
        "detay": (
            "Geçmişin durağan geleneklerine karşı çıkarak hareketi, enerji"
            " çizgilerini, tekrarlanan biçimleri ve modern teknolojinin"
            " ritmini görselleştirir. Umberto Boccioni ve Giacomo Balla önemli"
            " isimlerindendir."
        ),
    },
    {
        "id": 24,
        "ad": "Dadaizm",
        "donem": "1916 – 1923",
        "merkez": "Zürih, Berlin, Paris & New York",
        "dosya": "dadaizm.webp",
        "ikon": "🎲",
        "ozet": (
            "Savaşın yıkımına tepki olarak yerleşik sanat kurallarını ve"
            " mantığı sorgulayan anti-sanat akımıdır."
        ),
        "detay": (
            "Tesadüfü, alayı, kolajı ve hazır nesneyi (ready-made) sanat"
            " alanına taşıyarak 'sanat nedir?' sorusunu kökten tartışmaya"
            " açar. Marcel Duchamp, Tristan Tzara ve Hannah Höch öne çıkan"
            " isimlerdendir."
        ),
    },
    {
        "id": 25,
        "ad": "Konstrüktivizm",
        "donem": "1913 – 1930'lar",
        "merkez": "Rusya",
        "dosya": "konstruktivizm.jpg",
        "ikon": "📐",
        "ozet": (
            "Sanatı endüstriyel üretim, mühendislik, geometri ve toplumsal"
            " işlevle buluşturan akımdır."
        ),
        "detay": (
            "Süslemeci veya saf estetik kaygılar yerine metal, cam, ahşap ve"
            " tipografi gibi malzemelerle yapısal düzen ve işlevsellik"
            " arar. Vladimir Tatlin ve Aleksandr Rodçenko akımın önde gelen"
            " temsilcileridir."
        ),
    },
    {
        "id": 26,
        "ad": "De Stijl (Neoplastisizm)",
        "donem": "1917 – 1931",
        "merkez": "Hollanda",
        "dosya": "de-stijl.jpg",
        "ikon": "🟥",
        "ozet": (
            "Yatay-dikey çizgiler ve ana renklere dayanan evrensel, sade ve"
            " geometrik denge arayışıdır."
        ),
        "detay": (
            "Karmaşık biçimlerden arınarak saf yatay ve dikey hatlar ile"
            " kırmızı, sarı, mavi ve nötr tonların uyumunu esas alır;"
            " resimden mimariye ve tasarıma uzanır. Piet Mondrian ve Theo van"
            " Doesburg öncüleridir."
        ),
    },
    {
        "id": 27,
        "ad": "Bauhaus",
        "donem": "1919 – 1933",
        "merkez": "Almanya (Weimar, Dessau, Berlin)",
        "dosya": "bauhaus.webp",
        "ikon": "🏗️",
        "ozet": (
            "Mimari, tasarım ve zanaatı bir araya getiren, 'biçim işlevi"
            " izler' ilkesiyle tanınan akımdır."
        ),
        "detay": (
            "Günlük kullanım nesneleri, mobilya, grafik tasarım ve mimaride"
            " sadelik, işlevsellik ve seri üretime uygunluk hedefler. Walter"
            " Gropius, Paul Klee ve Wassily Kandinsky okulun öne çıkan"
            " isimlerindendir."
        ),
    },
    {
        "id": 28,
        "ad": "Soyut Ekspresyonizm",
        "donem": "1940'lar – 1950'ler",
        "merkez": "ABD (New York)",
        "dosya": "soyut-ekspresyonizm.jpg",
        "ikon": "🖌️",
        "ozet": (
            "Büyük tuvallerde jest, hareket ve geniş renk alanlarıyla yoğun"
            " içsel ifadeyi öne çıkaran akımdır."
        ),
        "detay": (
            "Aksiyon resmi (action painting) ve renk alanı resmi (color"
            " field) olarak iki ana damarda gelişir; fırça hareketinin"
            " kendisi veya geniş renk yüzeyleri doğrudan duygusal deneyim"
            " sunar. Jackson Pollock ve Mark Rothko öne çıkar."
        ),
    },
    {
        "id": 29,
        "ad": "Pop Art",
        "donem": "1950'ler Sonu – 1960'lar",
        "merkez": "İngiltere & ABD",
        "dosya": "pop-art.jpg",
        "ikon": "🥫",
        "ozet": (
            "Reklam, çizgi roman, televizyon ve tüketim kültürü imgelerini"
            " yüksek sanat alanına taşıyan akımdır."
        ),
        "detay": (
            "Popüler kültürün tanıdık nesnelerini, seri üretim mantığını ve"
            " parlak grafik dilini ironik veya doğrudan bir biçimde yeniden"
            " çerçeveler. Andy Warhol ve Roy Lichtenstein akımın en bilinen"
            " sanatçılarıdır."
        ),
    },
    {
        "id": 30,
        "ad": "Op Art (Optik Sanat)",
        "donem": "1960'lar",
        "merkez": "Avrupa & Amerika",
        "dosya": "opArt.jpg",
        "ikon": "👁️",
        "ozet": (
            "Geometrik desenler ve kontrastlarla gözde hareket, titreşim ve"
            " derinlik illüzyonu yaratan akımdır."
        ),
        "detay": (
            "Fiziksel olarak hareketsiz olan çizgi, ızgara ve renk"
            " kontrastları sayesinde izleyicinin algısında devinim ve optik"
            " yanılsama üretir. Victor Vasarely ve Bridget Riley başlıca"
            " temsilcilerindendir."
        ),
    },
    {
        "id": 31,
        "ad": "Minimalizm",
        "donem": "1960'lar",
        "merkez": "ABD",
        "dosya": "Minimalizm.jpg",
        "ikon": "⬜",
        "ozet": (
            "Fazlalıklardan arınmış, yalın geometrik formlar, tekrar ve mekan"
            " ilişkisine odaklanan akımdır."
        ),
        "detay": (
            "Duygusal anlatım veya süsleme yerine temel prizmalar, küpler,"
            " endüstriyel malzemeler ve nesnenin izleyiciyle kurduğu"
            " fiziksel mekan ilişkisini merkeze alır. Donald Judd ve Dan"
            " Flavin öne çıkar."
        ),
    },
    {
        "id": 32,
        "ad": "Kavramsal Sanat",
        "donem": "1960'lar Sonu – 1970'ler",
        "merkez": "Uluslararası",
        "dosya": "kavramsalSanat.jpg",
        "ikon": "💡",
        "ozet": (
            "Fiziksel sanat nesnesinden ziyade eserin ardındaki fikri,"
            " düşünceyi ve süreci esas alan akımdır."
        ),
        "detay": (
            "Metin, diyagram, fotoğraf, belge veya talimat aracılığıyla"
            " düşüncenin kendisinin sanat eseri olabileceğini savunur;"
            " geleneksel el ustalığından çok kavramsal çerçeveyi öne"
            " çıkarır. Joseph Kosuth ve Marcel Broodthaers öne çıkar."
        ),
    },
    {
        "id": 33,
        "ad": "Postmodernizm",
        "donem": "1970'ler Sonu – Günümüz",
        "merkez": "Uluslararası",
        "dosya": "postmodernizm.jpg",
        "ikon": "🧩",
        "ozet": (
            "Farklı dönem ve üslupları özgürce harmanlayan, alıntı, ironi ve"
            " çoğulculuğu öne çıkaran yaklaşımdır."
        ),
        "detay": (
            "Modernizmin tekil ve evrensel ilerleme anlatısına mesafeli"
            " yaklaşır; popüler kültür ile tarihsel biçimleri yan yana"
            " getirir, izleyiciye çok katmanlı okumalar sunar."
        ),
    },
    {
        "id": 34,
        "ad": "Dijital ve Yeni Medya Sanatı",
        "donem": "20. Yüzyıl Sonu – Günümüz",
        "merkez": "Uluslararası & Çevrimiçi",
        "dosya": "dijiatal.jpg",
        "ikon": "🖥️",
        "ozet": (
            "Kod, piksel, 3B modelleme, etkileşim ve yapay araçlarla üretilen"
            " çağdaş sanat alanıdır."
        ),
        "detay": (
            "Dijital illüstrasyon, generatif sanat, animasyon, projeksiyon"
            " haritalama ve etkileşimli ekran/mekan uygulamalarıyla"
            " izleyiciyi yeni görsel ve duyusal deneyimlerle buluşturur."
        ),
    },
]
AKIM_LISTESI = AKIMLAR


def render_akimlar():
  kullanici = html.escape(st.session_state.get("kullanici", "Elif"))
  akimlar = AKIMLAR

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

  akimlar_js = json.dumps(akimlar, ensure_ascii=False)
  gorseller_js = json.dumps(
      [
          _gorsel_etiketi(
              a["dosya"],
              a["ikon"],
              "",
              a["ad"],
              a["donem"],
              a["id"],
          )
          for a in akimlar
      ],
      ensure_ascii=False,
  )

  kartlar_html = ""
  for a in akimlar:
    img_etiket = _gorsel_etiketi(
        a["dosya"],
        a["ikon"],
        "",
        a["ad"],
        a["donem"],
        a["id"],
    )
    kartlar_html += f"""
        <div class="akim-kart" data-ad="{html.escape(a['ad'].lower())}" data-ozet="{html.escape(a['ozet'].lower())}" data-detay="{html.escape(a['detay'].lower())}">
            <div class="akim-gorsel">
                {img_etiket}
            </div>
            <div class="akim-govde">
                <div class="akim-ad">{html.escape(a['ad'])}</div>
                <div class="akim-ozet">{html.escape(a['ozet'])}</div>
                <button class="detay-btn" onclick="detayAc({a['id']})">Detayları Gör  →</button>
            </div>
        </div>
        """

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
        "radial-gradient(ellipse at 24% 16%, rgba(214,160,110,.22) 0%,"
        " transparent 48%), radial-gradient(ellipse at 78% 22%,"
        " rgba(196,144,92,.14) 0%, transparent 52%), linear-gradient(155deg,"
        " #2d231f 0%, #1c171a 52%, #131015 100%)"
    )

  html_icerik = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,500&display=swap" rel="stylesheet">
<style>
- {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    background: {arka_plan_css};
    font-family: 'Cormorant Garamond', Georgia, serif;
    color: #f0dfc8;
    min-height: 100vh;
    width: 100%;
    display: flex;
    overflow-x: hidden;
    position: relative;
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
    padding: 18px 28px 28px 28px;
    width: calc(100% - 260px);
    min-height: 100vh;
}}

/* Üst Başlık, Arama ve Profil */
.ust-satir {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 18px;
    margin-bottom: 18px;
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
}}

/* Akım Kartları Grid */
.akim-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
}}
.akim-kart {{
    background: rgba(18, 14, 17, 0.88);
    border: 1px solid rgba(217, 176, 136, 0.34);
    border-radius: 15px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
    box-shadow: 0 10px 24px rgba(0,0,0,0.48);
}}
.akim-kart:hover {{
    transform: translateY(-3px);
    border-color: #ecd0ab;
    box-shadow: 0 14px 28px rgba(0,0,0,0.62);
}}
.akim-gorsel {{
    width: 100%;
    height: 152px;
    overflow: hidden;
    border-bottom: 1px solid rgba(217, 176, 136, 0.24);
    position: relative;
}}
.akim-govde {{
    padding: 12px 14px 15px 14px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    flex: 1;
}}
.akim-ad {{
    font-size: 21px;
    font-weight: 600;
    color: #f3e2cc;
    margin-bottom: 6px;
    line-height: 1.15;
}}
.akim-ozet {{
    font-size: 13.8px;
    line-height: 1.38;
    color: #dfd0ba;
    margin-bottom: 13px;
}}
.detay-btn {{
    background: linear-gradient(90deg, #b5844c 0%, #dec094 50%, #b5844c 100%);
    color: #1c1517;
    border: 1px solid rgba(240, 213, 176, 0.55);
    border-radius: 999px;
    padding: 6px 18px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 14.5px;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 4px 12px rgba(0,0,0,0.35);
    transition: transform 0.18s ease;
}}
.detay-btn:hover {{
    transform: scale(1.03);
}}

/* Detay Modal — o anki kaydırma hizasına konumlanır */
.modal-arka {{
    display: none;
    position: absolute;
    left: 260px;
    right: 0;
    top: 0;
    min-height: 520px;
    background: rgba(10, 8, 10, 0.68);
    z-index: 999;
    align-items: flex-start;
    justify-content: center;
    padding: 28px 20px;
}}
.modal-arka.acik {{
    display: flex;
}}
.modal-kutu {{
    max-width: 560px;
    width: 100%;
    background: rgba(20, 15, 18, 0.98);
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
    width: 100%;
    height: 220px;
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(232, 201, 163, 0.3);
    margin-bottom: 14px;
}}
.modal-baslik {{
    font-size: 30px;
    color: #f3e2cc;
    font-weight: 600;
    text-align: center;
}}
.modal-meta {{
    font-size: 14.5px;
    color: #d6b287;
    text-align: center;
    margin: 4px 0 12px 0;
}}
.modal-detay {{
    font-size: 16px;
    line-height: 1.55;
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
            <div class="menu-item aktif" onclick="sayfayaGit('akimlar')"><span class="menu-ikon">🏛️</span><span>Sanat Akımları</span></div>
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
            <div class="baslik-grup">
                <svg width="44" height="44" viewBox="0 0 24 24" fill="#d9b088">
                    <path d="M12 2L2 7v2h20V7L12 2zm-7 9v7H3v2h18v-2h-2v-7h-2v7h-3v-7h-2v7H9v-7H7v7H5v-7z"/>
                </svg>
                <div>
                    <div class="sayfa-baslik">Sanat Akımları</div>
                    <div class="sayfa-alt">Sanat tarihinin en etkileyici akımlarını keşfet!</div>
                </div>
            </div>
            <div class="ust-sag">
                <div class="arama-kutu">
                    <span style="color:#d9b088; font-size:15px;">🔍</span>
                    <input id="akimArama" type="text" placeholder="Sanat akımı ara..." oninput="filtrele()">
                </div>
                <div class="profil-rozet" title="{kullanici}">👤</div>
            </div>
        </div>

        <div class="akim-grid" id="akimGrid">
            {kartlar_html}
        </div>
    </div>

    <div class="modal-arka" id="detayModal" onclick="modalKapatArka(event)">
        <div class="modal-kutu">
            <button class="modal-kapat" onclick="modalKapat()">✕</button>
            <div class="modal-gorsel" id="modalGorsel"></div>
            <div class="modal-baslik" id="modalBaslik"></div>
            <div class="modal-meta" id="modalMeta"></div>
            <div class="modal-detay" id="modalDetay"></div>
        </div>
    </div>

<script>
const akimVerileri = {akimlar_js};
const akimGorselleri = {gorseller_js};

function sayfayaGit(hedef) {{
    const btn = window.parent.document.querySelector(".st-key-gecis_" + hedef + " button");
    if (btn) btn.click();
}}

function filtrele() {{
    const q = document.getElementById("akimArama").value.toLocaleLowerCase("tr").trim();
    const kartlar = document.querySelectorAll(".akim-kart");
    kartlar.forEach(kart => {{
        const ad = (kart.getAttribute("data-ad") || "").toLocaleLowerCase("tr");
        const ozet = (kart.getAttribute("data-ozet") || "").toLocaleLowerCase("tr");
        const detay = (kart.getAttribute("data-detay") || "").toLocaleLowerCase("tr");
        const aramaUygun = !q || ad.includes(q) || ozet.includes(q) || detay.includes(q);
        kart.style.display = aramaUygun ? "flex" : "none";
    }});
}}

function aktifScrollKonumu() {{
    let y = window.scrollY || window.pageYOffset || 0;
    try {{
        if (window.parent) {{
            const pY = window.parent.scrollY || window.parent.pageYOffset || 0;
            const mainEl = window.parent.document.querySelector('[data-testid="stAppViewContainer"]');
            const mY = mainEl ? (mainEl.scrollTop || 0) : 0;
            if (window.frameElement) {{
                const rect = window.frameElement.getBoundingClientRect();
                const iframeTopInDoc = rect.top + Math.max(pY, mY);
                const visibleTop = Math.max(pY, mY) - iframeTopInDoc;
                if (visibleTop > y) y = visibleTop;
            }} else {{
                y = Math.max(y, pY, mY);
            }}
        }}
    }} catch (e) {{}}
    return Math.max(0, y);
}}

function detayAc(id) {{
    const item = akimVerileri.find(x => x.id === id);
    if (!item) return;
    document.getElementById("modalGorsel").innerHTML = akimGorselleri[id] || "";
    document.getElementById("modalBaslik").textContent = item.ad;
    document.getElementById("modalMeta").textContent = item.donem + "  •  " + item.merkez;
    document.getElementById("modalDetay").textContent = item.detay;

    const modal = document.getElementById("detayModal");
    modal.style.top = aktifScrollKonumu() + "px";
    modal.classList.add("acik");
}}

function modalKapat() {{
    document.getElementById("detayModal").classList.remove("acik");
}}

function modalKapatArka(e) {{
    if (e.target.id === "detayModal") {{
        modalKapat();
    }}
}}
</script>
</body>
</html>
"""

  components.html(html_icerik, height=3150, scrolling=False)