import html
import json
import os
import re
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request

from veritabani import VERITABANI_YOLU, veritabanini_olustur

SPARQL_URL = "https://query.wikidata.org/sparql"
OZET_URL = "https://tr.wikipedia.org/api/rest_v1/page/summary"
USER_AGENT = "SanatPusulasi/1.0 (ders projesi)"

HEDEF_TOPLAM = 500
HEDEF_PORTRELI_SANATCI = 1000

KATEGORILER = [
    "Antik Sanat",
    "Erken Hristiyan ve Bizans Sanatı",
    "Romanesk Sanat",
    "Gotik Sanat",
    "Rönesans",
    "Maniyerizm",
    "Barok",
    "Rokoko",
    "Neoklasisizm",
    "Romantizm",
    "Realizm",
    "Empresyonizm",
    "İzlenimcilik",
    "Post-Empresyonizm",
    "Noktacılık",
    "Sembolizm",
    "Art Nouveau",
    "Fovizm",
    "Ekspresyonizm",
    "Kübizm",
    "Fütürizm",
    "Dadaizm",
    "Sürrealizm",
    "Konstrüktivizm",
    "De Stijl",
    "Soyut Ekspresyonizm",
    "Op Art",
    "Pop Art",
    "Minimalizm",
    "Kavramsal Sanat",
    "Performans ve Enstalasyon Sanatı",
    "Postmodernizm",
    "Dijital/Yeni Medya Sanatı",
    "Modern Sanat",
]

# Kapakta / ilk sırada yer alacak en önemli ressamlar:
# (isim, dogum, olum, ulke, donem, portre_url, biyografi)
ONEMLI_RESSAMLAR = [
    (
        "Leonardo da Vinci",
        "1452",
        "1519",
        "İtalya",
        "Rönesans",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cb/Francesco_Melzi_-_Portrait_of_Leonardo.png/440px-Francesco_Melzi_-_Portrait_of_Leonardo.png",
        "Leonardo da Vinci, ressam, bilim insanı, mucit ve düşünür kimlikleriyle Yüksek Rönesans'ın en önemli ustalarındandır.",
    ),
    (
        "Vincent van Gogh",
        "1853",
        "1890",
        "Hollanda",
        "Modern Sanat",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4c/Vincent_van_Gogh_-_Self-Portrait_-_Google_Art_Project_%28454045%29.jpg/440px-Vincent_van_Gogh_-_Self-Portrait_-_Google_Art_Project_%28454045%29.jpg",
        "Vincent van Gogh, canlı renkleri ve güçlü fırça darbeleriyle modern sanatın en tanınan ressamlarındandır.",
    ),
    (
        "Claude Monet",
        "1840",
        "1926",
        "Fransa",
        "Empresyonizm",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a4/Claude_Monet_1899_Nadar_crop.jpg/440px-Claude_Monet_1899_Nadar_crop.jpg",
        "Claude Monet, Empresyonizm akımının öncüsü olarak doğadaki ışık ve renk değişimlerini resmetmiştir.",
    ),
    (
        "Pablo Picasso",
        "1881",
        "1973",
        "İspanya",
        "Modern Sanat",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/9/98/Pablo_picasso_1.jpg/440px-Pablo_picasso_1.jpg",
        "Pablo Picasso, Kübizmin kurucularından biri olarak 20. yüzyıl sanatını derinden etkilemiştir.",
    ),
    (
        "Frida Kahlo",
        "1907",
        "1954",
        "Meksika",
        "Sürrealizm",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/0/06/Frida_Kahlo%2C_by_Guillermo_Kahlo.jpg/440px-Frida_Kahlo%2C_by_Guillermo_Kahlo.jpg",
        "Frida Kahlo, sembolik otoportreleri ve güçlü renk kullanımıyla sanat tarihinin simge isimlerindendir.",
    ),
    (
        "Salvador Dalí",
        "1904",
        "1989",
        "İspanya",
        "Sürrealizm",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/2/24/Salvador_Dal%C3%AD_1939.jpg/440px-Salvador_Dal%C3%AD_1939.jpg",
        "Salvador Dalí, Sürrealizm akımının en bilinen temsilcilerinden biri olarak düşsel imgeler yaratmıştır.",
    ),
    (
        "Michelangelo",
        "1475",
        "1564",
        "İtalya",
        "Rönesans",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Miguel_%C3%81ngel_Buonarroti.jpg/440px-Miguel_%C3%81ngel_Buonarroti.jpg",
        "Michelangelo, fresk ve heykel sanatında Rönesans'ın en büyük ustalarından biridir.",
    ),
    (
        "Rembrandt",
        "1606",
        "1669",
        "Hollanda",
        "Barok",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/b/bd/Rembrandt_van_Rijn_-_Self-Portrait_-_Google_Art_Project.jpg/440px-Rembrandt_van_Rijn_-_Self-Portrait_-_Google_Art_Project.jpg",
        "Rembrandt, ışık-gölge hakimiyeti ve derinlikli portreleriyle Barok dönemin önde gelen ressamıdır.",
    ),
    (
        "Johannes Vermeer",
        "1632",
        "1675",
        "Hollanda",
        "Barok",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/4/46/Cropped_version_of_Jan_Vermeer_van_Delft_002.jpg/440px-Cropped_version_of_Jan_Vermeer_van_Delft_002.jpg",
        "Johannes Vermeer, iç mekân sahneleri ve doğal ışık kullanımındaki ustalığıyla tanınır.",
    ),
    (
        "Raffaello",
        "1483",
        "1520",
        "İtalya",
        "Rönesans",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f6/Raffaello_Sanzio.jpg/440px-Raffaello_Sanzio.jpg",
        "Raffaello, kompozisyon dengesi ve zarafetiyle Yüksek Rönesans'ın başlıca temsilcilerindendir.",
    ),
    (
        "Sandro Botticelli",
        "1445",
        "1510",
        "İtalya",
        "Rönesans",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Sandro_Botticelli_083.jpg/440px-Sandro_Botticelli_083.jpg",
        "Sandro Botticelli, mitolojik sahneleri ve lirik çizgi üslubuyla Erken Rönesans'ın önemli ressamlarındandır.",
    ),
    (
        "Caravaggio",
        "1571",
        "1610",
        "İtalya",
        "Barok",
        "https://upload.wikimedia.org/wikipedia/commons/thumb/0/02/Caravaggio_selfportrait.jpg/440px-Caravaggio_selfportrait.jpg",
        "Caravaggio, keskin ışık-gölge karşıtlıkları ve gerçekçi anlatımıyla Barok resme yön vermiştir.",
    ),
]

AKIM_SIRASI = [
    ("neo-impressionism", "Noktacılık"),
    ("neo-empresyonizm", "Noktacılık"),
    ("pointillism", "Noktacılık"),
    ("noktacılık", "Noktacılık"),
    ("post-impressionism", "Post-Empresyonizm"),
    ("post-empresyonizm", "Post-Empresyonizm"),
    ("ardıl izlenimcilik", "Post-Empresyonizm"),
    ("abstract expressionism", "Soyut Ekspresyonizm"),
    ("soyut ekspresyonizm", "Soyut Ekspresyonizm"),
    ("conceptual art", "Kavramsal Sanat"),
    ("kavramsal sanat", "Kavramsal Sanat"),
    ("performance art", "Performans ve Enstalasyon Sanatı"),
    ("installation", "Performans ve Enstalasyon Sanatı"),
    ("enstalasyon", "Performans ve Enstalasyon Sanatı"),
    ("digital art", "Dijital/Yeni Medya Sanatı"),
    ("new media", "Dijital/Yeni Medya Sanatı"),
    ("dijital", "Dijital/Yeni Medya Sanatı"),
    ("postmodernism", "Postmodernizm"),
    ("postmodernizm", "Postmodernizm"),
    ("minimalism", "Minimalizm"),
    ("minimalizm", "Minimalizm"),
    ("pop art", "Pop Art"),
    ("op art", "Op Art"),
    ("de stijl", "De Stijl"),
    ("constructivism", "Konstrüktivizm"),
    ("konstrüktivizm", "Konstrüktivizm"),
    ("dadaism", "Dadaizm"),
    ("dadaizm", "Dadaizm"),
    ("dada", "Dadaizm"),
    ("futurism", "Fütürizm"),
    ("fütürizm", "Fütürizm"),
    ("cubism", "Kübizm"),
    ("kübizm", "Kübizm"),
    ("expressionism", "Ekspresyonizm"),
    ("ekspresyonizm", "Ekspresyonizm"),
    ("dışavurumculuk", "Ekspresyonizm"),
    ("fauvism", "Fovizm"),
    ("fovizm", "Fovizm"),
    ("art nouveau", "Art Nouveau"),
    ("symbolism", "Sembolizm"),
    ("sembolizm", "Sembolizm"),
    ("realism", "Realizm"),
    ("realizm", "Realizm"),
    ("gerçekçilik", "Realizm"),
    ("romanticism", "Romantizm"),
    ("romantizm", "Romantizm"),
    ("neoclassicism", "Neoklasisizm"),
    ("neoklasisizm", "Neoklasisizm"),
    ("rococo", "Rokoko"),
    ("rokoko", "Rokoko"),
    ("mannerism", "Maniyerizm"),
    ("maniyerizm", "Maniyerizm"),
    ("gothic", "Gotik Sanat"),
    ("gotik", "Gotik Sanat"),
    ("romanesque", "Romanesk Sanat"),
    ("romanesk", "Romanesk Sanat"),
    ("byzantine", "Erken Hristiyan ve Bizans Sanatı"),
    ("bizans", "Erken Hristiyan ve Bizans Sanatı"),
    ("ancient", "Antik Sanat"),
    ("antik", "Antik Sanat"),
    ("abstract art", "Modern Sanat"),
    ("soyut sanat", "Modern Sanat"),
    ("modernism", "Modern Sanat"),
    ("modernizm", "Modern Sanat"),
    ("modern art", "Modern Sanat"),
    ("modern sanat", "Modern Sanat"),
    ("surrealism", "Sürrealizm"),
    ("sürrealizm", "Sürrealizm"),
    ("gerçeküstücülük", "Sürrealizm"),
    ("impressionism", "Empresyonizm"),
    ("empresyonizm", "Empresyonizm"),
    ("izlenimcilik", "İzlenimcilik"),
    ("baroque", "Barok"),
    ("barok", "Barok"),
    ("renaissance", "Rönesans"),
    ("rönesans", "Rönesans"),
]

AKIM_TANITIMLARI = {
    "Antik Sanat": (
        "Antik Yunan, Roma ve eski uygarlıkların mitolojik, dinsel ve kamusal değerleri yansıtan sanat anlayışıdır. "
        "Oran, simetri ve idealize edilmiş insan bedeni bu dönemin temel özelliklerindendir."
    ),
    "Erken Hristiyan ve Bizans Sanatı": (
        "Geç Antik Çağ'dan Bizans İmparatorluğu'na uzanan dönemde kutsal metinler ve dinsel simgeler merkeze alınır. "
        "Altın zeminler, ikonalar ve mozaiklerde manevi derinlik ve düzlemsel anlatım öne çıkar."
    ),
    "Romanesk Sanat": (
        "10. ve 12. yüzyıllarda Avrupa'da gelişen Romanesk sanat, kalın duvarlar, yuvarlak kemerler ve dinsel anlatılarla karakterize edilir. "
        "Kilise duvarları ve el yazmalarında öğretici ve simgesel figürler yer alır."
    ),
    "Gotik Sanat": (
        "12. yüzyıldan itibaren gelişen Gotik sanat, sivri kemerler, vitraylar ve dikey yükselen formlarla ışık ve kutsallık duygusunu güçlendirir. "
        "Resim ve heykelde figürlerin ifadesi ve doğallığı giderek artar."
    ),
    "Rönesans": (
        "14. yüzyılda İtalya'da başlayıp Avrupa'ya yayılan Rönesans, insanı, doğayı ve klasik antikiteyi merkeze alan bir sanat ve düşünce dönemidir. "
        "Perspektif, oran-orantı ve anatomi bilgisi resim sanatında derinlik ve doğallık kazandırmıştır."
    ),
    "Maniyerizm": (
        "Yüksek Rönesans'ın dengeli kurallarına tepki olarak gelişen Maniyerizm, uzatılmış oranlar, karmaşık duruşlar ve yapay zarafetle öne çıkar. "
        "Sanatçının üslup ustalığı ve dramatik gerilim bu dönemde belirginleşir."
    ),
    "Barok": (
        "17. yüzyılda ortaya çıkan Barok sanat anlayışı, güçlü ışık-gölge karşıtlıkları, hareket duygusu ve dramatik anlatımla öne çıkar. "
        "İzleyiciyi sahnenin içine çekmeyi amaçlayan görkemli ve dinamik kompozisyonlar bu dönemin temel özelliklerindendir."
    ),
    "Rokoko": (
        "18. yüzyılda ortaya çıkan Rokoko, zarif kıvrımlar, pastel tonlar, eğlenceli sahneler ve süslemeci bir hafiflikle karakterize edilir. "
        "Saray ve salon kültürünün ince zevkini yansıtan eserler bu döneme damga vurur."
    ),
    "Neoklasisizm": (
        "18. yüzyılın ikinci yarısında Rokoko'nun aşırılıklarına karşı Antik Yunan ve Roma'nın yalınlığını, ahlakını ve düzenini yeniden canlandıran akımdır. "
        "Net çizgiler, dengeli kompozisyonlar ve tarihsel/erdemli temalar öne çıkar."
    ),
    "Romantizm": (
        "Akılcılık ve katı kurallara karşı duyguyu, hayal gücünü, doğanın yüceliğini ve bireysel tutkuyu merkeze alan sanat akımıdır. "
        "Dramatik manzaralar, tarihsel olaylar ve yoğun duygusal atmosferler sıkça işlenir."
    ),
    "Realizm": (
        "19. yüzyıl ortasında idealize edilmiş veya romantik sahneler yerine gündelik yaşamı, emeği ve sıradan insanı olduğu gibi betimleyen akımdır. "
        "Toplumsal gerçekliğe doğrudan ve nesnel bir bakış sunar."
    ),
    "Empresyonizm": (
        "19. yüzyılın ikinci yarısında Fransa'da gelişen Empresyonizm, anlık ışık etkilerini ve atmosfer değişimlerini yakalamaya odaklanır. "
        "Görünür fırça darbeleri ve açık renk kullanımıyla doğadaki geçici izlenimleri tuvale aktarmayı hedefler."
    ),
    "İzlenimcilik": (
        "19. yüzyılın ikinci yarısında Fransa'da gelişen İzlenimcilik, anlık ışık etkilerini ve atmosfer değişimlerini yakalamaya odaklanır. "
        "Görünür fırça darbeleri ve açık renk kullanımıyla doğadaki geçici izlenimleri tuvale aktarmayı hedefler."
    ),
    "Post-Empresyonizm": (
        "İzlenimciliğin geçici ışık odaklı yaklaşımını sürdürürken biçime, yapıya, sembolizme ve kişisel ifadeye daha fazla ağırlık veren sanatçıların yönelimidir. "
        "Van Gogh, Cézanne ve Gauguin bu dönemin öncülerindendir."
    ),
    "Noktacılık": (
        "Saf renklerin küçük noktalar veya fırça vuruşları halinde yan yana yerleştirilip izleyicinin gözünde karışmasının sağlandığı bilimsel renk yaklaşımıdır. "
        "Georges Seurat ve Paul Signac bu tekniğin başlıca temsilcileridir."
    ),
    "Sembolizm": (
        "19. yüzyıl sonunda maddi gerçekliğin ötesindeki gizemli, düşsel, mitolojik ve ruhsal anlamları simgelerle ifade etmeyi amaçlayan akımdır. "
        "İç dünya ve düşsel atmosferler ön plandadır."
    ),
    "Art Nouveau": (
        "19. yüzyıl sonu ve 20. yüzyıl başında doğadaki organik formlardan, kıvrımlı çizgilerden ve bitkisel motiflerden ilham alan bezemeci sanat ve tasarım akımıdır. "
        "Mimari, afiş, mobilya ve resim arasında bütüncül bir estetik kurar."
    ),
    "Fovizm": (
        "20. yüzyıl başında canlı, saf ve çoğu zaman gerçekçi olmayan yoğun renklerin coşkuyla kullanıldığı, geleneksel perspektif ve tonlamayı geri planda bırakan akımdır. "
        "Henri Matisse ve André Derain öne çıkan isimlerindendir."
    ),
    "Ekspresyonizm": (
        "Dış dünyanın nesnel görünümünden çok sanatçının içsel duygularını, kaygılarını ve ruh halini abartılı renk ve biçimlerle dışavuran akımdır. "
        "Keskin çizgiler ve yoğun duygusal gerilim belirleyicidir."
    ),
    "Kübizm": (
        "Nesneleri tek bir bakış açısı yerine eşzamanlı olarak farklı açılardan geometrik düzlemlere ve parçalara bölerek betimleyen öncü akımdır. "
        "Pablo Picasso ve Georges Braque tarafından geliştirilmiştir."
    ),
    "Fütürizm": (
        "20. yüzyıl başında hızı, makineleşmeyi, teknolojiyi ve dinamizmi yücelten; hareketi ardışık biçim ve çizgilerle tuvale taşımayı hedefleyen akımdır. "
        "Modern kentin enerjisine odaklanır."
    ),
    "Dadaizm": (
        "I. Dünya Savaşı'nın yıkımına ve geleneksel sanat/mantık kalıplarına tepki olarak doğan, ironi, rastlantı ve provokasyonu öne çıkaran avangard akımdır. "
        "Sanatın tanımını ve burjuva değerlerini sorgular."
    ),
    "Sürrealizm": (
        "20. yüzyılın başlarında şekillenen Sürrealizm, bilinçdışının, rüyaların ve düşsel imgelerin mantık sınırlarının ötesinde ifade edilmesini savunur. "
        "Beklenmedik nesne birliktelikleri ve şaşırtıcı kurgularla gerçeklik algısını sorgular."
    ),
    "Konstrüktivizm": (
        "Sanatı endüstriyel üretim, yapı, geometri ve toplumsal işlevle ilişkilendiren; malzeme ve kurguya odaklanan modern akımdır. "
        "Net çizgiler ve yapısal düzen öne çıkar."
    ),
    "De Stijl": (
        "Temel renkler (kırmızı, sarı, mavi), siyah-beyaz ve yatay-dikey çizgilerden oluşan saf soyut ve evrensel bir görsel düzen arayan Hollanda merkezli akımdır. "
        "Piet Mondrian bu yaklaşımın en bilinen ismidir."
    ),
    "Soyut Ekspresyonizm": (
        "II. Dünya Savaşı sonrasında ABD'de gelişen, büyük ölçekli tuvallerde spontane hareket, jest ve yoğun duygusal enerjiyi merkeze alan soyut sanat akımıdır. "
        "Jackson Pollock ve Mark Rothko başlıca temsilcilerindendir."
    ),
    "Op Art": (
        "Geometrik desenler, renk karşıtlıkları ve matematiksel düzenler aracılığıyla gözde hareket, titreşim ve derinlik yanılsaması yaratan akımdır. "
        "Algı psikolojisine dayanır."
    ),
    "Pop Art": (
        "Reklam, çizgi roman, medya, ambalaj ve tüketim kültürünün gündelik imgelerini sanat nesnesine dönüştüren akımdır. "
        "Popüler kültür ile yüksek sanat arasındaki sınırı bulanıklaştırır."
    ),
    "Minimalizm": (
        "Fazlalıklardan arınmış yalın formlar, temel geometrik yapılar ve tekrarlayan düzenlerle nesnenin kendi fiziksel varlığına odaklanan akımdır. "
        "Sadeliği ve malzeme dürüstlüğünü öne çıkarır."
    ),
    "Kavramsal Sanat": (
        "Fiziksel nesnenin ve görsel estetiğin önünde, eserin arkasındaki fikrin, kavramın ve sürecin belirleyici olduğu sanat yaklaşımıdır. "
        "İzleyicinin zihinsel katılımını ön plana çıkarır."
    ),
    "Performans ve Enstalasyon Sanatı": (
        "Sanatçının eylemini, bedenini, zamanı veya izleyiciyi içine alan mekânsal düzenlemeleri merkeze alan çağdaş sanat biçimleridir. "
        "Mekân ve deneyim eserin kurucu unsuru haline gelir."
    ),
    "Postmodernizm": (
        "Büyük anlatıların, katı kuralların ve saflık iddiasının ötesine geçerek alıntı, parodi, çoğulculuk ve farklı üslupları bir arada kullanan yaklaşımdır. "
        "Yüksek sanat ile popüler kültür arasında serbestçe geçiş yapar."
    ),
    "Dijital/Yeni Medya Sanatı": (
        "Bilgisayar, yazılım, algoritma, sensör, video ve etkileşimli teknolojileri üretim aracı veya ortam olarak kullanan çağdaş sanat alanıdır. "
        "Dinamik ve katılımcı deneyimler üretir."
    ),
    "Modern Sanat": (
        "19. yüzyılın sonlarından 20. yüzyılın ortalarına uzanan Modern Sanat, geleneksel kalıpların dışına çıkarak yeni biçim, renk ve anlatım arayışlarını kapsar. "
        "Fovizm, Kübizm, Dışavurumculuk ve Soyut sanat gibi pek çok farklı yaklaşımı bir arada barındırır."
    ),
}

ELLE_YORUMLAR = [
    (
        "yıldızlı gece",
        "van gogh",
        "Vincent van Gogh tarafından 1889 yılında Saint-Rémy-de-Provence'da yapılan bu yağlıboya eser, hareketli gökyüzü ve belirgin fırça darbeleriyle dikkat çeker. "
        "Ön plandaki koyu servi ağacı ile arka plandaki köy ve kıvrımlı gökyüzü arasında güçlü bir görsel ritim kurulur. "
        "Eser bugün New York'taki Museum of Modern Art (MoMA) koleksiyonunda yer alır.",
    ),
    (
        "guernica",
        "picasso",
        "Pablo Picasso'nun 1937 yılında Paris'te tamamladığı bu büyük boyutlu yağlıboya tablo, İspanya İç Savaşı sırasındaki Guernica bombardımanına tepki olarak üretilmiştir. "
        "Kübizm ve dışavurumcu öğelerin birleştiği siyah-beyaz ve gri tonlardaki kompozisyon, savaşın yıkımını ve acısını simgesel figürlerle anlatır. "
        "Eser günümüzde Madrid'deki Museo Reina Sofía'da sergilenmektedir.",
    ),
    (
        "öpücük",
        "klimt",
        "Gustav Klimt tarafından 1907-1908 yıllarında Viyana'da yapılan bu eser, altın varak ve geometrik bezemelerin yoğun kullanımıyla öne çıkar. "
        "Çiçeklerle bezenmiş bir zemin üzerinde sarılan figürler, Art Nouveau estetiğinin süslemeci ve zarif dilini yansıtır. "
        "Tablo Viyana'daki Österreichische Galerie Belvedere'de bulunmaktadır.",
    ),
    (
        "imgelerin ihaneti",
        "magritte",
        "René Magritte'in 1928-1929 yıllarında yaptığı bu Sürrealist yağlıboya eserde, sade bir pipo betimlemesinin altında 'Bu bir pipo değildir' ifadesi yer alır. "
        "Sanatçı, nesnenin kendisi ile onun görsel ve metinsel temsili arasındaki ayrımı sorgulayarak izleyiciyi düşünmeye davet eder. "
        "Eser Los Angeles County Museum of Art (LACMA) koleksiyonundadır.",
    ),
    (
        "kafe terasta gece",
        "van gogh",
        "Vincent van Gogh'un 1888 yılında Arles'da yaptığı bu yağlıboya tablo, gece karanlığı ile sıcak sarı-turuncu kafe ışığının karşıtlığına dayanır. "
        "Arnavut kaldırımlı sokak, yıldızlı gökyüzü ve açık havada oturan insanlar sıcak ve soğuk tonların dengesiyle canlandırılır. "
        "Eser Hollanda'daki Kröller-Müller Müzesi'nde yer alır.",
    ),
    (
        "patates yiyenler",
        "van gogh",
        "Vincent van Gogh tarafından 1885 yılında Nuenen'de yapılan bu yağlıboya tablo, loş bir odada patates paylaşan bir köylü aileyi konu alır. "
        "Toprak tonlarının ve belirgin yüz hatlarının kullanıldığı eser, emeğin ve sade yaşamın doğrudan bir tasviridir. "
        "Tablo Amsterdam'daki Van Gogh Müzesi'nde sergilenmektedir.",
    ),
    (
        "grande jatte",
        "seurat",
        "Georges Seurat'nın 1884-1886 yılları arasında tamamladığı bu eser, küçük renk noktalarının yan yana getirilmesiyle oluşturulan noktacılık tekniğinin en bilinen örneklerindendir. "
        "Seine Nehri üzerindeki Grande Jatte Adası'nda dinlenen ve gezinen farklı kesimlerden insanlar sakin bir düzen içinde resmedilir. "
        "Eser Chicago'daki Art Institute of Chicago koleksiyonunda bulunmaktadır.",
    ),
    (
        "mona lisa",
        "leonardo",
        "Leonardo da Vinci'nin 16. yüzyılın başlarında başladığı bu portre, sfumato tekniğinin yumuşak geçişleri ve derin atmosferik perspektifiyle tanınır. "
        "Hafifçe tebessüm eden figürün sakin duruşu ve arka plandaki hayali manzara, Yüksek Rönesans portreciliğinin ölçütlerinden kabul edilir. "
        "Eser Paris'teki Louvre Müzesi'nde sergilenmektedir.",
    ),
    (
        "son akşam yemeği",
        "leonardo",
        "Leonardo da Vinci tarafından 1495-1498 yılları arasında Milano'daki Santa Maria delle Grazie manastırının yemekhanesinde yapılan bu eser, İsa'nın son yemeğini anlatır. "
        "İsa'nın 'İçinizden biri bana ihanet edecek' sözü üzerine havarilerde oluşan şaşkınlık ve hareketlilik, mimari perspektifle dengeli bir sahnede toplanır. "
        "Eser bulunduğu manastır yapısında korunmaktadır.",
    ),
    (
        "nilüferler",
        "monet",
        "Claude Monet'nin Giverny'deki bahçesinde bulunan nilüfer havuzunu konu alan bu Empresyonist çalışma, su üzerindeki ışık ve yansımalara odaklanır. "
        "Belirgin net çizgiler yerine renk lekeleri ve kırılgan yansımalar kullanılarak doğanın sürekli değişen atmosferi aktarılır. "
        "Monet bu temada çok sayıda tuval üretmiştir.",
    ),
    (
        "çığlık",
        "munch",
        "Edvard Munch'un 1893 tarihli bu eseri, kıvrımlı çizgiler ve yoğun renk bantlarıyla yoğun bir içsel kaygı ve gerilim duygusunu yansıtır. "
        "Köprü üzerinde duran figürün yüz ifadesi ile gökyüzü ve fiyordun dalgalı hatları arasında duygusal bir yankı kurulur. "
        "Eser Oslo'daki Ulusal Müze koleksiyonundadır.",
    ),
    (
        "gece devriyesi",
        "rembrandt",
        "Rembrandt'ın 1642 yılında Amsterdam için yaptığı bu büyük grup portresi, Barok dönemin dramatik ışık-gölge kullanımını ve hareketli kurgusunu sergiler. "
        "Geleneksel durağan lonca portrelerinin aksine figürler eylem halindeyken resmedilmiş ve ışığın odak noktalarıyla derinlik oluşturulmuştur. "
        "Eser Amsterdam'daki Rijksmuseum'da yer alır.",
    ),
    (
        "inci küpeli kız",
        "vermeer",
        "Johannes Vermeer tarafından yaklaşık 1665 yılında Delft'te yapılan bu tablo, koyu arka plan önünde başörtülü ve inci küpeli bir genç kızı gösterir. "
        "Yalın kompozisyon, yumuşak yan ışık ve incinin yansımasındaki ince dokunuşlar Barok portreciliğinin yalın ama etkileyici bir örneğidir. "
        "Eser Lahey'deki Mauritshuis müzesinde sergilenmektedir.",
    ),
    (
        "kızıl oda",
        "matisse",
        "Henri Matisse'in 1908 tarihli bu yağlıboya eseri, yoğun kırmızı tonların duvar ve masa yüzeyini tek bir düzlem gibi birleştirdiği renkçi bir iç mekan çalışmasıdır. "
        "Geleneksel derinlik kuralları yerine canlı renk yüzeyleri ve dekoratif desenler öne çıkarılarak Modern Sanatın yenilikçi dili kurulur. "
        "Eser Sankt-Peterburg'daki Hermitage Müzesi'nde bulunmaktadır.",
    ),
    (
        "atina okulu",
        "raffaello",
        "Raffaello tarafından 1509-1511 yılları arasında Vatikan'daki Raphael Odaları için yapılan bu fresk, antik felsefe ve bilimin önde gelen isimlerini bir araya getirir. "
        "Merkezde Platon ve Aristoteles'in yer aldığı geniş mimari mekan, Rönesans'ın uyumlu denge ve insan odaklı idealini yansıtır. "
        "Eser Vatikan Müzeleri kapsamında yer almaktadır.",
    ),
]

SORGU_ETIKETLI_GENIS = """
SELECT ?eser ?trAd ?sanatci ?sanatciLabel ?yil ?gorsel ?muzeLabel ?akimLabel ?sanatciAkimLabel WHERE {
  ?eser wdt:P31 wd:Q3305213 ;
        wdt:P170 ?sanatci ;
        wdt:P18 ?gorsel ;
        wdt:P135 ?akim ;
        rdfs:label ?trAd .
  FILTER(LANG(?trAd) = "tr")
  OPTIONAL { ?eser wdt:P571 ?yil . }
  OPTIONAL { ?eser wdt:P195 ?muze . }
  OPTIONAL { ?sanatci wdt:P135 ?sanatciAkim . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "tr,en" . }
}
LIMIT 400
"""

SORGU_PORTRELI_RESSAMLAR = """
SELECT DISTINCT ?sanatci ?portre WHERE {
  ?sanatci wdt:P106 wd:Q1028181 ;
           wdt:P18 ?portre .
}
LIMIT 1200
"""


def tr_kucuk(metin):
  return (metin or "").replace("İ", "i").replace("I", "ı").lower().strip()


def http_json(url, zaman_asimi=60):
  istek = urllib.request.Request(
      url,
      headers={
          "User-Agent": USER_AGENT,
          "Accept": "application/json",
      },
  )
  with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit:
    return json.loads(yanit.read().decode("utf-8"))


def sparql_calistir(sorgu, zaman_asimi=60):
  url = SPARQL_URL + "?" + urllib.parse.urlencode({"query": sorgu, "format": "json"})
  veri = http_json(url, zaman_asimi=zaman_asimi)
  return ((veri.get("results") or {}).get("bindings")) or []


def deger(satir, anahtar):
  return ((satir.get(anahtar) or {}).get("value") or "").strip()


def gecerli_ad(metin):
  temiz = " ".join(html.unescape(metin or "").split()).strip()
  if not temiz or len(temiz) > 120:
    return ""
  if re.fullmatch(r"Q\d+", temiz, flags=re.IGNORECASE):
    return ""
  kucuk = tr_kucuk(temiz)
  if kucuk.startswith("http") or "wikidata.org" in kucuk:
    return ""
  return temiz


def eser_adi_temizle(ad):
  temiz = gecerli_ad(ad)
  if not temiz:
    return ""
  temiz = re.sub(
      r"\s*\((?:tablo|resim|yağlıboya|yağlı boya|eskiz|çizim|painting|oil on canvas|canvas)\)\s*$",
      "",
      temiz,
      flags=re.IGNORECASE,
  ).strip()
  return gecerli_ad(temiz)


def yil_cikar(metin):
  m = re.search(r"\b(\d{3,4})\b", metin or "")
  return m.group(1) if m else ""


def erken_yil_sec(mevcut_yil, yeni_yil):
  if not yeni_yil:
    return mevcut_yil
  if not mevcut_yil:
    return yeni_yil
  try:
    return str(min(int(mevcut_yil), int(yeni_yil)))
  except ValueError:
    return mevcut_yil


def gorsel_url(ham):
  if not ham:
    return ""
  parca = ham.split("Special:FilePath/", 1)[-1].split("?", 1)[0]
  dosya = urllib.parse.unquote(parca).replace(" ", "_").strip()
  if not dosya:
    return ""
  return (
      "https://commons.wikimedia.org/wiki/Special:FilePath/"
      + urllib.parse.quote(dosya, safe="()_-.")
      + "?width=500"
  )


def _thumb_url_to_filepath(url):
  temiz = (url or "").strip()
  if not temiz:
    return ""
  if "upload.wikimedia.org" in temiz and "/thumb/" in temiz:
    sonra = temiz.split("/thumb/", 1)[1]
    parcalar = [p for p in sonra.split("/") if p]
    if len(parcalar) >= 3:
      dosya_adi = urllib.parse.unquote(parcalar[2]).replace(" ", "_")
      return gorsel_url(dosya_adi)
  return gorsel_url(temiz)


ONEMLI_RESSAMLAR = [
    (isim, dogum, olum, ulke, donem, _thumb_url_to_filepath(portre), biyo)
    for isim, dogum, olum, ulke, donem, portre, biyo in ONEMLI_RESSAMLAR
]


def wiki_madde_basligi_cikar(makale_url):
  if not makale_url or "/wiki/" not in makale_url:
    return ""
  ham = makale_url.split("/wiki/", 1)[1].split("#", 1)[0].split("?", 1)[0]
  return urllib.parse.unquote(ham).replace("_", " ").strip()


def akim_esle(adaylar):
  for metin in adaylar:
    temiz = gecerli_ad(metin)
    if not temiz:
      continue
    kucuk = tr_kucuk(temiz)
    for anahtar, kategori in AKIM_SIRASI:
      if tr_kucuk(anahtar) in kucuk:
        return kategori
  return ""


def grupla(satirlar):
  gruplar = {}
  for b in satirlar:
    uri = deger(b, "eser")
    if not uri:
      continue
    g = gruplar.setdefault(
        uri,
        {
            "baslik": "",
            "madde": "",
            "sanatci": "",
            "sanatci_uri": "",
            "sanatci_madde": "",
            "yil": "",
            "gorsel": "",
            "muze": "",
            "akimlar": [],
            "sanatci_akimlar": [],
        },
    )
    if not g["baslik"]:
      g["baslik"] = eser_adi_temizle(deger(b, "trAd"))
    if not g["madde"]:
      g["madde"] = wiki_madde_basligi_cikar(deger(b, "makale"))
    if not g["sanatci"]:
      g["sanatci"] = gecerli_ad(deger(b, "sanatciLabel"))
    if not g["sanatci_uri"]:
      s_uri = deger(b, "sanatci")
      if re.search(r"/Q\d+$", s_uri):
        g["sanatci_uri"] = s_uri
    if not g["sanatci_madde"]:
      g["sanatci_madde"] = wiki_madde_basligi_cikar(deger(b, "sanatciMakale"))

    aday_yil = yil_cikar(deger(b, "yil"))
    g["yil"] = erken_yil_sec(g["yil"], aday_yil)

    if not g["gorsel"]:
      g["gorsel"] = gorsel_url(deger(b, "gorsel"))
    if not g["muze"]:
      g["muze"] = gecerli_ad(deger(b, "muzeLabel"))
    for anahtar, hedef in (("akimLabel", "akimlar"), ("sanatciAkimLabel", "sanatci_akimlar")):
      etiket = gecerli_ad(deger(b, anahtar))
      if etiket and etiket not in g[hedef]:
        g[hedef].append(etiket)
  return gruplar


def dengele(kayitlar, hedef):
  gruplar = [[x for x in kayitlar if x["akim"] == k] for k in KATEGORILER]
  secilen, i = [], 0
  while len(secilen) < hedef and any(i < len(g) for g in gruplar):
    for g in gruplar:
      if i < len(g) and len(secilen) < hedef:
        secilen.append(g[i])
    i += 1
  return secilen


def elle_yorum_bul(eser_adi, sanatci_adi):
  e_kucuk = tr_kucuk(eser_adi)
  s_kucuk = tr_kucuk(sanatci_adi)
  for eser_ifade, sanatci_ifade, yorum in ELLE_YORUMLAR:
    if tr_kucuk(eser_ifade) in e_kucuk and tr_kucuk(sanatci_ifade) in s_kucuk:
      return yorum.strip()
  return ""


def _wiki_ozet_ve_portre(madde_basligi, onbellek):
  if not madde_basligi:
    return "", ""
  if madde_basligi in onbellek:
    return onbellek[madde_basligi]
  ozet = ""
  portre = ""
  try:
    kodlu = urllib.parse.quote(madde_basligi.replace(" ", "_"), safe="")
    veri = http_json(f"{OZET_URL}/{kodlu}", zaman_asimi=10)
    if (veri.get("type") or "").strip().lower() != "disambiguation":
      ozet = " ".join(html.unescape(veri.get("extract") or "").split()).strip()
      thumb = (veri.get("thumbnail") or {}).get("source") or ""
      if thumb:
        portre = _thumb_url_to_filepath(thumb)
  except Exception:
    ozet = ""
    portre = ""
  onbellek[madde_basligi] = (ozet, portre)
  return ozet, portre


def wiki_ozet_cumleleri(madde_basligi, max_cumle, onbellek):
  metin, _ = _wiki_ozet_ve_portre(madde_basligi, onbellek)
  if not metin:
    return ""
  cumleler = [c.strip() for c in re.split(r"(?<=[.!?])\s+", metin) if c.strip()]
  return " ".join(cumleler[:max_cumle]).strip()


def sablon_aciklama(eser, sanatci, yil, akim=""):
  akim_eki = f" ({akim})" if akim else ""
  if yil:
    return f"{eser}, {sanatci} tarafından {yil} tarihinde yapılmış bir eserdir{akim_eki}."
  return f"{eser}, {sanatci} tarafından yapılmış bir eserdir{akim_eki}."


def aciklama_olustur(kayit, onbellek):
  eser = kayit["baslik"]
  sanatci = kayit["sanatci"]
  yil = kayit["yil"]
  akim = kayit["akim"]

  eser_yorum = elle_yorum_bul(eser, sanatci)
  if eser_yorum:
    eser_paragrafi = eser_yorum
  else:
    eser_ozet = wiki_ozet_cumleleri(kayit.get("madde", ""), 4, onbellek)
    eser_paragrafi = eser_ozet if eser_ozet else sablon_aciklama(eser, sanatci, yil, akim)

  paragraf_listesi = [eser_paragrafi]

  sanatci_ozet = wiki_ozet_cumleleri(kayit.get("sanatci_madde", ""), 2, onbellek)
  if sanatci_ozet:
    paragraf_listesi.append(f"Sanatçı hakkında: {sanatci_ozet}")

  akim_tanitim = AKIM_TANITIMLARI.get(akim, "").strip()
  if akim_tanitim:
    paragraf_listesi.append(f"Akım hakkında: {akim_tanitim}")

  return "\n\n".join(paragraf_listesi)


def _temiz_ulke_etiketi(etiket):
  temiz = gecerli_ad(etiket)
  if not temiz:
    return ""
  if re.fullmatch(r"Q\d+", temiz, flags=re.IGNORECASE):
    return ""
  ingilizce_ulke_kalibi = re.compile(
      r"^(united states|united kingdom|france|germany|italy|spain|netherlands|belgium|austria|switzerland|russia|japan|china|mexico|canada|brazil|argentina|poland|sweden|norway|denmark|greece|turkey|republic of .+|kingdom of .+)$",
      flags=re.IGNORECASE,
  )
  if ingilizce_ulke_kalibi.match(temiz.strip()):
    return ""
  return temiz


def sanatci_detaylarini_wikidata_getir(q_kodlari):
  sonuclar = {}
  atlanan_grup_sayisi = 0
  benzersiz_q = [q.strip() for q in dict.fromkeys(q_kodlari) if re.fullmatch(r"Q\d+", (q or "").strip())]
  grup_boyutu = 25
  for bas in range(0, len(benzersiz_q), grup_boyutu):
    grup = benzersiz_q[bas:bas + grup_boyutu]
    if not grup:
      continue
    values_str = " ".join(f"wd:{q}" for q in grup)
    sorgu = f"""
    SELECT ?sanatci ?portre ?dogum ?olum ?ulkeLabel WHERE {{
      VALUES ?sanatci {{ {values_str} }}
      OPTIONAL {{ ?sanatci wdt:P18 ?portre . }}
      OPTIONAL {{
        ?sanatci p:P569/psv:P569 ?dDugum .
        ?dDugum wikibase:timeValue ?dogum ;
                wikibase:timePrecision ?dHassas .
        FILTER(?dHassas >= 9)
      }}
      OPTIONAL {{
        ?sanatci p:P570/psv:P570 ?oDugum .
        ?oDugum wikibase:timeValue ?olum ;
                wikibase:timePrecision ?oHassas .
        FILTER(?oHassas >= 9)
      }}
      OPTIONAL {{ ?sanatci wdt:P27 ?ulke . }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "tr,en" . }}
    }}
    """
    satirlar = None
    for deneme in range(2):
      try:
        satirlar = sparql_calistir(sorgu, zaman_asimi=60)
        break
      except Exception:
        if deneme == 0:
          time.sleep(5)

    if satirlar is None:
      atlanan_grup_sayisi += 1
      if bas + grup_boyutu < len(benzersiz_q):
        time.sleep(2)
      continue

    for r in satirlar:
      uri = deger(r, "sanatci")
      m = re.search(r"/(Q\d+)$", uri)
      if not m:
        continue
      q_id = m.group(1)
      bilgi = sonuclar.setdefault(q_id, {"portre": "", "dogum_yili": "", "olum_yili": "", "ulke": ""})
      if not bilgi["portre"]:
        ham_portre = deger(r, "portre")
        if ham_portre:
          bilgi["portre"] = gorsel_url(ham_portre)
      bilgi["dogum_yili"] = erken_yil_sec(bilgi["dogum_yili"], yil_cikar(deger(r, "dogum")))
      bilgi["olum_yili"] = erken_yil_sec(bilgi["olum_yili"], yil_cikar(deger(r, "olum")))
      if not bilgi["ulke"]:
        bilgi["ulke"] = _temiz_ulke_etiketi(deger(r, "ulkeLabel"))

    if bas + grup_boyutu < len(benzersiz_q):
      time.sleep(2)

  if atlanan_grup_sayisi > 0:
    print(f"Uyarı: {atlanan_grup_sayisi} sanatçı grubu alınamadı", flush=True)
  return sonuclar


def _wikidata_etiketleri_getir(q_id_listesi):
  etiketler = {}
  benzersiz = [q for q in dict.fromkeys(q_id_listesi) if re.fullmatch(r"Q\d+", q or "")]
  for bas in range(0, len(benzersiz), 60):
    grup = benzersiz[bas:bas + 60]
    if not grup:
      continue
    values_str = " ".join(f"wd:{q}" for q in grup)
    sorgu = f"""
    SELECT ?sanatci ?sanatciLabel WHERE {{
      VALUES ?sanatci {{ {values_str} }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "tr,en" . }}
    }}
    """
    try:
      satirlar = sparql_calistir(sorgu, zaman_asimi=45)
    except Exception:
      continue
    for r in satirlar:
      m = re.search(r"/(Q\d+)$", deger(r, "sanatci"))
      ad = gecerli_ad(deger(r, "sanatciLabel"))
      if m and ad:
        etiketler[m.group(1)] = ad
    time.sleep(1)
  return etiketler


def portreli_ressamlari_wikidata_getir():
  satirlar = []
  for deneme in range(2):
    try:
      satirlar = sparql_calistir(SORGU_PORTRELI_RESSAMLAR, zaman_asimi=60)
      break
    except Exception as hata:
      print(f"Uyarı: Wikidata portreli ressam sorgusu başarısız ({hata})", flush=True)
      if deneme == 0:
        time.sleep(5)
  if not satirlar:
    return {}

  ham_kayitlar = []
  q_idler = []
  for r in satirlar:
    portre = gorsel_url(deger(r, "portre"))
    uri = deger(r, "sanatci")
    m = re.search(r"/(Q\d+)$", uri)
    if not portre or not m:
      continue
    q_id = m.group(1)
    q_idler.append(q_id)
    ham_kayitlar.append((q_id, uri, portre))

  etiket_haritasi = _wikidata_etiketleri_getir(q_idler)

  ressamlar = {}
  for q_id, uri, portre in ham_kayitlar:
    isim = etiket_haritasi.get(q_id, "")
    if not isim:
      continue
    anahtar = tr_kucuk(isim)
    if anahtar not in ressamlar:
      ressamlar[anahtar] = {
          "isim": isim,
          "q_id": q_id,
          "uri": uri,
          "portre": portre,
          "dogum_yili": "",
          "olum_yili": "",
          "ulke": "",
          "akim": "Modern Sanat",
      }
  return ressamlar


def _wiki_arama_adaylari_getir(limit=1200):
  adaylar = []
  gorulen = set()
  sorgular = [
      "ressam",
      "painter",
      "sanatçı",
      "heykeltıraş",
      "minyatür sanatçısı",
      "gravür sanatçısı",
      "çizer",
  ]
  for terim in sorgular:
    for offset in range(0, 500, 100):
      if len(adaylar) >= limit:
        return adaylar
      try:
        param = urllib.parse.urlencode({
            "action": "query",
            "list": "search",
            "srsearch": terim,
            "srnamespace": "0",
            "srlimit": "100",
            "sroffset": str(offset),
            "format": "json",
        })
        veri = http_json(f"https://tr.wikipedia.org/w/api.php?{param}", zaman_asimi=15)
        sonuclar = ((veri.get("query") or {}).get("search")) or []
        if not sonuclar:
          break
        for item in sonuclar:
          baslik = gecerli_ad(item.get("title") or "")
          if not baslik:
            continue
          k = tr_kucuk(baslik)
          if k in gorulen:
            continue
          gorulen.add(k)
          adaylar.append(baslik)
          if len(adaylar) >= limit:
            return adaylar
      except Exception:
        break
  return adaylar


def sanatci_tr_biyografi_getir(isim, onbellek):
  temiz_isim = gecerli_ad(isim)
  if not temiz_isim:
    return "", ""
  ozet_tam, portre = _wiki_ozet_ve_portre(temiz_isim, onbellek)
  if not ozet_tam:
    return "", portre
  cumleler = [c.strip() for c in re.split(r"(?<=[.!?])\s+", ozet_tam) if c.strip()]
  return " ".join(cumleler[:3]).strip(), portre


def mevcut_yorumlari_oku():
  yorumlari = {}
  if not os.path.isfile(VERITABANI_YOLU):
    return yorumlari

  baglanti = sqlite3.connect(VERITABANI_YOLU)
  cursor = baglanti.cursor()
  try:
    cursor.execute("PRAGMA table_info(tablolar)")
    sutunlar = {satir[1] for satir in cursor.fetchall()}
    if "yorum" not in sutunlar:
      return yorumlari

    cursor.execute("""
      SELECT
        COALESCE(t.eser_adi, ''),
        COALESCE(s.isim, ''),
        COALESCE(t.yorum, '')
      FROM tablolar t
      LEFT JOIN sanatcilar s ON t.sanatci_id = s.id
      WHERE TRIM(COALESCE(t.yorum, '')) != ''
    """)
    for eser_adi, sanatci_adi, yorum in cursor.fetchall():
      anahtar = (tr_kucuk(eser_adi), tr_kucuk(sanatci_adi))
      if anahtar[0] and anahtar[1]:
        yorumlari[anahtar] = yorum.strip()
  except sqlite3.OperationalError:
    pass
  finally:
    baglanti.close()

  return yorumlari


def _sutun_var_mi(cursor, tablo, sutun):
  cursor.execute(f"PRAGMA table_info({tablo})")
  return any(satir[1] == sutun for satir in cursor.fetchall())


def eski_sahte_kayitlari_temizle(cursor):
  kosullar = []
  parametreler = []

  if _sutun_var_mi(cursor, "tablolar", "gorsel_url"):
    kosullar.append("COALESCE(gorsel_url, '') LIKE ?")
    parametreler.append("eserler_yerel/%")
    kosullar.append("COALESCE(gorsel_url, '') LIKE ?")
    parametreler.append("eserler_200/%")

  if _sutun_var_mi(cursor, "tablolar", "muze"):
    kosullar.append("COALESCE(muze, '') = ?")
    parametreler.append("Müze Koleksiyonu")

  if _sutun_var_mi(cursor, "tablolar", "eser_adi"):
    kosullar.append("COALESCE(eser_adi, '') LIKE ?")
    parametreler.append("%QS:%")
    kosullar.append("COALESCE(eser_adi, '') LIKE ?")
    parametreler.append("%#%")

  silinen_eser = 0
  if kosullar:
    cursor.execute("DELETE FROM tablolar WHERE " + " OR ".join(kosullar), parametreler)
    silinen_eser = cursor.rowcount

  silinen_sanatci = 0
  if _sutun_var_mi(cursor, "sanatcilar", "id") and _sutun_var_mi(cursor, "tablolar", "sanatci_id"):
    if _sutun_var_mi(cursor, "sanatcilar", "oncelik"):
      cursor.execute("""
        DELETE FROM sanatcilar
        WHERE COALESCE(oncelik, 100) IN (60, 70)
          AND id NOT IN (
            SELECT DISTINCT sanatci_id
            FROM tablolar
            WHERE sanatci_id IS NOT NULL
          )
      """)
      silinen_sanatci = cursor.rowcount

  if silinen_eser or silinen_sanatci:
    print(f"Temizlenen eski kayıt -> Eser: {silinen_eser}, Sanatçı: {silinen_sanatci}")


def _sutunlari_garanti_et(cursor):
  cursor.execute("PRAGMA table_info(sanatcilar)")
  s_sutun = {r[1] for r in cursor.fetchall()}
  for col, t in {
      "dogum_yili": "TEXT DEFAULT ''",
      "olum_yili": "TEXT DEFAULT ''",
      "ulke": "TEXT DEFAULT ''",
      "donem": "TEXT DEFAULT ''",
      "biyografi": "TEXT DEFAULT ''",
      "gorsel_url": "TEXT DEFAULT ''",
      "portre_url": "TEXT DEFAULT ''",
      "wikidata_uri": "TEXT DEFAULT ''",
      "oncelik": "INTEGER DEFAULT 100",
  }.items():
    if col not in s_sutun:
      cursor.execute(f"ALTER TABLE sanatcilar ADD COLUMN {col} {t}")

  cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_sanatcilar_isim ON sanatcilar(isim)")

  cursor.execute("PRAGMA table_info(tablolar)")
  t_sutun = {r[1] for r in cursor.fetchall()}
  for col, t in {
      "yapilis_yili": "TEXT DEFAULT ''",
      "muze": "TEXT DEFAULT 'Bilinmiyor'",
      "akim": "TEXT DEFAULT ''",
      "aciklama": "TEXT DEFAULT ''",
      "yorum": "TEXT DEFAULT ''",
      "gorsel_url": "TEXT DEFAULT ''",
      "sanatci_id": "INTEGER",
  }.items():
    if col not in t_sutun:
      cursor.execute(f"ALTER TABLE tablolar ADD COLUMN {col} {t}")


def oncelikli_ve_ek_sanatcilari_ekle(cursor):
  for idx, (isim, dogum, olum, ulke, donem, portre_url, biyografi) in enumerate(ONEMLI_RESSAMLAR, start=1):
    cursor.execute(
        """
      INSERT INTO sanatcilar (isim, dogum_yili, olum_yili, ulke, donem, biyografi, gorsel_url, portre_url, oncelik)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
      ON CONFLICT(isim) DO UPDATE SET
        dogum_yili = CASE WHEN excluded.dogum_yili != '' THEN excluded.dogum_yili ELSE sanatcilar.dogum_yili END,
        olum_yili = CASE WHEN excluded.olum_yili != '' THEN excluded.olum_yili ELSE sanatcilar.olum_yili END,
        ulke = CASE WHEN excluded.ulke != '' THEN excluded.ulke ELSE sanatcilar.ulke END,
        donem = CASE WHEN excluded.donem != '' THEN excluded.donem ELSE sanatcilar.donem END,
        biyografi = CASE WHEN excluded.biyografi != '' THEN excluded.biyografi ELSE sanatcilar.biyografi END,
        portre_url = CASE WHEN excluded.portre_url != '' THEN excluded.portre_url ELSE sanatcilar.portre_url END,
        oncelik = excluded.oncelik
      """,
        (isim, dogum, olum, ulke, donem, biyografi, portre_url, portre_url, idx),
    )


def _akim_ozeti_yazdir(cursor):
  cursor.execute("""
    SELECT COALESCE(NULLIF(TRIM(akim), ''), 'Akım Belirtilmemiş'), COUNT(*)
    FROM tablolar
    GROUP BY COALESCE(NULLIF(TRIM(akim), ''), 'Akım Belirtilmemiş')
    ORDER BY COUNT(*) DESC, 1 ASC
  """)
  satirlar = cursor.fetchall()
  print("Akımlara göre eser sayıları:")
  for akim_adi, adet in satirlar:
    print(f"  - {akim_adi}: {adet}")
  cursor.execute("SELECT COUNT(*) FROM tablolar")
  toplam = cursor.fetchone()[0]
  print(f"Toplam eser sayısı: {toplam}")


def veri_ekle():
  veritabanini_olustur()
  onceki_yorumlar = mevcut_yorumlari_oku()
  print("1/3 Wikidata'dan eserler çekiliyor...", flush=True)

  satirlar = None
  for deneme in range(2):
    try:
      satirlar = sparql_calistir(SORGU_ETIKETLI_GENIS, zaman_asimi=60)
      break
    except Exception as hata:
      if deneme == 0:
        print(f"Uyarı: Wikidata sorgusu başarısız oldu ({hata}); 10 saniye sonra tekrar deneniyor...", flush=True)
        time.sleep(10)
      else:
        print("HATA: Wikidata'dan veri alınamadı. Mevcut veriler korundu.")
        return

  if satirlar is None:
    print("HATA: Wikidata'dan veri alınamadı. Mevcut veriler korundu.")
    return

  adaylar = []
  gorulen = set()
  for g in grupla(satirlar).values():
    if not g["baslik"] or not g["sanatci"] or not g["gorsel"]:
      continue
    akim = akim_esle(g["akimlar"] + g["sanatci_akimlar"])
    if akim not in KATEGORILER:
      continue
    anahtar = (tr_kucuk(g["baslik"]), tr_kucuk(g["sanatci"]))
    if anahtar in gorulen:
      continue
    gorulen.add(anahtar)
    g["akim"] = akim
    adaylar.append(g)

  dogrulanmis = dengele(adaylar, len(adaylar))
  secilen = dengele(dogrulanmis, HEDEF_TOPLAM)
  if not secilen:
    print("HATA: Wikidata'dan veri alınamadı. Mevcut veriler korundu.")
    return

  q_listesi = []
  for g in secilen:
    s_uri = g.get("sanatci_uri") or ""
    m = re.search(r"/(Q\d+)$", s_uri)
    if m:
      q_listesi.append(m.group(1))

  print(f"2/3 {len(set(q_listesi))} sanatçı için detay ve portre bilgileri çekiliyor...", flush=True)
  wd_sanatci_bilgi = sanatci_detaylarini_wikidata_getir(q_listesi)
  ek_portreli_ressamlar = portreli_ressamlari_wikidata_getir()

  print(f"3/3 {len(secilen)} eser ve biyografiler işleniyor...", flush=True)
  ozet_onbellek = {}
  onemli_kucuk = {tr_kucuk(x[0]) for x in ONEMLI_RESSAMLAR}
  sanatci_bilgi_haritasi = {}

  for g in secilen:
    g["aciklama"] = aciklama_olustur(g, ozet_onbellek)
    s_ad = g["sanatci"]
    s_kucuk = tr_kucuk(s_ad)
    if s_kucuk not in onemli_kucuk and s_kucuk not in sanatci_bilgi_haritasi:
      biyo, wiki_portre = sanatci_tr_biyografi_getir(s_ad, ozet_onbellek)
      sanatci_bilgi_haritasi[s_kucuk] = (biyo, wiki_portre)

  baglanti = sqlite3.connect(VERITABANI_YOLU)
  cursor = baglanti.cursor()
  try:
    _sutunlari_garanti_et(cursor)
    eski_sahte_kayitlari_temizle(cursor)
    oncelikli_ve_ek_sanatcilari_ekle(cursor)

    portreli_sayac = {tr_kucuk(x[0]) for x in ONEMLI_RESSAMLAR}

    for g in secilen:
      s_ad = g["sanatci"]
      s_kucuk = tr_kucuk(s_ad)
      s_uri = g.get("sanatci_uri") or ""
      m = re.search(r"/(Q\d+)$", s_uri)
      q_id = m.group(1) if m else ""
      wd_info = wd_sanatci_bilgi.get(q_id, {})
      biyo_metni, wiki_portre = sanatci_bilgi_haritasi.get(s_kucuk, ("", ""))
      if s_kucuk in onemli_kucuk:
        biyo_metni = ""

      portre_url_degeri = wd_info.get("portre") or wiki_portre or ""
      if portre_url_degeri:
        portreli_sayac.add(s_kucuk)

      dogum_yil = wd_info.get("dogum_yili", "")
      olum_yil = wd_info.get("olum_yili", "")
      ulke_adi = wd_info.get("ulke", "")

      cursor.execute(
          """
        INSERT INTO sanatcilar (isim, dogum_yili, olum_yili, ulke, donem, biyografi, gorsel_url, portre_url, wikidata_uri, oncelik)
        VALUES (?, ?, ?, ?, ?, ?, '', ?, ?, 50)
        ON CONFLICT(isim) DO UPDATE SET
          dogum_yili = CASE WHEN excluded.dogum_yili != '' THEN excluded.dogum_yili ELSE sanatcilar.dogum_yili END,
          olum_yili = CASE WHEN excluded.olum_yili != '' THEN excluded.olum_yili ELSE sanatcilar.olum_yili END,
          ulke = CASE WHEN excluded.ulke != '' THEN excluded.ulke ELSE sanatcilar.ulke END,
          donem = CASE WHEN excluded.donem != '' THEN excluded.donem ELSE sanatcilar.donem END,
          biyografi = CASE
            WHEN sanatcilar.oncelik <= 12 AND sanatcilar.biyografi != '' THEN sanatcilar.biyografi
            WHEN excluded.biyografi != '' THEN excluded.biyografi
            ELSE sanatcilar.biyografi
          END,
          portre_url = CASE
            WHEN COALESCE(sanatcilar.oncelik, 100) <= 12 AND TRIM(COALESCE(sanatcilar.portre_url, '')) != '' THEN sanatcilar.portre_url
            WHEN TRIM(COALESCE(excluded.portre_url, '')) != '' THEN excluded.portre_url
            ELSE COALESCE(sanatcilar.portre_url, '')
          END,
          wikidata_uri = CASE WHEN excluded.wikidata_uri != '' THEN excluded.wikidata_uri ELSE sanatcilar.wikidata_uri END
        """,
          (s_ad, dogum_yil, olum_yil, ulke_adi, g["akim"], biyo_metni, portre_url_degeri, s_uri),
      )
      cursor.execute("SELECT id FROM sanatcilar WHERE isim = ?", (s_ad,))
      s_row = cursor.fetchone()
      sanatci_id = s_row[0] if s_row else None

      anahtar = (tr_kucuk(g["baslik"]), s_kucuk)
      kayitli_yorum = onceki_yorumlar.get(anahtar, "")
      cursor.execute(
          """
        INSERT OR IGNORE INTO tablolar (eser_adi, yapilis_yili, muze, akim, aciklama, yorum, gorsel_url, sanatci_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
          (
              g["baslik"],
              g["yil"],
              g["muze"] or "Bilinmiyor",
              g["akim"],
              g["aciklama"],
              kayitli_yorum,
              g["gorsel"],
              sanatci_id,
          ),
      )

    for anahtar, r_bilgi in ek_portreli_ressamlar.items():
      if len(portreli_sayac) >= HEDEF_PORTRELI_SANATCI:
        break
      if anahtar in portreli_sayac or anahtar in onemli_kucuk:
        continue
      cursor.execute(
          """
        INSERT INTO sanatcilar (isim, dogum_yili, olum_yili, ulke, donem, biyografi, gorsel_url, portre_url, wikidata_uri, oncelik)
        VALUES (?, ?, ?, ?, ?, '', '', ?, ?, 60)
        ON CONFLICT(isim) DO UPDATE SET
          dogum_yili = CASE WHEN excluded.dogum_yili != '' THEN excluded.dogum_yili ELSE sanatcilar.dogum_yili END,
          olum_yili = CASE WHEN excluded.olum_yili != '' THEN excluded.olum_yili ELSE sanatcilar.olum_yili END,
          ulke = CASE WHEN COALESCE(sanatcilar.ulke, '') = '' THEN excluded.ulke ELSE sanatcilar.ulke END,
          donem = CASE WHEN COALESCE(sanatcilar.donem, '') = '' THEN excluded.donem ELSE sanatcilar.donem END,
          portre_url = CASE
            WHEN TRIM(COALESCE(sanatcilar.portre_url, '')) != '' THEN sanatcilar.portre_url
            ELSE excluded.portre_url
          END,
          wikidata_uri = CASE WHEN excluded.wikidata_uri != '' THEN excluded.wikidata_uri ELSE sanatcilar.wikidata_uri END
        """,
          (
              r_bilgi["isim"],
              r_bilgi["dogum_yili"],
              r_bilgi["olum_yili"],
              r_bilgi["ulke"],
              r_bilgi["akim"],
              r_bilgi["portre"],
              r_bilgi["uri"],
          ),
      )
      portreli_sayac.add(anahtar)

    if len(portreli_sayac) < HEDEF_PORTRELI_SANATCI:
      aday_isimler = _wiki_arama_adaylari_getir(limit=1200)
      for isim_aday in aday_isimler:
        if len(portreli_sayac) >= HEDEF_PORTRELI_SANATCI:
          break
        k_aday = tr_kucuk(isim_aday)
        if k_aday in portreli_sayac or k_aday in onemli_kucuk:
          continue
        biyo_aday, portre_aday = sanatci_tr_biyografi_getir(isim_aday, ozet_onbellek)
        if not portre_aday:
          continue
        cursor.execute(
            """
          INSERT INTO sanatcilar (isim, dogum_yili, olum_yili, ulke, donem, biyografi, gorsel_url, portre_url, wikidata_uri, oncelik)
          VALUES (?, '', '', '', 'Modern Sanat', ?, '', ?, '', 65)
          ON CONFLICT(isim) DO UPDATE SET
            biyografi = CASE
              WHEN TRIM(COALESCE(sanatcilar.biyografi, '')) = '' AND excluded.biyografi != '' THEN excluded.biyografi
              ELSE sanatcilar.biyografi
            END,
            portre_url = CASE
              WHEN TRIM(COALESCE(sanatcilar.portre_url, '')) != '' THEN sanatcilar.portre_url
              ELSE excluded.portre_url
            END
          """,
            (isim_aday, biyo_aday, portre_aday),
        )
        portreli_sayac.add(k_aday)

    baglanti.commit()
    _akim_ozeti_yazdir(cursor)
    cursor.execute("""
      SELECT
        SUM(CASE WHEN TRIM(COALESCE(portre_url, '')) != '' THEN 1 ELSE 0 END),
        COUNT(*)
      FROM sanatcilar
    """)
    portreli_n, toplam_m = cursor.fetchone()
    print(f"Portresi olan sanatçı sayısı: {portreli_n or 0} / {toplam_m or 0}")
  finally:
    baglanti.close()


if __name__ == "__main__":
  veri_ekle()