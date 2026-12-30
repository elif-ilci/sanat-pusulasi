import base64
import html
import importlib
import json
import os
import re
import sqlite3
import unicodedata
import urllib.parse
import streamlit as st
import streamlit.components.v1 as components
from veritabani import KLASOR, VERITABANI_YOLU, veritabanini_olustur

ARKA_PLAN_DOSYASI = "galeri.png"
PORTRE_KLASORU = os.path.join(KLASOR, "assets", "portreler")
MUZE_GORSEL_KLASORU = os.path.join(KLASOR, "static", "muzeler")
YEREL_ESER_KLASORU = os.path.join(KLASOR, "assets", "eserler_yerel")
STATIC_ESER_KLASORU = os.path.join(KLASOR, "static", "eserler")

YILDIZLI_GECE_ADAYLARI = (
    "yıldızlıgece.webp",
    "yildizligece.webp",
    "Yıldızlı Gece Galerisi.webp",
    "Yıldızlı Gece Galerisi.jpg",
    "Yıldızlı Gece Galerisi.png",
)

MUZE_TAKMA_ADLARI = {
    "moma": "Museum of Modern Art (MoMA)",
    "museum of modern art": "Museum of Modern Art (MoMA)",
    "louvre": "Louvre Müzesi",
    "uffizi": "Uffizi Galerisi",
}

KALDIRILACAK_ESER_ADLARI = {
    "havva",
    "i. alfonso d'este portresi",
    "alfonso d'este portresi",
    "recanati çokkanatlısı",
    "recanati cokkanatlisi",
    "uyuyan venüs",
    "uyuyan venus",
    "muzaffer aşk",
    "muzaffer ask",
    "kır konseri",
    "kir konseri",
    "san zaccaria altar panosu",
    "northbrook madonnası",
    "northbrook madonnasi",
    "madonna delle grazie",
    "bridgewater meryemi",
    "colonna meryemi",
    "connestabile madonnası",
    "connestabile madonnasi",
    "türk hamamı",
    "turk hamami",
    "çıplak maya",
    "ciplak maya",
    "ansidei meryemi",
    "üç cazibe",
    "uc cazibe",
    "alba meryemi",
    "defin töreni (michelangelo)",
    "defin toreni (michelangelo)",
    "defin töreni",
    "defin toreni",
    "granduca meryemi",
    "rhone üzerinde yıldızlı gece",
    "rhone uzerinde yildizli gece",
}

ESER_GORSEL_KAYNAKLARI = {
    "aycicekleri": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/4/46/"
        "Vincent_Willem_van_Gogh_127.jpg/960px-"
        "Vincent_Willem_van_Gogh_127.jpg"
    ),
    "buyuk_dalga": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0a/"
        "The_Great_Wave_off_Kanagawa.jpg/960px-"
        "The_Great_Wave_off_Kanagawa.jpg"
    ),
    "niluferler": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/a/aa/"
        "Claude_Monet_-_Water_Lilies_-_1906%2C_Ryerson.jpg/960px-"
        "Claude_Monet_-_Water_Lilies_-_1906%2C_Ryerson.jpg"
    ),
    "yildizli_gece": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ea/"
        "Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg/960px-"
        "Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg"
    ),
}

YEREL_PORTRE_DOSYA_ESLESMELERI = {
    "jean auguste dominique ingres": ["JeanAuguste.jpg"],
    "jean-auguste-dominique ingres": ["JeanAuguste.jpg"],
    "katsushika hokusai": ["KatsushikaHokusai.jpg"],
    "giuseppe pellizza da volpedo": ["GiuseppePellizzadaVolpedo.jpg"],
    "caravaggio": ["Caravaggio.jpg"],
}

ONEMLI_PORTRE_KAYNAKLARI = {
    "leonardo da vinci": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cb/Francesco_Melzi_-_Portrait_of_Leonardo.png/440px-Francesco_Melzi_-_Portrait_of_Leonardo.png"
    ),
    "vincent van gogh": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4c/Vincent_van_Gogh_-_Self-Portrait_-_Google_Art_Project_%28454045%29.jpg/440px-Vincent_van_Gogh_-_Self-Portrait_-_Google_Art_Project_%28454045%29.jpg"
    ),
    "claude monet": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a4/Claude_Monet_1899_Nadar_crop.jpg/440px-Claude_Monet_1899_Nadar_crop.jpg"
    ),
    "pablo picasso": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/9/98/Pablo_picasso_1.jpg/440px-Pablo_picasso_1.jpg"
    ),
    "frida kahlo": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/0/06/Frida_Kahlo%2C_by_Guillermo_Kahlo.jpg/440px-Frida_Kahlo%2C_by_Guillermo_Kahlo.jpg"
    ),
    "salvador dalí": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/2/24/Salvador_Dal%C3%AD_1939.jpg/440px-Salvador_Dal%C3%AD_1939.jpg"
    ),
    "salvador dali": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/2/24/Salvador_Dal%C3%AD_1939.jpg/440px-Salvador_Dal%C3%AD_1939.jpg"
    ),
    "michelangelo": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Miguel_%C3%81ngel_Buonarroti.jpg/440px-Miguel_%C3%81ngel_Buonarroti.jpg"
    ),
    "rembrandt": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/b/bd/Rembrandt_van_Rijn_-_Self-Portrait_-_Google_Art_Project.jpg/440px-Rembrandt_van_Rijn_-_Self-Portrait_-_Google_Art_Project.jpg"
    ),
    "johannes vermeer": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/4/46/Cropped_version_of_Jan_Vermeer_van_Delft_002.jpg/440px-Cropped_version_of_Jan_Vermeer_van_Delft_002.jpg"
    ),
    "raffaello": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f6/Raffaello_Sanzio.jpg/440px-Raffaello_Sanzio.jpg"
    ),
    "sandro botticelli": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Sandro_Botticelli_083.jpg/440px-Sandro_Botticelli_083.jpg"
    ),
    "caravaggio": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/0/02/Caravaggio_selfportrait.jpg/440px-Caravaggio_selfportrait.jpg"
    ),
}

SANATCI_PROFILLERI = {
    "leonardo da vinci": {
        "yasam_yili": "1452 – 1519",
        "ulke": "İtalya",
        "donem": "Yüksek Rönesans",
        "biyografi": (
            "İtalyan Yüksek Rönesansının en çok yönlü dehalarından biri olan"
            " Leonardo da Vinci, resim sanatını doğa bilimleri, anatomi,"
            " optik ve perspektif araştırmalarıyla birleştirdi. Sfumato"
            " tekniğiyle konturları yumuşatarak ışık ve gölge arasında"
            " akıcı geçişler kurdu; figürlerin iç dünyasını ve psikolojik"
            " derinliğini öne çıkaran başyapıtlarla batı resim tarihinde"
            " yeni bir dönem başlattı.\n\nDoğayı yalnızca yüzeysel biçimleriyle"
            " değil, işleyiş ilkeleri ve oranlarıyla inceleyen Leonardo,"
            " not defterlerinde insan anatomisinden su akışlarına, ışık"
            " kırılmalarından uçuş mekanizmalarına kadar pek çok alanda"
            " gözlemlerini bir araya getirdi. Resimlerinde kullandığı ince"
            " sır katmanları, hava perspektifi ve psikolojik bakış kurgusu,"
            " klasik ideal ile insani canlılığı aynı potada buluşturarak"
            " sonraki kuşak sanatçılar için güçlü bir yol gösterici oldu."
        ),
    },
    "andrea mantegna": {
        "yasam_yili": "1431 – 1506",
        "ulke": "İtalya",
        "donem": "Erken Rönesans",
        "biyografi": (
            "İtalyan Erken Rönesans ressamı ve gravürcüsü Andrea Mantegna,"
            " antik Roma heykeltıraşlığından ilham alan heykelsi figür"
            " kurgusu ve cesur perspektif kullanımıyla tanınır. Mimari"
            " derinliği, keskin çizgi işçiliğini ve dramatik bakış açılarını"
            " ustalıkla kullanarak Kuzey İtalya Rönesansının gelişimine"
            " önemli katkılar sundu.\n\nÖzellikle alt açıdan bakış ve"
            " kısaltma (foreshortening) tekniğinde gösterdiği ustalık,"
            " sahnelerine güçlü bir üç boyutluluk ve tiyatral etki"
            " kazandırdı. Hem fresk ve pano resimlerinde hem de gravür"
            " çalışmalarında antik çağ kalıntılarına duyduğu ilgiyi"
            " titiz bir mekân düzeniyle birleştirerek dönemin görsel"
            " dilini zenginleştirdi."
        ),
    },
    "frida kahlo": {
        "yasam_yili": "1907 – 1954",
        "ulke": "Meksika",
        "donem": "Sürrealizm",
        "biyografi": (
            "Meksikalı ressam Frida Kahlo, geçirdiği ağır kaza ve uzun tedavi"
            " süreçlerinin ardından fiziksel acılarını, kimliğini, kadınlık"
            " deneyimini ve Meksika halk kültürünün simgelerini otoportrelerine"
            " taşıdı. Canlı renkler, sembolik öğeler ve doğrudan"
            " otobiyografik anlatımıyla hem Meksika sanatının hem de modern"
            " resmin en özgün isimlerinden biri oldu.\n\nYaşamının pek çok"
            " dönemini yatakta veya kısıtlı hareket alanlarında geçirmesi,"
            " kendi bedenini ve içsel duygularını temel bir araştırma ve"
            " ifade alanına dönüştürmesini sağladı. Meksika halk sanatının"
            " canlı renklerini, doğa imgelerini ve kişisel simgeleri"
            " samimi, çarpıcı ve tavizsiz bir anlatımla birleştirerek"
            " çağdaş sanatın en etkileyici seslerinden birine dönüştü."
        ),
    },
    "gustav klimt": {
        "yasam_yili": "1862 – 1918",
        "ulke": "Avusturya",
        "donem": "Sembolizm / Art Nouveau",
        "biyografi": (
            "Avusturyalı ressam Gustav Klimt, Viyana Secession hareketinin"
            " öncülerindendir. Altın varaklar, geometrik desenler ve"
            " bezemesel yüzeylerle aşk, arzu, yaşam ve varoluş temalarını"
            " işleyerek sembolizm ile Art Nouveau estetiğini özgün bir"
            " görsel dilde buluşturdu.\n\nGeleneksel akademik kalıpların"
            " ötesine geçen Klimt, düzlemsel süsleme anlayışıyla"
            " figürlerin zarif ve duygusal anlatımını bir arada sundu."
            " Altın ve parlak tonların kullanımı, yapıtlarına törensel ve"
            " düşsel bir ışıltı kazandırarak Viyana modernizminin en"
            " ayırt edici görsel mirasını oluşturdu."
        ),
    },
    "sandro botticelli": {
        "yasam_yili": "1445 – 1510",
        "ulke": "İtalya",
        "donem": "Erken Rönesans",
        "biyografi": (
            "Floransalı Erken Rönesans ressamı Sandro Botticelli, mitolojik"
            " konuları lirik çizgiler, zarif figür oranları ve şiirsel bir"
            " atmosferle yorumladı. Antik mitolojiyi Hümanist felsefeyle"
            " buluşturan eserleriyle Rönesans sanatının en tanınan"
            " ustalarından biridir.\n\nAkıcı kontur çizgileri, bahar ve"
            " doğa temalarındaki incelikli ayrıntılar ile melankolik"
            " zarafet, Botticelli'nin resimlerine masalsı ve düşsel bir"
            " nitelik kazandırır. Floransa'daki kültürel ve felsefi"
            " ortamın etkisindeki eserleri, mitolojik anlatıların"
            " Rönesans resminde yeni bir estetik değer kazanmasını sağladı."
        ),
    },
    "vincent van gogh": {
        "yasam_yili": "1853 – 1890",
        "ulke": "Hollanda",
        "donem": "Post-Empresyonizm",
        "biyografi": (
            "Hollandalı Post-Empresyonist ressam Vincent van Gogh, yoğun"
            " duygusal gerilimi hareketli fırça darbeleri ve canlı, doygun"
            " renklerle tuvale aktardı. Doğayı yalnızca dış görünüşüyle"
            " değil, içsel bir coşku ve yaşam gücüyle resmederek modern"
            " dışavurumculuğun yolunu açtı.\n\nHollanda'dan Fransa'ya"
            " uzanan sanat yolculuğunda ışık, renk karşıtlıkları ve"
            " dokusal fırça vuruşları giderek daha yoğun ve lirik bir"
            " dile dönüştü. Tarlalardan selvi ağaçlarına, yıldızlı gökyüzünden"
            " portrelere uzanan yapıtlarında doğadaki devinimi ve insan"
            " ruhunun derin arayışını güçlü biçimde görünür kıldı."
        ),
    },
    "claude monet": {
        "yasam_yili": "1840 – 1926",
        "ulke": "Fransa",
        "donem": "Empresyonizm",
        "biyografi": (
            "Fransız Empresyonizminin kurucu isimlerinden Claude Monet, ışığın"
            " günün farklı saatlerinde ve mevsimlerde doğa üzerindeki"
            " değişimini yakalamaya odaklandı. Açık havada hızlı ve görünür"
            " fırça vuruşlarıyla çalışarak anlık izlenimi resmin merkezine"
            " taşıdı.\n\nAynı konuyu farklı ışık ve hava koşullarında"
            " yeniden ele alan seri çalışmaları, doğadaki geçici"
            " atmosferlerin nasıl yakalanabileceğini gösterdi. Su zambakları"
            " ve bahçe sahnelerinde renklerin yan yana getirilmesiyle"
            " oluşan optik titreşim, modern resimde renk ve ışığın"
            " bağımsız bir anlatı aracına dönüşmesine öncülük etti."
        ),
    },
    "pablo picasso": {
        "yasam_yili": "1881 – 1973",
        "ulke": "İspanya",
        "donem": "Kübizm / Modern Sanat",
        "biyografi": (
            "İspanyol ressam ve heykeltıraş Pablo Picasso, 20. yüzyıl modern"
            " sanatının en etkili öncülerindendir. Kübizmin gelişiminde"
            " kilit rol oynayarak nesneleri ve figürleri farklı bakış"
            " açılarından eşzamanlı biçimlerle yeniden kurguladı.\n\nFarklı"
            " dönemlerinde renk, biçim ve malzeme sınırlarını sürekli"
            " zorlayan Picasso, tek bir bakış açısına bağlı klasik"
            " perspektifi kırarak çok yönlü bir görsel çözümleme geliştirdi."
            " Resimden heykele, seramikten grafiğe uzanan üretkenliğiyle"
            " modern sanatın biçimsel olanaklarını köklü biçimde genişletti."
        ),
    },
    "salvador dalí": {
        "yasam_yili": "1904 – 1989",
        "ulke": "İspanya",
        "donem": "Sürrealizm",
        "biyografi": (
            "İspanyol Sürrealist sanatçı Salvador Dalí, düş dünyasını,"
            " bilinçaltı imgelerini ve paradoksal çağrışımları son derece"
            " titiz bir teknik işçilikle birleştirdi. Zaman, bellek ve"
            " düşsel mekân temalarını çarpıcı görsellerle izleyiciye sundu.\n\n"
            "Gerçekçi ve pürüzsüz bir yüzey işçiliğiyle alışılmadık,"
            " düşsel sahneleri bir araya getirmesi, bilinçaltının"
            " mantık dışı çağrışımlarını somut ve sarsıcı imgelere"
            " dönüştürdü. Belleğin akışkanlığı, mekân algısı ve sembolik"
            " öğeler etrafında kurduğu görsel evrenle sürrealizmin en"
            " tanınan sanatçılarından biri oldu."
        ),
    },
    "salvador dali": {
        "yasam_yili": "1904 – 1989",
        "ulke": "İspanya",
        "donem": "Sürrealizm",
        "biyografi": (
            "İspanyol Sürrealist sanatçı Salvador Dalí, düş dünyasını,"
            " bilinçaltı imgelerini ve paradoksal çağrışımları son derece"
            " titiz bir teknik işçilikle birleştirdi. Zaman, bellek ve"
            " düşsel mekân temalarını çarpıcı görsellerle izleyiciye sundu.\n\n"
            "Gerçekçi ve pürüzsüz bir yüzey işçiliğiyle alışılmadık,"
            " düşsel sahneleri bir araya getirmesi, bilinçaltının"
            " mantık dışı çağrışımlarını somut ve sarsıcı imgelere"
            " dönüştürdü. Belleğin akışkanlığı, mekân algısı ve sembolik"
            " öğeler etrafında kurduğu görsel evrenle sürrealizmin en"
            " tanınan sanatçılarından biri oldu."
        ),
    },
    "michelangelo": {
        "yasam_yili": "1475 – 1564",
        "ulke": "İtalya",
        "donem": "Yüksek Rönesans",
        "biyografi": (
            "İtalyan Yüksek Rönesansının büyük heykeltıraş, ressam ve"
            " mimarı Michelangelo Buonarroti, insan anatomisine hakimiyeti,"
            " güçlü kas yapısı ve dinamik figür anlatımıyla sanat tarihinde"
            " iz bıraktı.\n\nİnsan bedenini hem fiziksel gücün hem de ruhsal"
            " gerilimin taşıyıcısı olarak ele alan Michelangelo,"
            " heykel ve fresklerinde dramatik hareket duygusunu anıtsal"
            " bir ölçekle birleştirdi. Tasarım, anatomi bilgisi ve ifade"
            " yoğunluğundaki ustalığıyla Rönesans ve sonrasındaki Barok"
            " sanatını derinden etkiledi."
        ),
    },
    "rembrandt": {
        "yasam_yili": "1606 – 1669",
        "ulke": "Hollanda",
        "donem": "Barok",
        "biyografi": (
            "Hollandalı Barok ustası Rembrandt van Rijn, chiaroscuro (ışık ve"
            " gölge karşıtlığı) kullanımındaki derinliği ve insana dair"
            " psikolojik kavrayışıyla portre ve anlatı resminde eşsiz bir"
            " yer edindi.\n\nKaranlık zeminlerden süzülen yumuşak ama odak"
            " yaratan ışık kullanımı, figürlerin yüz ifadelerindeki"
            " içsel dinginliği, kırılganlığı ve vakarı öne çıkarır. Çok"
            " sayıda otoportresi ve grup portresiyle insan deneyimini"
            " yargılamadan, derin bir empati ve dramatik atmosferle"
            " resmetti."
        ),
    },
    "johannes vermeer": {
        "yasam_yili": "1632 – 1675",
        "ulke": "Hollanda",
        "donem": "Barok",
        "biyografi": (
            "Hollandalı Barok ressamı Johannes Vermeer, sakin iç mekân"
            " sahnelerini pencereden süzülen doğal ışığın incelikli"
            " tonlarıyla buluşturarak gündelik yaşama dingin ve şiirsel bir"
            " derinlik kazandırdı.\n\nAz sayıda figür, sade ev eşyaları ve"
            " dengeli geometrik mekân kurgusuyla sıradan bir anı zamansız"
            " bir sessizliğe dönüştürür. Ultramarin maviler, sıcak sarılar"
            " ve ışık taneciklerinin incelikli işlenişi, eserlerine berrak"
            " ve huzurlu bir atmosfer verir."
        ),
    },
    "raffaello": {
        "yasam_yili": "1483 – 1520",
        "ulke": "İtalya",
        "donem": "Yüksek Rönesans",
        "biyografi": (
            "Yüksek Rönesansın önde gelen ustalarından Raffaello Sanzio,"
            " kompozisyondaki denge, zarafet, uyumlu renk geçişleri ve"
            " berrak anlatımıyla klasik idealin en güçlü temsilcilerinden"
            " biri oldu.\n\nKalabalık sahneleri bile karmaşaya düşmeden"
            " uyumlu gruplar halinde düzenleyebilme yeteneği, yapıtlarına"
            " doğal bir akıcılık ve soylu bir denge kazandırır. Çizgi"
            " zarafeti ile renk harmonisini bir araya getiren yaklaşımı,"
            " klasik resim geleneğinin temel ölçütlerinden biri haline geldi."
        ),
    },
    "caravaggio": {
        "yasam_yili": "1571 – 1610",
        "ulke": "İtalya",
        "donem": "Barok",
        "biyografi": (
            "İtalyan Barok sanatının öncüsü Caravaggio, koyu arka planlar"
            " önünde sert ve yönlü ışık kullanimiyla sahnelere dramatik"
            " gerilim ve çarpıcı bir gerçekçilik kazandırdı.\n\nİdealize"
            " edilmiş figürler yerine gündelik hayattan tanıdık yüz ve"
            " bedenleri sahneye taşıması, dini ve mitolojik anlatılara"
            " doğrudan ve insani bir yakınlık kazandırdı. Işık-gölge"
            " karşıtlığını sahne ışığı gibi kullanan bu üslup, Barok"
            " resminin dramatik dilini biçimlendirdi."
        ),
    },
}


def _tr_kucuk(metin):
    return (metin or "").replace("İ", "i").replace("I", "ı").lower().strip()


def _metin_normalize(metin):
    if not metin:
        return ""
    s = _tr_kucuk(str(metin))
    s = s.translate(
        str.maketrans({
            "ç": "c",
            "ğ": "g",
            "ı": "i",
            "ö": "o",
            "ş": "s",
            "ü": "u",
        })
    )
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _guvenli_ad(ad: str) -> str:
    temiz = re.sub(r'[\\/:*?"<>|]+', "_", (ad or "").strip())
    return temiz[:80] or "eser"


def _eser_kaldirildi_mi(eser_adi):
    return _tr_kucuk(eser_adi) in KALDIRILACAK_ESER_ADLARI


def _yildizli_gece_mi(eser_adi="", kaynak=""):
    ad_k = _tr_kucuk(eser_adi)
    kay_k = _tr_kucuk(kaynak)
    if _eser_kaldirildi_mi(eser_adi) or "rhone" in ad_k:
        return False
    return (
        ad_k == "yıldızlı gece"
        or ad_k == "yildizli gece"
        or "yıldızlıgece" in kay_k
        or "yildizligece" in kay_k
        or "starry night" in ad_k
    )


@st.cache_resource(show_spinner=False)
def _yerel_eser_indeksi_olustur(klasor_yolu: str):
    harita_exact = {}
    harita_tr = {}
    harita_yolu = os.path.join(klasor_yolu, "eslesme_haritasi.json")
    if os.path.isfile(harita_yolu):
        try:
            with open(harita_yolu, "r", encoding="utf-8") as hf:
                ham = json.load(hf)
            if isinstance(ham, dict):
                for k, v in ham.items():
                    ks = str(k or "").strip()
                    vs = str(v or "").strip()
                    if ks and vs:
                        harita_exact[ks] = vs
                        harita_tr[_tr_kucuk(ks)] = vs
        except Exception:
            pass

    dosyalar = []
    kok_haritasi = {}
    tr_dosyalar = []
    if os.path.isdir(klasor_yolu):
        try:
            for d in sorted(os.listdir(klasor_yolu)):
                if d == "eslesme_haritasi.json":
                    continue
                tam = os.path.join(klasor_yolu, d)
                if not os.path.isfile(tam):
                    continue
                dosyalar.append(d)
                kok_ad, uz = os.path.splitext(d)
                uz_k = uz.lower()
                if uz_k in (".jpg", ".jpeg", ".png", ".webp", ".avif"):
                    kok_haritasi.setdefault(kok_ad, []).append(d)
                    tr_dosyalar.append((d, _tr_kucuk(d), uz_k))
        except OSError:
            pass

    return {
        "harita_exact": harita_exact,
        "harita_tr": harita_tr,
        "dosyalar": dosyalar,
        "kok_haritasi": kok_haritasi,
        "tr_dosyalar": tr_dosyalar,
    }


def _yerel_eser_klasorunde_bul(eser_id=None, eser_adi=""):
    if not os.path.isdir(YEREL_ESER_KLASORU):
        return ""
    indeks = _yerel_eser_indeksi_olustur(YEREL_ESER_KLASORU)

    for anahtar in (str(eser_id or "").strip(), (eser_adi or "").strip()):
        if not anahtar:
            continue
        dosya_adi = indeks["harita_exact"].get(anahtar) or indeks["harita_tr"].get(
            _tr_kucuk(anahtar)
        )
        if dosya_adi:
            aday = os.path.join(YEREL_ESER_KLASORU, dosya_adi)
            if os.path.isfile(aday) and os.path.getsize(aday) > 0:
                return aday

    taban_listesi = []
    if eser_id:
        taban_listesi.append(f"{eser_id}_{_guvenli_ad(eser_adi)}")
        taban_listesi.append(str(eser_id).strip())
    if eser_adi:
        taban_listesi.append(_guvenli_ad(eser_adi))

    for taban in taban_listesi:
        if not taban:
            continue
        for d in indeks["kok_haritasi"].get(taban, ()):
            tam = os.path.join(YEREL_ESER_KLASORU, d)
            if os.path.isfile(tam) and os.path.getsize(tam) > 0:
                return tam
        prefix = taban + "."
        for d in indeks["dosyalar"]:
            if d.startswith(prefix) and os.path.splitext(d)[1].lower() in (
                ".jpg",
                ".jpeg",
                ".png",
                ".webp",
                ".avif",
            ):
                tam = os.path.join(YEREL_ESER_KLASORU, d)
                if os.path.isfile(tam) and os.path.getsize(tam) > 0:
                    return tam

    ad_kucuk = _tr_kucuk(eser_adi)
    if len(ad_kucuk) >= 4:
        for d, d_kucuk, _ in indeks["tr_dosyalar"]:
            if ad_kucuk in d_kucuk:
                tam = os.path.join(YEREL_ESER_KLASORU, d)
                if os.path.isfile(tam) and os.path.getsize(tam) > 0:
                    return tam
    return ""


def _static_eser_url_bul(eser_id):
    if not eser_id or int(eser_id) <= 0:
        return "", ""
    eid = int(eser_id)
    k_dosya = os.path.join(STATIC_ESER_KLASORU, f"{eid}_k.jpg")
    b_dosya = os.path.join(STATIC_ESER_KLASORU, f"{eid}_b.jpg")
    kart_url = (
        f"/app/static/eserler/{eid}_k.jpg"
        if (os.path.isfile(k_dosya) and os.path.getsize(k_dosya) > 0)
        else ""
    )
    buyuk_url = (
        f"/app/static/eserler/{eid}_b.jpg"
        if (os.path.isfile(b_dosya) and os.path.getsize(b_dosya) > 0)
        else ""
    )
    return kart_url, buyuk_url


def _yedek_gorsel_anahtari(eser_adi="", kaynak=""):
    ad_k = _tr_kucuk(eser_adi)
    kay_k = _tr_kucuk(kaynak)
    if _yildizli_gece_mi(eser_adi, kaynak):
        return "yildizli_gece"
    if "ayçiçek" in ad_k or "aycicek" in ad_k or "aycicekleri" in kay_k:
        return "aycicekleri"
    if "büyük dalga" in ad_k or "buyuk dalga" in ad_k or "buyuk_dalga" in kay_k:
        return "buyuk_dalga"
    if "nilüfer" in ad_k or "nilufer" in ad_k or "niluferler" in kay_k:
        return "niluferler"
    return ""


@st.cache_data(show_spinner=False)
def _dosya_b64_cached(yol: str) -> str:
    if not yol or not os.path.isfile(yol):
        return ""
    with open(yol, "rb") as f:
        return base64.b64encode(f.read()).decode()


def _muze_adlari_al(muze):
    adaylar = []
    for anahtar in ("ad", "isim", "name", "baslik", "muze_adi", "kisa_ad"):
        deger = muze.get(anahtar)
        if isinstance(deger, str) and deger.strip():
            adaylar.append(deger.strip())
            ana_kisim = re.sub(r"\([^)]*\)", "", deger).strip()
            if ana_kisim:
                adaylar.append(ana_kisim)
            adaylar.extend(
                p.strip() for p in re.findall(r"\(([^)]*)\)", deger) if p.strip()
            )
    return adaylar


def muze_listesi_yukle():
    """Veritabanından ve varsa müze modüllerinden müze listesini toplar."""
    muzeler = []
    veritabanini_olustur()
    try:
        conn = sqlite3.connect(VERITABANI_YOLU)
        cur = conn.cursor()
        for tablo in ("muzeler", "muze"):
            cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                (tablo,),
            )
            if not cur.fetchone():
                continue
            cur.execute(f"PRAGMA table_info({tablo})")
            sutunlar = {r[1] for r in cur.fetchall()}
            ad_col = next(
                (c for c in ("ad", "isim", "name", "baslik", "muze_adi") if c in sutunlar),
                None,
            )
            if not ad_col:
                continue
            id_col = "id" if "id" in sutunlar else "rowid"
            kisa_col = "kisa_ad" if "kisa_ad" in sutunlar else None
            sec_cols = [id_col, ad_col] + ([kisa_col] if kisa_col else [])
            cur.execute(f"SELECT {', '.join(sec_cols)} FROM {tablo} ORDER BY rowid ASC")
            for row in cur.fetchall():
                kayit = {
                    "id": row[0],
                    "ad": str(row[1] or "").strip(),
                }
                if kisa_col and len(row) > 2:
                    kayit["kisa_ad"] = str(row[2] or "").strip()
                if kayit["ad"]:
                    muzeler.append(kayit)
            if muzeler:
                break
        conn.close()
    except sqlite3.Error:
        pass

    if not muzeler:
        for mod_ad in ("muzeler", "muzeler_veri", "muze_verisi"):
            try:
                mod = importlib.import_module(mod_ad)
            except Exception:
                continue
            for attr in ("MUZELER", "MUZE_LISTESI", "muzeler_listesi"):
                veri = getattr(mod, attr, None)
                if isinstance(veri, list) and veri:
                    for idx, item in enumerate(veri, start=1):
                        if isinstance(item, dict):
                            kayit = dict(item)
                            kayit.setdefault("id", idx)
                            muzeler.append(kayit)
                    if muzeler:
                        break
            if muzeler:
                break

    return muzeler


def muze_eslestir(eser_muzesi, muzeler=None):
    """Eserin müzesini 181 müze içinde eşleştirir; bulunamazsa None döner."""
    if not eser_muzesi:
        return None
    ham_norm = _metin_normalize(eser_muzesi)
    if not ham_norm or ham_norm in {"bilinmiyor", "ozel koleksiyon", "yok"}:
        return None

    liste = muzeler if muzeler is not None else muze_listesi_yukle()
    if not liste:
        return None

    for kaynak, hedef in MUZE_TAKMA_ADLARI.items():
        if _metin_normalize(kaynak) == ham_norm:
            hedef_norm = _metin_normalize(hedef)
            for m in liste:
                if any(_metin_normalize(a) == hedef_norm for a in _muze_adlari_al(m)):
                    return m

    for m in liste:
        for ad in _muze_adlari_al(m):
            if _metin_normalize(ad) == ham_norm:
                return m

    if len(ham_norm) >= 5:
        for m in liste:
            for ad in _muze_adlari_al(m):
                ad_norm = _metin_normalize(ad)
                if len(ad_norm) >= 5 and (ham_norm in ad_norm or ad_norm in ham_norm):
                    return m

    return None


def _guvenli_dosya_adi(isim):
    temiz = re.sub(r"[^a-zA-Z0-9_-]+", "_", _tr_kucuk(isim)).strip("_")
    return temiz or "sanatci"


def _sade_dosya_adi(isim):
    s = _tr_kucuk(isim).translate(
        str.maketrans({
            "ğ": "g",
            "ü": "u",
            "ş": "s",
            "ı": "i",
            "ö": "o",
            "ç": "c",
        })
    )
    return re.sub(r"[^a-z0-9_-]+", "_", s).strip("_") or "sanatci"


def _yerel_portre_dosya_yolu(isim):
    k_isim = _tr_kucuk(isim)
    for sabit_ad in YEREL_PORTRE_DOSYA_ESLESMELERI.get(k_isim, []):
        aday = _yerel_dosya_bul(sabit_ad)
        if aday and os.path.isfile(aday) and os.path.getsize(aday) > 500:
            return aday

    if not os.path.isdir(PORTRE_KLASORU):
        return ""

    aday_isimler = []
    for aday in (_guvenli_dosya_adi(isim), _sade_dosya_adi(isim)):
        if aday and aday not in aday_isimler:
            aday_isimler.append(aday)
        if aday:
            tek_alt = re.sub(r"_+", "_", aday).strip("_")
            if tek_alt and tek_alt not in aday_isimler:
                aday_isimler.append(tek_alt)

    for taban in aday_isimler:
        for uz in (".jpg", ".jpeg", ".png", ".webp"):
            aday = os.path.join(PORTRE_KLASORU, taban + uz)
            if os.path.isfile(aday) and os.path.getsize(aday) > 500:
                return aday

    parcalar = [p for p in _sade_dosya_adi(isim).split("_") if len(p) >= 2]
    if parcalar:
        try:
            for dosya in sorted(os.listdir(PORTRE_KLASORU)):
                if not dosya.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                    continue
                tam_yol = os.path.join(PORTRE_KLASORU, dosya)
                if not os.path.isfile(tam_yol) or os.path.getsize(tam_yol) <= 500:
                    continue
                kok = _sade_dosya_adi(os.path.splitext(dosya)[0])
                if all(p in kok for p in parcalar) or any(
                    kok.startswith(p) and len(p) >= 5 for p in parcalar
                ):
                    return tam_yol
        except OSError:
            pass

    return ""


def _yerel_portre_data_uri(isim):
    yol = _yerel_portre_dosya_yolu(isim)
    if not yol:
        return ""
    b64 = _dosya_b64_cached(yol)
    if not b64:
        return ""
    uz = os.path.splitext(yol)[1].lower()
    mime = (
        "image/png"
        if uz == ".png"
        else ("image/webp" if uz == ".webp" else "image/jpeg")
    )
    return f"data:{mime};base64,{b64}"


def _portre_kaynagi_coz(isim, ham_url):
    yerel_uri = _yerel_portre_data_uri(isim)
    if yerel_uri:
        return yerel_uri

    k_isim = _tr_kucuk(isim)
    if k_isim in ONEMLI_PORTRE_KAYNAKLARI:
        return ONEMLI_PORTRE_KAYNAKLARI[k_isim]

    temiz = (ham_url or "").strip()
    if not temiz:
        return ""

    yerel_eslesme = _yerel_dosya_bul(temiz)
    if yerel_eslesme:
        uri = _dosya_data_uri(yerel_eslesme)
        if uri:
            return uri

    if "Special:FilePath/" in temiz:
        ham_dosya = temiz.split("Special:FilePath/", 1)[-1].split("?", 1)[0]
        dosya_adi = urllib.parse.unquote(ham_dosya).replace(" ", "_").strip()
        if dosya_adi:
            return (
                "https://commons.wikimedia.org/wiki/Special:FilePath/"
                + urllib.parse.quote(dosya_adi, safe="()_-.")
                + "?width=800"
            )

    if "upload.wikimedia.org" in temiz and "/thumb/" in temiz:
        sonra = temiz.split("/thumb/", 1)[1]
        parcalar = [p for p in sonra.split("/") if p]
        if len(parcalar) >= 3:
            dosya_adi = urllib.parse.unquote(parcalar[2]).replace(" ", "_")
            return (
                "https://commons.wikimedia.org/wiki/Special:FilePath/"
                + urllib.parse.quote(dosya_adi, safe="()_-.")
                + "?width=800"
            )

    return temiz.replace("width=500", "width=800").replace("width=600", "width=800")


def _yildizli_gece_kaynagi_bul():
    for aday_ad in YILDIZLI_GECE_ADAYLARI:
        for kok in (YEREL_ESER_KLASORU, os.path.join(KLASOR, "assets"), KLASOR):
            tam_yol = os.path.join(kok, aday_ad)
            if os.path.isfile(tam_yol) and os.path.getsize(tam_yol) > 0:
                return aday_ad

    for tarama_klasoru in (
        YEREL_ESER_KLASORU,
        os.path.join(KLASOR, "assets"),
        KLASOR,
    ):
        if os.path.isdir(tarama_klasoru):
            try:
                for dosya in sorted(os.listdir(tarama_klasoru)):
                    d_k = _tr_kucuk(dosya)
                    if ("yıldızlı" in d_k or "yildizli" in d_k) and dosya.lower().endswith(
                        (".webp", ".jpg", ".jpeg", ".png")
                    ):
                        tam_yol = os.path.join(tarama_klasoru, dosya)
                        if os.path.isfile(tam_yol) and os.path.getsize(tam_yol) > 0:
                            return dosya
            except OSError:
                pass
    return ""


def _yerel_dosya_bul(dosya_adi, eser_id=None, eser_adi=""):
    if dosya_adi:
        temiz = str(dosya_adi).strip().replace("\\", "/").lstrip("/")
        adaylar = [
            os.path.join(KLASOR, temiz),
            os.path.join(KLASOR, "assets", temiz),
            os.path.join(YEREL_ESER_KLASORU, temiz),
            os.path.join(YEREL_ESER_KLASORU, os.path.basename(temiz)),
            os.path.join(PORTRE_KLASORU, temiz),
            os.path.join(PORTRE_KLASORU, os.path.basename(temiz)),
            os.path.join(KLASOR, "assets", os.path.basename(temiz)),
            os.path.join(MUZE_GORSEL_KLASORU, temiz),
            os.path.join(MUZE_GORSEL_KLASORU, os.path.basename(temiz)),
        ]
        if _yildizli_gece_mi(eser_adi, temiz):
            for aday_ad in YILDIZLI_GECE_ADAYLARI:
                adaylar.append(os.path.join(YEREL_ESER_KLASORU, aday_ad))
                adaylar.append(os.path.join(KLASOR, "assets", aday_ad))
                adaylar.append(os.path.join(KLASOR, aday_ad))

        for yol in adaylar:
            if os.path.isfile(yol) and os.path.getsize(yol) > 0:
                return yol

    indirilen = _yerel_eser_klasorunde_bul(eser_id=eser_id, eser_adi=eser_adi)
    if indirilen:
        return indirilen
    return ""


def resim_b64(dosya_adi):
    yol = _yerel_dosya_bul(dosya_adi)
    return _dosya_b64_cached(yol) if yol else ""


def _dosya_data_uri(dosya_adi, eser_id=None, eser_adi="", max_bytes=4_500_000):
    yol = (
        dosya_adi
        if (dosya_adi and os.path.isabs(dosya_adi))
        else _yerel_dosya_bul(dosya_adi, eser_id=eser_id, eser_adi=eser_adi)
    )
    if not yol or not os.path.isfile(yol):
        return ""
    if max_bytes and os.path.getsize(yol) > max_bytes:
        return ""
    b64 = _dosya_b64_cached(yol)
    if not b64:
        return ""
    uzanti = os.path.splitext(yol)[1].lower()
    if uzanti == ".png":
        mime = "image/png"
    elif uzanti == ".webp":
        mime = "image/webp"
    else:
        mime = "image/jpeg"
    return f"data:{mime};base64,{b64}"


def _gorsel_anahtarini_normalize_et(eser_adi, ham_gorsel, eser_id=None):
    temiz = (
        (ham_gorsel or "")
        .strip()
        .replace("width=500", "width=1400")
        .replace("width=600", "width=1400")
    )
    ad_k = _tr_kucuk(eser_adi)
    kay_k = _tr_kucuk(temiz)

    if _yildizli_gece_mi(eser_adi, temiz):
        bulunan = _yildizli_gece_kaynagi_bul()
        if bulunan:
            return bulunan
        return ESER_GORSEL_KAYNAKLARI["yildizli_gece"]

    yerel_yol = _yerel_dosya_bul(temiz, eser_id=eser_id, eser_adi=eser_adi)
    if yerel_yol:
        return os.path.relpath(yerel_yol, KLASOR).replace("\\", "/")

    if "ayçiçek" in ad_k or "aycicek" in ad_k or "aycicekleri" in kay_k:
        for yerel_aday in ("aycicekleri.jpg", "ayçiçekleri.jpg", "aycicekleri.webp"):
            if _yerel_dosya_bul(yerel_aday):
                return yerel_aday
        return ESER_GORSEL_KAYNAKLARI["aycicekleri"]

    if "büyük dalga" in ad_k or "buyuk dalga" in ad_k or "buyuk_dalga" in kay_k:
        for yerel_aday in (
            "buyuk_dalga.jpg",
            "büyük_dalga.jpg",
            "buyukdalga.jpg",
            "buyuk_dalga.webp",
        ):
            if _yerel_dosya_bul(yerel_aday):
                return yerel_aday
        return ESER_GORSEL_KAYNAKLARI["buyuk_dalga"]

    if "nilüfer" in ad_k or "nilufer" in ad_k or "niluferler" in kay_k:
        for yerel_aday in ("niluferler.jpg", "nilüferler.jpg", "niluferler.webp"):
            if _yerel_dosya_bul(yerel_aday):
                return yerel_aday
        return ESER_GORSEL_KAYNAKLARI["niluferler"]

    if temiz and not (
        temiz.startswith("http://")
        or temiz.startswith("https://")
        or temiz.startswith("data:")
    ):
        if _yerel_dosya_bul(temiz, eser_id=eser_id, eser_adi=eser_adi):
            return temiz.replace("\\", "/").lstrip("/")

    if (
        temiz.startswith("http://")
        or temiz.startswith("https://")
        or temiz.startswith("data:")
    ):
        return temiz
    return temiz.replace("\\", "/").lstrip("/")


def _detayli_anlatim_metni(eser_adi, sanatci_adi, yil, akim, muze, aciklama):
    eser_t = eser_adi or "bu tablo"
    sanatci_t = sanatci_adi or "sanatçısı"
    yil_t = f" ({yil})" if yil and yil != "Tarih belirtilmemiş" else ""
    akim_t = f" {akim} yaklaşımının" if akim else " eserin"
    muze_t = (
        f" Günümüzde {muze} bünyesinde yer alan yapıtta,"
        if muze and muze != "Bilinmiyor"
        else " Yapıtta,"
    )

    p1 = (
        f"'{eser_t}'{yil_t} tablosunda {sanatci_t}, sahnedeki biçimleri,"
        " ton geçişlerini ve mekân kurgusunu yalnızca görsel bir kayıt gibi"
        f" değil, duygu ve düşünce yüklü bir anlatı olarak ele alır.{muze_t}"
        f"{akim_t} biçimsel tercihleri, sahnedeki öğelerin birbirine"
        " yaslanan dengesini ve atmosferik derinliğini belirler."
    )
    if aciklama:
        p1 += f" {aciklama}"

    p2 = (
        "Tabloda anlatılmak istenen asıl şey; ön plan ile arka plan,"
        " ışık ile gölge, hareket ile dinginlik arasında kurulan ilişki"
        " aracılığıyla izleyicinin dikkatini sahnenin içsel anlam"
        " katmanına yönlendirmektir. Sanatçı, biçimsel düzenlemeler ve renk"
        " değerleriyle izleyiciye yalnızca neyin görüldüğünü değil, o anın"
        " insanda uyandırdığı duyguyu, gerilimi ya da huzuru aktarmayı"
        " hedefler; böylece eser, ilk bakışın ötesine geçen çok katmanlı"
        " bir okuma alanı açar."
    )
    return f"{p1}\n\n{p2}"


def _yorum_alt_basliklara_bol(
    yorum_metni,
    eser_adi="",
    sanatci_adi="",
    yil="",
    akim="",
    muze="",
    aciklama="",
):
    metin = (yorum_metni or "").strip()
    if not metin:
        baglam_parcalari = [
            f"'{eser_adi or 'Bu eser'}', {sanatci_adi or 'sanatçısı'} tarafından"
            f"{f' ({yil})' if yil and yil != 'Tarih belirtilmemiş' else ''}"
            " üretilmiş bir sanat eseridir."
        ]
        if akim:
            baglam_parcalari.append(
                f"{akim} akımının yaklaşımını ve dönemsel özelliklerini taşır."
            )
        if muze and muze != "Bilinmiyor":
            baglam_parcalari.append(
                f"Günümüzde {muze} bünyesinde değerlendirilmektedir."
            )
        if aciklama:
            baglam_parcalari.append(aciklama)

        gorsel_anlatim = (
            f"Eserde {sanatci_adi or 'sanatçının'} fırça dili, renk seçimi,"
            " ışık-gölge dengesi ve figür/mekân kurgusu izleyiciyi sahnenin"
            " merkezine yönlendirir."
            + (f" ({akim} üslubunun görsel etkileri öne çıkar.)" if akim else "")
        )
        anlatilmak_istenen = _detayli_anlatim_metni(
            eser_adi, sanatci_adi, yil, akim, muze, aciklama
        )
        return [
            {"baslik": "Eser Hakkında ve Bilgi", "metin": " ".join(baglam_parcalari)},
            {"baslik": "Görsel Dil ve Kompozisyon", "metin": gorsel_anlatim},
            {
                "baslik": "Tabloda Ne Anlatılmak İsteniyor?",
                "metin": anlatilmak_istenen,
            },
        ]

    parcalar = re.split(r"(?m)^###\s+(.+)$", metin)
    bolumler = []
    if parcalar[0].strip():
        bolumler.append({
            "baslik": "Eser Hakkında ve Genel Yorum",
            "metin": parcalar[0].strip(),
        })

    for i in range(1, len(parcalar) - 1, 2):
        baslik = parcalar[i].strip()
        icerik = parcalar[i + 1].strip()
        if icerik:
            if "anlatılmak isteniyor" in _tr_kucuk(baslik) and len(icerik) < 340:
                icerik = (
                    f"{icerik}\n\n"
                    + _detayli_anlatim_metni(
                        eser_adi, sanatci_adi, yil, akim, muze, aciklama
                    )
                )
            bolumler.append({"baslik": baslik, "metin": icerik})

    if len(bolumler) == 1:
        tek_metin = bolumler[0]["metin"]
        paragraflar = [p.strip() for p in re.split(r"\n\s*\n", tek_metin) if p.strip()]
        if len(paragraflar) >= 3:
            son_bolum = paragraflar[-1]
            if len(son_bolum) < 340:
                son_bolum = (
                    f"{son_bolum}\n\n"
                    + _detayli_anlatim_metni(
                        eser_adi, sanatci_adi, yil, akim, muze, aciklama
                    )
                )
            return [
                {"baslik": "Eser Hakkında ve Bağlam", "metin": paragraflar[0]},
                {
                    "baslik": "Görsel Dil ve Kompozisyon",
                    "metin": "\n\n".join(paragraflar[1:-1]),
                },
                {
                    "baslik": "Tabloda Ne Anlatılmak İsteniyor?",
                    "metin": son_bolum,
                },
            ]

        gorsel_ozet = (
            f"Eserde {sanatci_adi or 'sanatçının'} biçim, renk ve ışık-gölge"
            " kullanımı sahnenin genel atmosferini kurar."
            + (f" ({akim} akımının görsel yaklaşımı öne çıkar.)" if akim else "")
        )
        return [
            {"baslik": "Eser Hakkında ve Genel Yorum", "metin": tek_metin},
            {"baslik": "Görsel Dil ve Kompozisyon", "metin": gorsel_ozet},
            {
                "baslik": "Tabloda Ne Anlatılmak İsteniyor?",
                "metin": _detayli_anlatim_metni(
                    eser_adi, sanatci_adi, yil, akim, muze, aciklama
                ),
            },
        ]

    if not any("anlatılmak isteniyor" in _tr_kucuk(b["baslik"]) for b in bolumler):
        bolumler.append({
            "baslik": "Tabloda Ne Anlatılmak İsteniyor?",
            "metin": _detayli_anlatim_metni(
                eser_adi, sanatci_adi, yil, akim, muze, aciklama
            ),
        })

    return bolumler or [{"baslik": "Sanat Yorumu", "metin": metin}]


def _yorum_uret_modulu_ile(eser_bilgi):
    aday_isimler = [
        "eser_yorumu_uret",
        "yorum_uret",
        "sanat_yorumu_uret",
        "tablo_yorumu_uret",
        "detay_yorumu_uret",
        "yorumu_getir",
    ]
    try:
        mod = importlib.import_module("yorum_uret")
    except Exception:
        return ""

    for fn_adi in aday_isimler:
        fn = getattr(mod, fn_adi, None)
        if not callable(fn):
            continue
        try:
            if fn_adi == "yorum_uret":
                kayit_demeti = (
                    eser_bilgi.get("id", 0),
                    eser_bilgi.get("ad", ""),
                    eser_bilgi.get("sanatci", ""),
                    eser_bilgi.get("yil", ""),
                    eser_bilgi.get("akim", ""),
                    eser_bilgi.get("muze", ""),
                    eser_bilgi.get("aciklama", ""),
                    eser_bilgi.get("dosya", ""),
                )
                sonuc = fn(kayit_demeti)
            else:
                sonuc = fn(eser_bilgi)
            if isinstance(sonuc, str) and sonuc.strip():
                return sonuc.strip()
        except TypeError:
            try:
                sonuc = fn(
                    eser_bilgi.get("ad", ""),
                    eser_bilgi.get("sanatci", ""),
                    eser_bilgi.get("yil", ""),
                    eser_bilgi.get("akim", ""),
                    eser_bilgi.get("muze", ""),
                )
                if isinstance(sonuc, str) and sonuc.strip():
                    return sonuc.strip()
            except Exception:
                pass
        except Exception:
            pass
    return ""


def _kapsamli_sanatci_biyografisi_olustur(isim, yasam_yili, ulke, donem):
    ulke_metni = f"{ulke} kökenli olan " if ulke and ulke != "Bilinmiyor" else ""
    yasam_metni = (
        f" ({yasam_yili}) "
        if yasam_yili and yasam_yili != "Bilinmiyor"
        else " "
    )
    donem_metni = (
        f"{donem} dönemi/akımı içinde "
        if donem and donem != "Bilinmiyor"
        else "sanat tarihi içinde "
    )

    p1 = (
        f"{ulke_metni}{isim}{yasam_metni}{donem_metni}ürettiği eserlerle"
        " tanınan bir sanatçıdır. Çalışmalarında biçim, renk, ışık ve"
        " kompozisyon arasındaki dengeyi kendi görsel yaklaşımı doğrultusunda"
        " kurarak döneminin estetik eğilimlerini yansıtan özgün yapıtlar"
        " ortaya koymuştur."
    )
    p2 = (
        "Sanatçının üretim anlayışında konunun ele alınış biçimi, yüzey"
        " işçiliği ve sahnedeki atmosferin kurgulanışı belirleyici rol"
        " oynar. Eserlerinde kimi zaman doğanın ve gündelik yaşamın gözleme"
        " dayalı ayrıntıları öne çıkarken, kimi zaman da duygu, simge ve"
        " düşünsel derinlik izleyicinin dikkatini yapıtın merkezine çeker."
    )
    p3 = (
        f"Sanat tarihindeki yeri değerlendirildiğinde {isim}, bağlı olduğu"
        " dönemin görsel dilini sürdürmenin ötesinde kendi üslup çizgisini"
        " oluşturmaya çalışan ve izleyiciyle biçim ile anlam arasında kalıcı"
        " bir bağ kuran sanatçılar arasında yer alır."
    )
    return f"{p1}\n\n{p2}\n\n{p3}"


def _sanatci_profilini_zenginlestir(
    isim, yasam_yili="", ulke="", donem="", biyografi=""
):
    isim_temiz = (isim or "Bilinmeyen Sanatçı").strip()
    profil = SANATCI_PROFILLERI.get(_tr_kucuk(isim_temiz), {})

    yasam_son = (yasam_yili or profil.get("yasam_yili") or "").strip()
    ulke_son = (ulke or profil.get("ulke") or "").strip()
    donem_son = (donem or profil.get("donem") or "").strip()
    biyo_ham = (biyografi or "").strip()
    profil_biyo = (profil.get("biyografi") or "").strip()

    biyo_son = biyo_ham if len(biyo_ham) >= 320 else (profil_biyo or biyo_ham)

    if len(biyo_son) < 320 or not yasam_son or not ulke_son or not donem_son:
        try:
            mod = importlib.import_module("yorum_uret")
            fn = getattr(mod, "sanatci_detay_uret", None)
            if callable(fn):
                uret = fn(
                    isim=isim_temiz,
                    dogum_olum=yasam_son,
                    ulke=ulke_son,
                    akim=donem_son,
                    mevcut_biyografi=biyo_son,
                )
                if isinstance(uret, dict):
                    yasam_son = (uret.get("dogum_olum") or yasam_son).strip()
                    ulke_son = (uret.get("ulke") or ulke_son).strip()
                    donem_son = (uret.get("akim") or donem_son).strip()
                    uret_biyo = (uret.get("biyografi") or "").strip()
                    if len(uret_biyo) > len(biyo_son):
                        biyo_son = uret_biyo
        except Exception:
            pass

    if len(biyo_son) < 320:
        genis_biyo = _kapsamli_sanatci_biyografisi_olustur(
            isim_temiz, yasam_son, ulke_son, donem_son
        )
        if biyo_son and biyo_son not in genis_biyo:
            biyo_son = f"{biyo_son}\n\n{genis_biyo}"
        else:
            biyo_son = genis_biyo

    if biyo_son and biyo_son != biyo_ham:
        try:
            veritabanini_olustur()
            conn = sqlite3.connect(VERITABANI_YOLU)
            cur = conn.cursor()
            cur.execute("PRAGMA table_info(sanatcilar)")
            s_sutun = {r[1] for r in cur.fetchall()}
            if {"isim", "biyografi"}.issubset(s_sutun):
                cur.execute(
                    "SELECT id FROM sanatcilar WHERE LOWER(TRIM(isim)) = LOWER(TRIM(?))"
                    " LIMIT 1",
                    (isim_temiz,),
                )
                mevcut = cur.fetchone()
                if mevcut:
                    cur.execute(
                        """
                        UPDATE sanatcilar
                        SET
                            ulke = CASE WHEN TRIM(COALESCE(ulke, '')) = '' AND ? != '' THEN ? ELSE ulke END,
                            donem = CASE WHEN TRIM(COALESCE(donem, '')) = '' AND ? != '' THEN ? ELSE donem END,
                            biyografi = CASE WHEN LENGTH(TRIM(COALESCE(biyografi, ''))) < 320 THEN ? ELSE biyografi END
                        WHERE id = ?
                        """,
                        (ulke_son, ulke_son, donem_son, donem_son, biyo_son, mevcut[0]),
                    )
                else:
                    cur.execute(
                        """
                        INSERT INTO sanatcilar (isim, ulke, donem, biyografi)
                        VALUES (?, ?, ?, ?)
                        """,
                        (isim_temiz, ulke_son, donem_son, biyo_son),
                    )
                conn.commit()
            conn.close()
        except sqlite3.Error:
            pass

    return {
        "yasam_yili": yasam_son or "Bilinmiyor",
        "ulke": ulke_son or "Bilinmiyor",
        "donem": donem_son or "Bilinmiyor",
        "biyografi": biyo_son,
    }


def _sanatci_eserlerini_getir(sanatci_adi):
    temiz_sanatci = (sanatci_adi or "").strip()
    if not temiz_sanatci:
        return []

    veritabanini_olustur()
    baglanti = sqlite3.connect(VERITABANI_YOLU)
    cursor = baglanti.cursor()
    satirlar = []
    try:
        cursor.execute(
            """
            SELECT
                COALESCE(t.id, 0),
                COALESCE(t.eser_adi, 'İsimsiz Sanat Eseri'),
                COALESCE(s.isim, 'Bilinmeyen Sanatçı'),
                COALESCE(t.yapilis_yili, ''),
                COALESCE(t.akim, ''),
                COALESCE(t.muze, 'Sanat Pusulası Koleksiyonu'),
                COALESCE(t.gorsel_url, ''),
                COALESCE(t.aciklama, ''),
                COALESCE(t.yorum, '')
            FROM tablolar t
            LEFT JOIN sanatcilar s ON t.sanatci_id = s.id
            WHERE LOWER(TRIM(COALESCE(s.isim, ''))) = LOWER(TRIM(?))
            ORDER BY t.rowid ASC
        """,
            (temiz_sanatci,),
        )
        satirlar = cursor.fetchall()
    except sqlite3.OperationalError:
        satirlar = []
    finally:
        baglanti.close()

    eser_listesi = []
    for idx, satir in enumerate(satirlar, start=1):
        eid, ad, sanatci, yil, akim, muze, gorsel_url, aciklama, yorum = satir
        ad_temiz = (ad or "İsimsiz Sanat Eseri").strip()
        if _eser_kaldirildi_mi(ad_temiz):
            continue
        gercek_id = int(eid) if eid and int(eid) > 0 else idx
        yil_temiz = str(yil or "").strip() or "Tarih belirtilmemiş"
        kart_url, buyuk_url = _static_eser_url_bul(gercek_id)
        dosya_anahtari = _gorsel_anahtarini_normalize_et(ad_temiz, gorsel_url, eser_id=gercek_id)
        uzak_url = (
            (gorsel_url or "").strip()
            if (gorsel_url or "").strip().startswith(("http://", "https://"))
            else ""
        )
        eser_listesi.append({
            "id": gercek_id,
            "ad": ad_temiz,
            "sanatci": (sanatci or temiz_sanatci).strip(),
            "yil": yil_temiz,
            "akim": (akim or "").strip(),
            "muze": (muze or "Sanat Pusulası Koleksiyonu").strip(),
            "dosya": dosya_anahtari,
            "kart_url": kart_url,
            "buyuk_url": buyuk_url,
            "uzak_url": uzak_url,
            "yedek": _yedek_gorsel_anahtari(ad_temiz, gorsel_url),
            "aciklama": ((yorum or "").strip() or (aciklama or "").strip())[:240],
        })
    return eser_listesi


def tum_sanatcilar_haritasi_getir():
    veritabanini_olustur()
    baglanti = sqlite3.connect(VERITABANI_YOLU)
    cursor = baglanti.cursor()
    harita = {}

    try:
        cursor.execute("PRAGMA table_info(sanatcilar)")
        s_sutun = {r[1] for r in cursor.fetchall()}
        col_dogum = "COALESCE(s.dogum_yili, '')" if "dogum_yili" in s_sutun else "''"
        col_olum = "COALESCE(s.olum_yili, '')" if "olum_yili" in s_sutun else "''"
        col_ulke = "COALESCE(s.ulke, '')" if "ulke" in s_sutun else "''"
        col_donem = "COALESCE(s.donem, '')" if "donem" in s_sutun else "''"
        col_biyo = "COALESCE(s.biyografi, '')" if "biyografi" in s_sutun else "''"
        if "portre_url" in s_sutun and "gorsel_url" in s_sutun:
            col_portre = (
                "CASE WHEN TRIM(COALESCE(s.portre_url, '')) != '' THEN s.portre_url"
                " ELSE COALESCE(s.gorsel_url, '') END"
            )
        elif "portre_url" in s_sutun:
            col_portre = "COALESCE(s.portre_url, '')"
        elif "gorsel_url" in s_sutun:
            col_portre = "COALESCE(s.gorsel_url, '')"
        else:
            col_portre = "''"

        cursor.execute(f"""
            SELECT
                s.id,
                COALESCE(s.isim, 'Bilinmeyen Sanatçı'),
                {col_dogum},
                {col_olum},
                {col_ulke},
                {col_donem},
                {col_biyo},
                {col_portre},
                GROUP_CONCAT(DISTINCT NULLIF(TRIM(t.akim), ''))
            FROM sanatcilar s
            LEFT JOIN tablolar t ON t.sanatci_id = s.id
            GROUP BY s.id
        """)
        satirlar = cursor.fetchall()
    except sqlite3.OperationalError:
        satirlar = []
    finally:
        baglanti.close()

    for satir in satirlar:
        s_id, isim, dogum, olum, ulke, donem, biyo, portre_url, akimlar_ham = satir
        isim_temiz = (isim or "Bilinmeyen Sanatçı").strip()
        dogum_temiz = str(dogum or "").strip()
        olum_temiz = str(olum or "").strip()

        if dogum_temiz and olum_temiz:
            yasam_yili = f"{dogum_temiz} – {olum_temiz}"
        elif dogum_temiz:
            yasam_yili = f"{dogum_temiz} –"
        elif olum_temiz:
            yasam_yili = f"– {olum_temiz}"
        else:
            yasam_yili = ""

        akim_liste = [x.strip() for x in (akimlar_ham or "").split(",") if x.strip()]
        gorunen_donem = (
            (donem or "").strip() or (akim_liste[0] if akim_liste else "")
        )
        gorsel_temiz = _portre_kaynagi_coz(isim_temiz, portre_url)
        zengin = _sanatci_profilini_zenginlestir(
            isim=isim_temiz,
            yasam_yili=yasam_yili,
            ulke=(ulke or "").strip(),
            donem=gorunen_donem,
            biyografi=(biyo or "").strip(),
        )

        kayit = {
            "id": int(s_id or 0),
            "isim": isim_temiz,
            "yasam_yili": zengin["yasam_yili"],
            "ulke": zengin["ulke"],
            "donem": zengin["donem"],
            "biyografi": zengin["biyografi"],
            "portre": gorsel_temiz,
        }
        harita[_tr_kucuk(isim_temiz)] = kayit

    for anahtar_k, prof in SANATCI_PROFILLERI.items():
        if anahtar_k not in harita:
            isim_goster = anahtar_k.title()
            harita[anahtar_k] = {
                "id": 0,
                "isim": isim_goster,
                "yasam_yili": prof.get("yasam_yili", "Bilinmiyor"),
                "ulke": prof.get("ulke", "Bilinmiyor"),
                "donem": prof.get("donem", "Bilinmiyor"),
                "biyografi": prof.get("biyografi", ""),
                "portre": _portre_kaynagi_coz(isim_goster, ""),
            }

    return harita


def eser_verisini_getir(eser_id, eser_ad="", sanatci_ad=""):
    veritabanini_olustur()
    secili_session = st.session_state.get("secili_eser") or {}
    if not isinstance(secili_session, dict):
        secili_session = {}

    hedef_ad = (eser_ad or secili_session.get("ad") or "").strip()
    hedef_sanatci = (sanatci_ad or secili_session.get("sanatci") or "").strip()
    hedef_id = int(eser_id or secili_session.get("id") or 0)
    son_care_bos_mu = (not eser_id) and (not eser_ad) and (not sanatci_ad) and (not secili_session)

    baglanti = sqlite3.connect(VERITABANI_YOLU)
    cursor = baglanti.cursor()

    satir = None
    try:
        cursor.execute("PRAGMA table_info(tablolar)")
        sutunlar = {r[1] for r in cursor.fetchall()}
        col_yil = "COALESCE(t.yapilis_yili, '')" if "yapilis_yili" in sutunlar else "''"
        col_akim = "COALESCE(t.akim, '')" if "akim" in sutunlar else "''"
        col_muze = "COALESCE(t.muze, '')" if "muze" in sutunlar else "''"
        col_gorsel = "COALESCE(t.gorsel_url, '')" if "gorsel_url" in sutunlar else "''"
        col_aciklama = "COALESCE(t.aciklama, '')" if "aciklama" in sutunlar else "''"
        col_yorum = "COALESCE(t.yorum, '')" if "yorum" in sutunlar else "''"
        col_teknik = "COALESCE(t.teknik, '')" if "teknik" in sutunlar else "''"
        col_boyut = "COALESCE(t.boyut, '')" if "boyut" in sutunlar else "''"

        temel_sorgu = f"""
            SELECT
                COALESCE(t.id, 0),
                COALESCE(t.eser_adi, 'İsimsiz Sanat Eseri'),
                COALESCE(s.isim, 'Bilinmeyen Sanatçı'),
                {col_yil},
                {col_akim},
                {col_muze},
                {col_gorsel},
                {col_aciklama},
                {col_yorum},
                {col_teknik},
                {col_boyut}
            FROM tablolar t
            LEFT JOIN sanatcilar s ON t.sanatci_id = s.id
        """

        if hedef_id > 0:
            cursor.execute(temel_sorgu + " WHERE t.id = ? LIMIT 1", (hedef_id,))
            aday_satir = cursor.fetchone()
            if aday_satir and not _eser_kaldirildi_mi(aday_satir[1]):
                satir = aday_satir

        if not satir and hedef_ad and hedef_sanatci and not _eser_kaldirildi_mi(hedef_ad):
            cursor.execute(
                temel_sorgu
                + (
                    " WHERE LOWER(TRIM(t.eser_adi)) = LOWER(TRIM(?)) AND"
                    " LOWER(TRIM(COALESCE(s.isim, ''))) = LOWER(TRIM(?)) LIMIT 1"
                ),
                (hedef_ad, hedef_sanatci),
            )
            satir = cursor.fetchone()

        if not satir and hedef_ad and not _eser_kaldirildi_mi(hedef_ad):
            cursor.execute(
                temel_sorgu
                + " WHERE LOWER(TRIM(t.eser_adi)) = LOWER(TRIM(?)) LIMIT 1",
                (hedef_ad,),
            )
            satir = cursor.fetchone()

        if not satir and hedef_ad and not _eser_kaldirildi_mi(hedef_ad):
            cursor.execute(
                temel_sorgu + " WHERE LOWER(t.eser_adi) LIKE LOWER(?) LIMIT 1",
                (f"%{hedef_ad}%",),
            )
            aday_satir = cursor.fetchone()
            if aday_satir and not _eser_kaldirildi_mi(aday_satir[1]):
                satir = aday_satir

        if not satir and hedef_sanatci:
            cursor.execute(
                temel_sorgu
                + (
                    " WHERE LOWER(TRIM(COALESCE(s.isim, ''))) = LOWER(TRIM(?))"
                    " ORDER BY t.rowid ASC"
                ),
                (hedef_sanatci,),
            )
            for r in cursor.fetchall():
                if not _eser_kaldirildi_mi(r[1]):
                    satir = r
                    break

        if not satir and not hedef_ad and not hedef_sanatci and hedef_id <= 0:
            cursor.execute(temel_sorgu + " ORDER BY t.rowid ASC")
            for r in cursor.fetchall():
                if not _eser_kaldirildi_mi(r[1]):
                    satir = r
                    break
    finally:
        baglanti.close()

    if satir:
        (
            eid,
            ad,
            sanatci,
            yil,
            akim,
            muze,
            gorsel_url,
            aciklama,
            yorum,
            teknik,
            boyut,
        ) = satir
        ad = (ad or hedef_ad or "İsimsiz Sanat Eseri").strip()
        sanatci = (sanatci or hedef_sanatci or "Bilinmeyen Sanatçı").strip()
        gercek_id = int(eid or hedef_id or 0)
        yil = (
            str(yil or "").strip()
            or str(secili_session.get("yil") or "").strip()
            or "Tarih belirtilmemiş"
        )
        akim = (akim or str(secili_session.get("akim") or "")).strip()
        muze = (
            muze
            or str(secili_session.get("muze") or "")
            or "Sanat Pusulası Koleksiyonu"
        ).strip()
        ham_gorsel = (gorsel_url or "").strip() or str(
            secili_session.get("dosya") or ""
        ).strip()
        kart_url, buyuk_url = _static_eser_url_bul(gercek_id)
        gorsel = _gorsel_anahtarini_normalize_et(ad, ham_gorsel, eser_id=gercek_id)
        uzak_url = (
            ham_gorsel
            if ham_gorsel.startswith(("http://", "https://"))
            else ""
        )
        teknik = (teknik or "").strip()
        boyut = (boyut or "").strip()

        paket = {
            "id": gercek_id,
            "ad": ad,
            "sanatci": sanatci,
            "yil": yil,
            "akim": akim,
            "muze": muze,
            "dosya": gorsel,
            "kart_url": kart_url,
            "buyuk_url": buyuk_url,
            "uzak_url": uzak_url,
            "yedek": _yedek_gorsel_anahtari(ad, ham_gorsel),
            "teknik": teknik,
            "boyut": boyut,
            "aciklama": (aciklama or str(secili_session.get("aciklama") or "")).strip(),
            "yorum": (yorum or "").strip(),
        }
        if son_care_bos_mu:
            ham_birlesik = (
                f"{paket['aciklama']}\n\n{paket['yorum']}".strip()
                if (paket["yorum"] and paket["aciklama"] and paket["yorum"] != paket["aciklama"])
                else (paket["yorum"] or paket["aciklama"])
            )
            return {
                **paket,
                "yorum_metni": ham_birlesik,
                "yorum_bolumleri": [],
            }

        uretilen_yorum = _yorum_uret_modulu_ile(paket)
        if uretilen_yorum:
            metin_yorum = uretilen_yorum
        elif (
            paket["yorum"]
            and paket["aciklama"]
            and paket["yorum"] != paket["aciklama"]
        ):
            metin_yorum = f"{paket['aciklama']}\n\n{paket['yorum']}"
        else:
            metin_yorum = paket["yorum"] or paket["aciklama"]

        bolumler = _yorum_alt_basliklara_bol(
            metin_yorum,
            eser_adi=ad,
            sanatci_adi=sanatci,
            yil=yil,
            akim=akim,
            muze=muze,
            aciklama=paket["aciklama"],
        )

        return {
            **paket,
            "yorum_metni": metin_yorum,
            "yorum_bolumleri": bolumler,
        }

    ad_fallback = (
        hedef_ad
        if (hedef_ad and not _eser_kaldirildi_mi(hedef_ad))
        else "Sanat Eseri"
    )
    sanatci_fallback = hedef_sanatci or "Bilinmeyen Sanatçı"
    yil_fallback = str(secili_session.get("yil") or "Tarih belirtilmemiş").strip()
    akim_fallback = str(secili_session.get("akim") or "").strip()
    muze_fallback = str(
        secili_session.get("muze") or "Sanat Pusulası Koleksiyonu"
    ).strip()
    kart_url, buyuk_url = _static_eser_url_bul(hedef_id)
    dosya_fallback = _gorsel_anahtarini_normalize_et(
        ad_fallback, str(secili_session.get("dosya") or "").strip(), eser_id=hedef_id
    )
    aciklama_fallback = str(secili_session.get("aciklama") or "").strip()

    paket_fallback = {
        "id": hedef_id,
        "ad": ad_fallback,
        "sanatci": sanatci_fallback,
        "yil": yil_fallback,
        "akim": akim_fallback,
        "muze": muze_fallback,
        "dosya": dosya_fallback,
        "kart_url": kart_url,
        "buyuk_url": buyuk_url,
        "uzak_url": "",
        "yedek": _yedek_gorsel_anahtari(ad_fallback, ""),
        "teknik": "",
        "boyut": "",
        "aciklama": aciklama_fallback,
        "yorum": "",
    }
    uretilen_fallback = _yorum_uret_modulu_ile(paket_fallback)
    yorum_fallback = uretilen_fallback or aciklama_fallback
    bolumler_fallback = _yorum_alt_basliklara_bol(
        yorum_fallback,
        eser_adi=ad_fallback,
        sanatci_adi=sanatci_fallback,
        yil=yil_fallback,
        akim=akim_fallback,
        muze=muze_fallback,
        aciklama=aciklama_fallback,
    )

    return {
        **paket_fallback,
        "yorum_metni": yorum_fallback,
        "yorum_bolumleri": bolumler_fallback,
    }


def tum_eserleri_haritasi_getir(hafif=False):
    veritabanini_olustur()
    baglanti = sqlite3.connect(VERITABANI_YOLU)
    cursor = baglanti.cursor()
    eser_haritasi = {}

    try:
        cursor.execute("PRAGMA table_info(tablolar)")
        sutunlar = {r[1] for r in cursor.fetchall()}
        col_yil = "COALESCE(t.yapilis_yili, '')" if "yapilis_yili" in sutunlar else "''"
        col_akim = "COALESCE(t.akim, '')" if "akim" in sutunlar else "''"
        col_muze = "COALESCE(t.muze, '')" if "muze" in sutunlar else "''"
        col_gorsel = "COALESCE(t.gorsel_url, '')" if "gorsel_url" in sutunlar else "''"
        col_aciklama = "COALESCE(t.aciklama, '')" if "aciklama" in sutunlar else "''"
        col_yorum = "COALESCE(t.yorum, '')" if "yorum" in sutunlar else "''"
        col_teknik = "COALESCE(t.teknik, '')" if "teknik" in sutunlar else "''"
        col_boyut = "COALESCE(t.boyut, '')" if "boyut" in sutunlar else "''"

        cursor.execute(f"""
            SELECT
                COALESCE(t.id, 0),
                COALESCE(t.eser_adi, 'İsimsiz Sanat Eseri'),
                COALESCE(s.isim, 'Bilinmeyen Sanatçı'),
                {col_yil},
                {col_akim},
                {col_muze},
                {col_gorsel},
                {col_aciklama},
                {col_yorum},
                {col_teknik},
                {col_boyut}
            FROM tablolar t
            LEFT JOIN sanatcilar s ON t.sanatci_id = s.id
            ORDER BY t.rowid ASC
        """)
        satirlar = cursor.fetchall()
    finally:
        baglanti.close()

    for idx, satir in enumerate(satirlar, start=1):
        (
            eid,
            ad,
            sanatci,
            yil,
            akim,
            muze,
            gorsel_url,
            aciklama,
            yorum,
            teknik,
            boyut,
        ) = satir
        ad_temiz = (ad or "İsimsiz Sanat Eseri").strip()
        if _eser_kaldirildi_mi(ad_temiz):
            continue
        gercek_id = int(eid) if eid and int(eid) > 0 else idx
        yil_temiz = str(yil or "").strip() or "Tarih belirtilmemiş"
        muze_temiz = (muze or "").strip() or "Bilinmiyor"
        kart_url, buyuk_url = _static_eser_url_bul(gercek_id)
        dosya_temiz = _gorsel_anahtarini_normalize_et(ad_temiz, gorsel_url, eser_id=gercek_id)
        uzak_url = (
            (gorsel_url or "").strip()
            if (gorsel_url or "").strip().startswith(("http://", "https://"))
            else ""
        )
        aciklama_temiz = (aciklama or "").strip()
        yorum_temiz = (yorum or "").strip()

        if yorum_temiz and aciklama_temiz and yorum_temiz != aciklama_temiz:
            yorum_metni = f"{aciklama_temiz}\n\n{yorum_temiz}"
        else:
            yorum_metni = yorum_temiz or aciklama_temiz

        if hafif:
            yorum_ham = (yorum_metni or "")[:4000]
            eser_haritasi[str(gercek_id)] = {
                "id": gercek_id,
                "ad": ad_temiz,
                "sanatci": (sanatci or "Bilinmeyen Sanatçı").strip(),
                "yil": yil_temiz,
                "akim": (akim or "").strip(),
                "muze": muze_temiz,
                "dosya": dosya_temiz,
                "kart_url": kart_url,
                "buyuk_url": buyuk_url,
                "uzak_url": uzak_url,
                "yedek": _yedek_gorsel_anahtari(ad_temiz, gorsel_url),
                "teknik": (teknik or "").strip(),
                "boyut": (boyut or "").strip(),
                "yorum_ham": yorum_ham,
            }
            continue

        bolumler = _yorum_alt_basliklara_bol(
            yorum_metni,
            eser_adi=ad_temiz,
            sanatci_adi=(sanatci or "Bilinmeyen Sanatçı").strip(),
            yil=yil_temiz,
            akim=(akim or "").strip(),
            muze=muze_temiz,
            aciklama=aciklama_temiz,
        )

        eser_haritasi[str(gercek_id)] = {
            "id": gercek_id,
            "ad": ad_temiz,
            "sanatci": (sanatci or "Bilinmeyen Sanatçı").strip(),
            "yil": yil_temiz,
            "akim": (akim or "").strip(),
            "muze": muze_temiz,
            "dosya": dosya_temiz,
            "kart_url": kart_url,
            "buyuk_url": buyuk_url,
            "uzak_url": uzak_url,
            "yedek": _yedek_gorsel_anahtari(ad_temiz, gorsel_url),
            "teknik": (teknik or "").strip(),
            "boyut": (boyut or "").strip(),
            "yorum_metni": yorum_metni,
            "yorum_bolumleri": bolumler,
        }

    return eser_haritasi


def render_eser_detay():
    st.markdown(
        """
        <style>
        #MainMenu, header, footer, [data-testid="stHeader"] {display: none !important;}
        .stApp, [data-testid="stAppViewContainer"], .main {
            background: #141115 !important;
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

    q_gorsel = str(st.query_params.get("gorsel") or "").strip()
    if q_gorsel.startswith("data:") or len(q_gorsel) > 300:
        try:
            del st.query_params["gorsel"]
        except Exception:
            pass

    q_sanatci_mod = str(st.query_params.get("sanatci_mod") or "").strip()
    q_eser_id = st.query_params.get("eser_id")
    if q_sanatci_mod == "1":
        st.session_state["sanatci_mod"] = True
        secili_id = 0
    elif q_eser_id and str(q_eser_id).isdigit():
        secili_id = int(q_eser_id)
        st.session_state["secili_eser_id"] = secili_id
        st.session_state["sanatci_mod"] = False
    else:
        secili_id = int(st.session_state.get("secili_eser_id") or 0)

    q_eser_ad = str(
        st.query_params.get("eser_ad")
        or st.session_state.get("secili_eser_ad")
        or ""
    ).strip()
    q_sanatci = str(
        st.query_params.get("sanatci")
        or st.session_state.get("secili_eser_sanatci")
        or ""
    ).strip()

    eser = eser_verisini_getir(secili_id, q_eser_ad, q_sanatci)
    if q_eser_id and str(q_eser_id).isdigit() and q_sanatci_mod != "1" and eser:
        st.session_state["secili_eser"] = eser
        st.session_state["secili_eser_ad"] = eser.get("ad", q_eser_ad)
        st.session_state["secili_eser_sanatci"] = eser.get("sanatci", q_sanatci)

    muzeler_listesi = muze_listesi_yukle()
    eslesen_muze = muze_eslestir(eser.get("muze", ""), muzeler_listesi)
    if eslesen_muze is not None:
        st.session_state["eslesen_muze_id"] = eslesen_muze.get("id")
        st.session_state["eslesen_muze_ad"] = eslesen_muze.get("ad", "")
    else:
        st.session_state["eslesen_muze_id"] = None
        st.session_state["eslesen_muze_ad"] = ""

    muze_indeksi = []
    for m in muzeler_listesi:
        adlar = _muze_adlari_al(m)
        if adlar:
            muze_indeksi.append({
                "id": m.get("id"),
                "ad": str(m.get("ad") or adlar[0]).strip(),
                "adaylar": adlar,
            })

    aktif_sanatci = q_sanatci or eser.get("sanatci", "")
    sanatci_eserleri = _sanatci_eserlerini_getir(aktif_sanatci)
    sanatcilar_haritasi = tum_sanatcilar_haritasi_getir()
    eser_haritasi = tum_eserleri_haritasi_getir(hafif=True)

    kullanici_ham = str(st.session_state.get("kullanici", "Elif"))
    kullanici_js = json.dumps(kullanici_ham, ensure_ascii=False)

    yerel_gorsel_haritasi = {}
    yildizli_dosya = _yildizli_gece_kaynagi_bul()
    if yildizli_dosya:
        y_uri = _dosya_data_uri(yildizli_dosya, eser_adi="Yıldızlı Gece", max_bytes=3_000_000)
        if y_uri:
            yerel_gorsel_haritasi["__yildizli_gece__"] = y_uri
            yerel_gorsel_haritasi[yildizli_dosya] = y_uri

    aday_dosyalar = []
    if eser and not (eser.get("buyuk_url") or eser.get("kart_url")):
        aday_dosyalar.append((eser.get("dosya") or "").strip())
    for es in sanatci_eserleri[:18]:
        if not (es.get("kart_url") or "").strip():
            aday_dosyalar.append((es.get("dosya") or "").strip())

    aktif_s_kayit = sanatcilar_haritasi.get(_tr_kucuk(aktif_sanatci))
    if aktif_s_kayit and (aktif_s_kayit.get("portre") or "").strip():
        aday_dosyalar.append(aktif_s_kayit["portre"].strip())

    for d in aday_dosyalar:
        if not d or d in yerel_gorsel_haritasi:
            continue
        if d.startswith("data:"):
            yerel_gorsel_haritasi[d] = d
        elif not d.startswith(("http://", "https://")):
            uri = _dosya_data_uri(d, max_bytes=1_500_000)
            if uri:
                yerel_gorsel_haritasi[d] = uri
                if _yildizli_gece_mi("", d):
                    yerel_gorsel_haritasi["__yildizli_gece__"] = uri

    for yedek in ("galeri.png", "sanat.png"):
        uri = _dosya_data_uri(yedek, max_bytes=900_000)
        if uri:
            yerel_gorsel_haritasi["__yedek__"] = uri
            break

    arka_static = os.path.join(KLASOR, "static", "arka", "galeri_arka.jpg")
    if os.path.isfile(arka_static) and os.path.getsize(arka_static) > 0:
        arka_plan_css = (
            "linear-gradient(180deg, rgba(16, 13, 17, 0.86) 0%, rgba(18, 15, 19,"
            " 0.94) 55%, rgba(13, 11, 14, 0.98) 100%),"
            ' url("/app/static/arka/galeri_arka.jpg") center center / cover no-repeat'
            " fixed"
        )
    else:
        arka_b64 = resim_b64(ARKA_PLAN_DOSYASI)
        if arka_b64 and len(arka_b64) < 1_800_000:
            uzanti = os.path.splitext(ARKA_PLAN_DOSYASI)[1].lower()
            mime = "image/png" if uzanti == ".png" else "image/jpeg"
            arka_plan_css = (
                "linear-gradient(180deg, rgba(16, 13, 17, 0.86) 0%, rgba(18, 15, 19,"
                " 0.94) 55%, rgba(13, 11, 14, 0.98) 100%),"
                f' url("data:{mime};base64,{arka_b64}") center center / cover no-repeat'
                " fixed"
            )
        else:
            arka_plan_css = "linear-gradient(180deg, #19151a 0%, #120f13 100%)"

    eser_js = json.dumps(eser, ensure_ascii=False)
    gecerli_sayfalar = {
        "anasayfa",
        "galeri",
        "sanatcilar",
        "akimlar",
        "muzeler",
        "favorilerim",
        "yarisma",
        "sozluk",
        "ayarlar",
    }
    q_geri = str(st.query_params.get("geri") or "").strip()
    geri_sayfa = str(
        q_geri or st.session_state.get("son_liste_sayfasi") or ""
    ).strip()
    if geri_sayfa not in gecerli_sayfalar:
        geri_sayfa = ""
    geri_sayfa_js = json.dumps(geri_sayfa)

    eserler_js = json.dumps(eser_haritasi, ensure_ascii=False)
    sanatci_eserleri_js = json.dumps(sanatci_eserleri, ensure_ascii=False)
    sanatcilar_js = json.dumps(sanatcilar_haritasi, ensure_ascii=False)
    gorsel_harita_js = json.dumps(yerel_gorsel_haritasi, ensure_ascii=False)
    muze_indeksi_js = json.dumps(muze_indeksi, ensure_ascii=False)
    muze_takma_js = json.dumps(MUZE_TAKMA_ADLARI, ensure_ascii=False)
    yedek_url_js = json.dumps(ESER_GORSEL_KAYNAKLARI, ensure_ascii=False)

    html_icerik = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,400;1,500&display=swap" rel="stylesheet">
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
    background: {arka_plan_css};
    font-family: 'Cormorant Garamond', Georgia, serif;
    color: #f3e4cf;
    min-height: 100vh;
    width: 100%;
    max-width: 100%;
    margin: 0;
    padding: 0;
    overflow-x: hidden;
}}
.detay-kapsayici {{
    width: 100%;
    max-width: 100%;
    min-height: 100vh;
    background: rgba(16, 13, 17, 0.92);
    border: none;
    border-radius: 0;
    overflow: hidden;
}}
.ust-geri-satir {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    width: 100%;
    padding: 14px 32px;
    border-bottom: 1px solid rgba(217, 176, 136, 0.18);
    background: rgba(22, 18, 23, 0.9);
}}
.geri-btn {{
    background: rgba(217, 176, 136, 0.14);
    border: 1px solid rgba(217, 176, 136, 0.42);
    color: #f2dfc4;
    padding: 7px 18px;
    border-radius: 999px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 16.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
}}
.geri-btn:hover {{
    background: linear-gradient(90deg, #c99c63 0%, #dfb884 100%);
    color: #1b130e;
}}
.ust-etiket {{
    font-style: italic;
    font-size: 16px;
    color: #cbb08f;
}}
.gorsel-sahne {{
    width: 100%;
    background: #0e0b0f;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 22px 32px;
    border-bottom: 1px solid rgba(217, 176, 136, 0.2);
    position: relative;
    min-height: 360px;
}}
.gorsel-sahne img {{
    max-width: 100%;
    max-height: 580px;
    width: auto;
    height: auto;
    object-fit: contain;
    display: block;
    border-radius: 10px;
}}
.detay-favori-btn {{
    position: absolute;
    top: 30px;
    right: 40px;
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: rgba(18, 14, 18, 0.84);
    border: 1px solid rgba(232, 201, 163, 0.52);
    color: #f5e6d0;
    font-size: 18px;
    line-height: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    z-index: 5;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.55);
    transition: transform 0.18s ease, background 0.18s ease, border-color 0.18s ease, color 0.18s ease;
}}
.detay-favori-btn:hover {{
    transform: scale(1.06);
    background: rgba(34, 25, 28, 0.94);
    border-color: rgba(240, 210, 168, 0.85);
}}
.detay-favori-btn.aktif {{
    background: rgba(68, 22, 28, 0.92);
    border-color: rgba(244, 152, 162, 0.85);
    color: #ff7b8a;
}}
.bilgi-bolumu {{
    width: 100%;
    padding: 26px 36px 48px 36px;
}}
.eser-baslik {{
    font-size: 42px;
    font-weight: 700;
    color: #f6e7d2;
    line-height: 1.12;
    margin-bottom: 12px;
    overflow-wrap: break-word;
}}
.meta-satir {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px 14px;
    margin-bottom: 18px;
}}
.sanatci-hap {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(217, 176, 136, 0.14);
    border: 1px solid rgba(217, 176, 136, 0.34);
    color: #f3e2cc;
    padding: 5px 15px;
    border-radius: 999px;
    font-size: 18.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
}}
.sanatci-hap.tiklanabilir:hover {{
    background: linear-gradient(90deg, #c99c63 0%, #dfb884 100%);
    color: #1b130e;
    border-color: #f2dfc4;
    transform: translateY(-1px);
}}
.meta-bilgi {{
    font-size: 18.5px;
    color: #d7bc99;
}}
.bilgi-ozet-kutusu {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 12px 18px;
    width: 100%;
    background: rgba(25, 20, 26, 0.78);
    border: 1px solid rgba(217, 176, 136, 0.22);
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 20px;
}}
.bilgi-hucre {{
    font-size: 16px;
    color: #e9d7be;
    overflow-wrap: break-word;
}}
.bilgi-hucre strong {{
    color: #cfa97c;
    font-weight: 600;
}}
.muze-baglanti {{
    color: #f4dfb9;
    text-decoration: underline;
    text-decoration-color: rgba(226, 190, 141, 0.55);
    text-underline-offset: 3px;
    cursor: pointer;
    transition: color 0.18s ease;
}}
.muze-baglanti:hover {{
    color: #ffd996;
}}
.ayrac-cizgi {{
    height: 1px;
    background: rgba(217, 176, 136, 0.22);
    margin: 16px 0 20px 0;
}}
.yorum-baslik {{
    font-size: 24px;
    font-weight: 700;
    color: #e8c79b;
    margin-bottom: 14px;
}}
.yorum-alt-blok {{
    width: 100%;
    background: rgba(24, 19, 24, 0.68);
    border-left: 3px solid rgba(217, 176, 136, 0.55);
    border-radius: 0 10px 10px 0;
    padding: 12px 18px;
    margin-bottom: 14px;
}}
.yorum-alt-baslik {{
    font-size: 19.5px;
    font-weight: 700;
    color: #f2d8b3;
    margin-bottom: 6px;
    overflow-wrap: break-word;
}}
.yorum-metin {{
    font-size: 19px;
    line-height: 1.62;
    color: #efe0ca;
    white-space: pre-line;
    overflow-wrap: break-word;
    word-break: break-word;
}}

.sanatci-eserleri-bolumu {{
    margin-top: 30px;
    padding-top: 22px;
    border-top: 1px solid rgba(217, 176, 136, 0.22);
}}
.sanatci-eserleri-grid {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 18px;
    margin-top: 16px;
}}
.galeri-kart {{
    background: rgba(23, 18, 20, 0.76);
    border: 1px solid rgba(232, 201, 163, 0.24);
    border-radius: 14px;
    padding: 0;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    cursor: pointer;
    transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
    box-shadow: 0 10px 24px rgba(0,0,0,0.45);
    min-width: 0;
    width: 100%;
}}
.galeri-kart:hover {{
    transform: translateY(-3px);
    border-color: rgba(226, 190, 141, 0.72);
    box-shadow: 0 14px 28px rgba(0,0,0,0.6);
}}
.altin-cerceve {{
    border: none;
    outline: none;
    border-radius: 0;
    overflow: hidden;
    box-shadow: none;
    aspect-ratio: 4 / 3;
    width: 100%;
    height: auto;
    background: #1b1518;
    position: relative;
}}
.altin-cerceve img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center center;
    display: block;
}}
.galeri-kart-alt {{
    min-height: 58px;
    text-align: center;
    padding: 8px 10px;
    background: rgba(25, 20, 22, 0.86);
    border-top: 1px solid rgba(232, 201, 163, 0.14);
    display: flex;
    flex-direction: column;
    justify-content: center;
}}
.galeri-eser-ad {{
    font-size: 16.5px;
    font-weight: 600;
    color: #f3e2cc;
    line-height: 1.2;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.galeri-sanatci-ad {{
    font-style: italic;
    font-size: 14px;
    color: #bfa07e;
    margin-top: 2px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
</style>
</head>
<body>
    <div class="detay-kapsayici">
        <div class="ust-geri-satir">
            <button type="button" id="geriDonBtn" class="geri-btn">← Geri Dön</button>
            <div class="ust-etiket" id="ustBilgi"></div>
        </div>

        <div class="gorsel-sahne">
            <div id="gorselSahne" style="width:100%; display:flex; align-items:center; justify-content:center;"></div>
            <button type="button" id="detayFavoriBtn" class="detay-favori-btn" onclick="favoriDegistir()" title="Favorilere Ekle">♡</button>
        </div>

        <div class="bilgi-bolumu">
            <h1 class="eser-baslik" id="eserBaslik"></h1>
            <div class="meta-satir">
                <span class="sanatci-hap" id="sanatciHap"></span>
                <span class="meta-bilgi" id="yilBilgi"></span>
            </div>

            <div class="bilgi-ozet-kutusu" id="bilgiOzet"></div>
            <div class="ayrac-cizgi"></div>

            <div class="yorum-baslik" id="aciklamaBaslik">Sanat Yorumu</div>
            <div id="yorumMetni"></div>

            <div class="sanatci-eserleri-bolumu" id="sanatciEserleriBolumu">
                <div class="yorum-baslik" id="sanatciEserleriBaslik">Sanatçının Eserleri</div>
                <div class="sanatci-eserleri-grid" id="sanatciEserleriGrid"></div>
            </div>
        </div>
    </div>

<script>
const ESER_PYTHON = {eser_js};
const ESERLER = {eserler_js};
const SANATCI_ESERLERI = {sanatci_eserleri_js};
const SANATCILAR_HARITA = {sanatcilar_js};
const YEREL_GORSELLER = {gorsel_harita_js};
const MUZE_INDEKSI = {muze_indeksi_js};
const MUZE_TAKMA_ADLARI = {muze_takma_js};
const YEDEK_URL_MAP = {yedek_url_js};
const AKTIF_KULLANICI = {kullanici_js};
const GERI_SAYFA_PYTHON = {geri_sayfa_js};
const GERI_DON_ANAHTARI = "sanat_pusulasi_sanatci_geri_don_" + AKTIF_KULLANICI;
const GERI_SAYFA_ANAHTARI = "sanat_pusulasi_geri_sayfa_" + AKTIF_KULLANICI;
const FAVORILER_ANAHTARI = "sanat_pusulasi_favoriler_v1_" + AKTIF_KULLANICI;

function bozukGorselParametresiniTemizle() {{
    try {{
        const baseHref = window.parent.location.href || window.top.location.href || "";
        if (!baseHref) return;
        const u = new URL(baseHref);
        const g = u.searchParams.get("gorsel") || "";
        if (g.startsWith("data:") || g.length > 300) {{
            u.searchParams.delete("gorsel");
            window.parent.history.replaceState({{}}, "", u.toString());
        }}
    }} catch (e) {{}}
}}

function geriSayfaBelirle() {{
    let hedef = GERI_SAYFA_PYTHON;
    try {{
        if (hedef) {{
            window.parent.localStorage.setItem(GERI_SAYFA_ANAHTARI, hedef);
        }} else {{
            hedef = window.parent.localStorage.getItem(GERI_SAYFA_ANAHTARI) || "";
        }}
        if (!hedef && window.parent.localStorage.getItem("sanat_pusulasi_sanatci_mod_" + AKTIF_KULLANICI) === "1") {{
            hedef = "sanatcilar";
            window.parent.localStorage.setItem(GERI_SAYFA_ANAHTARI, "sanatcilar");
        }}
    }} catch (e) {{}}
    return hedef || "galeri";
}}

const GERI_SAYFA = geriSayfaBelirle();

function trKucuk(metin) {{
    return String(metin || "").replace(/İ/g, "i").replace(/I/g, "ı").toLowerCase().trim();
}}

function metinNormalize(metin) {{
    return trKucuk(metin)
        .replace(/ç/g, "c")
        .replace(/ğ/g, "g")
        .replace(/ı/g, "i")
        .replace(/ö/g, "o")
        .replace(/ş/g, "s")
        .replace(/ü/g, "u")
        .normalize("NFKD")
        .replace(/[\\u0300-\\u036f]/g, "")
        .replace(/[^a-z0-9\\s]/g, " ")
        .replace(/\\s+/g, " ")
        .trim();
}}

function muzeEslestirJs(muzeAdi) {{
    const hamNorm = metinNormalize(muzeAdi);
    if (!hamNorm || ["bilinmiyor", "ozel koleksiyon", "yok"].includes(hamNorm)) {{
        return null;
    }}
    if (!Array.isArray(MUZE_INDEKSI) || MUZE_INDEKSI.length === 0) {{
        return null;
    }}

    for (const [kaynak, hedef] of Object.entries(MUZE_TAKMA_ADLARI || {{}})) {{
        if (metinNormalize(kaynak) === hamNorm) {{
            const hedefNorm = metinNormalize(hedef);
            const bul = MUZE_INDEKSI.find(m =>
                (m.adaylar || []).some(a => metinNormalize(a) === hedefNorm)
            );
            if (bul) return bul;
        }}
    }}

    for (const m of MUZE_INDEKSI) {{
        if ((m.adaylar || []).some(a => metinNormalize(a) === hamNorm)) {{
            return m;
        }}
    }}

    if (hamNorm.length >= 5) {{
        for (const m of MUZE_INDEKSI) {{
            for (const a of (m.adaylar || [])) {{
                const aNorm = metinNormalize(a);
                if (aNorm.length >= 5 && (hamNorm.includes(aNorm) || aNorm.includes(hamNorm))) {{
                    return m;
                }}
            }}
        }}
    }}

    return null;
}}

function urlParametresiAl(ad) {{
    try {{
        const p1 = new URLSearchParams(window.parent.location.search || "");
        if (p1.has(ad)) return (p1.get(ad) || "").trim();
    }} catch (e) {{}}
    try {{
        const p2 = new URLSearchParams(window.location.search || "");
        if (p2.has(ad)) return (p2.get(ad) || "").trim();
    }} catch (e) {{}}
    return "";
}}

function seciliEserIdAl() {{
    const urlId = urlParametresiAl("eser_id");
    if (urlId && Object.prototype.hasOwnProperty.call(ESERLER, String(urlId))) {{
        return String(urlId);
    }}
    try {{
        const lsId = (window.parent.localStorage.getItem("sanat_pusulasi_secili_eser_id_" + AKTIF_KULLANICI) || "").trim();
        if (lsId && Object.prototype.hasOwnProperty.call(ESERLER, String(lsId))) {{
            return String(lsId);
        }}
    }} catch (e) {{}}
    return "";
}}

function sanatciModuAktifMi() {{
    if (urlParametresiAl("sanatci_mod") === "1") return true;
    try {{
        if (window.parent.localStorage.getItem("sanat_pusulasi_sanatci_mod_" + AKTIF_KULLANICI) === "1") {{
            return true;
        }}
    }} catch (e) {{}}
    return false;
}}

function seciliSanatciAdiAl() {{
    const urlSanatci = urlParametresiAl("sanatci");
    if (urlSanatci) return urlSanatci;
    try {{
        const kayitliSanatci = (window.parent.localStorage.getItem("sanat_pusulasi_secili_sanatci_adi_" + AKTIF_KULLANICI) || "").trim();
        if (kayitliSanatci) return kayitliSanatci;
        const hamObj = window.parent.localStorage.getItem("sanat_pusulasi_secili_sanatci_" + AKTIF_KULLANICI);
        if (hamObj) {{
            const obj = JSON.parse(hamObj);
            if (obj && obj.isim) return String(obj.isim).trim();
        }}
    }} catch (e) {{}}
    return "";
}}

function detayliAnlatimMetni(eserObj) {{
    const eserT = (eserObj && eserObj.ad) || "bu tablo";
    const sanatciT = (eserObj && eserObj.sanatci) || "sanatçısı";
    const yil = (eserObj && eserObj.yil) || "";
    const akim = (eserObj && eserObj.akim) || "";
    const muze = (eserObj && eserObj.muze) || "";
    const aciklama = (eserObj && eserObj.aciklama) || "";

    const yilT = (yil && yil !== "Tarih belirtilmemiş") ? ` (${{yil}})` : "";
    const akimT = akim ? ` ${{akim}} yaklaşımının` : " eserin";
    const muzeT = (muze && muze !== "Bilinmiyor")
        ? ` Günümüzde ${{muze}} bünyesinde yer alan yapıtta,`
        : " Yapıtta,";

    let p1 = `'${{eserT}}'${{yilT}} tablosunda ${{sanatciT}}, sahnedeki biçimleri, ton geçişlerini ve mekân kurgusunu yalnızca görsel bir kayıt gibi değil, duygu ve düşünce yüklü bir anlatı olarak ele alır.${{muzeT}}${{akimT}} biçimsel tercihleri, sahnedeki öğelerin birbirine yaslanan dengesini ve atmosferik derinliğini belirler.`;
    if (aciklama) {{
        p1 += ` ${{aciklama}}`;
    }}

    const p2 = "Tabloda anlatılmak istenen asıl şey; ön plan ile arka plan, ışık ile gölge, hareket ile dinginlik arasında kurulan ilişki aracılığıyla izleyicinin dikkatini sahnenin içsel anlam katmanına yönlendirmektir. Sanatçı, biçimsel düzenlemeler ve renk değerleriyle izleyiciye yalnızca neyin görüldüğünü değil, o anın insanda uyandırdığı duyguyu, gerilimi ya da huzuru aktarmayı hedefler; böylece eser, ilk bakışın ötesine geçen çok katmanlı bir okuma alanı açar.";
    return `${{p1}}\n\n${{p2}}`;
}}

function yorumBolumleriOlustur(ham, eserObj) {{
    const obj = eserObj || {{}};
    const eserAd = obj.ad || "";
    const sanatciAd = obj.sanatci || "";
    const yil = obj.yil || "";
    const akim = obj.akim || "";
    const muze = obj.muze || "";
    const aciklama = obj.aciklama || "";

    const metin = String(ham || "").trim();
    if (!metin) {{
        const baglamParcalari = [
            `'${{eserAd || "Bu eser"}}', ${{sanatciAd || "sanatçısı"}} tarafından${{(yil && yil !== "Tarih belirtilmemiş") ? ` (${{yil}})` : ""}} üretilmiş bir sanat eseridir.`
        ];
        if (akim) baglamParcalari.push(`${{akim}} akımının yaklaşımını ve dönemsel özelliklerini taşır.`);
        if (muze && muze !== "Bilinmiyor") baglamParcalari.push(`Günümüzde ${{muze}} bünyesinde değerlendirilmektedir.`);
        if (aciklama) baglamParcalari.push(aciklama);

        const gorselAnlatim = `Eserde ${{sanatciAd || "sanatçının"}} fırça dili, renk seçimi, ışık-gölge dengesi ve figür/mekân kurgusu izleyiciyi sahnenin merkezine yönlendirir.`
            + (akim ? ` (${{akim}} üslubunun görsel etkileri öne çıkar.)` : "");
        return [
            {{ baslik: "Eser Hakkında ve Bilgi", metin: baglamParcalari.join(" ") }},
            {{ baslik: "Görsel Dil ve Kompozisyon", metin: gorselAnlatim }},
            {{ baslik: "Tabloda Ne Anlatılmak İsteniyor?", metin: detayliAnlatimMetni(obj) }}
        ];
    }}

    const bolumRegex = /^###\\s+(.+)$/gm;
    const eslesmeler = [];
    let m;
    while ((m = bolumRegex.exec(metin)) !== null) {{
        eslesmeler.push({{ baslik: m[1].trim(), basIndex: m.index, icerikIndex: bolumRegex.lastIndex }});
    }}

    const bolumler = [];
    if (eslesmeler.length === 0) {{
        bolumler.push({{ baslik: "Eser Hakkında ve Genel Yorum", metin: metin }});
    }} else {{
        const onMetin = metin.slice(0, eslesmeler[0].basIndex).trim();
        if (onMetin) {{
            bolumler.push({{ baslik: "Eser Hakkında ve Genel Yorum", metin: onMetin }});
        }}
        for (let i = 0; i < eslesmeler.length; i++) {{
            const baslik = eslesmeler[i].baslik;
            const son = (i + 1 < eslesmeler.length) ? eslesmeler[i + 1].basIndex : metin.length;
            let icerik = metin.slice(eslesmeler[i].icerikIndex, son).trim();
            if (icerik) {{
                if (trKucuk(baslik).includes("anlatılmak isteniyor") && icerik.length < 340) {{
                    icerik = `${{icerik}}\n\n${{detayliAnlatimMetni(obj)}}`;
                }}
                bolumler.push({{ baslik: baslik, metin: icerik }});
            }}
        }}
    }}

    if (bolumler.length === 1) {{
        const tekMetin = bolumler[0].metin;
        const paragraflar = tekMetin.split(/\\n\\s*\\n/).map(p => p.trim()).filter(Boolean);
        if (paragraflar.length >= 3) {{
            let sonBolum = paragraflar[paragraflar.length - 1];
            if (sonBolum.length < 340) {{
                sonBolum = `${{sonBolum}}\n\n${{detayliAnlatimMetni(obj)}}`;
            }}
            return [
                {{ baslik: "Eser Hakkında ve Bağlam", metin: paragraflar[0] }},
                {{ baslik: "Görsel Dil ve Kompozisyon", metin: paragraflar.slice(1, -1).join("\\n\\n") }},
                {{ baslik: "Tabloda Ne Anlatılmak İsteniyor?", metin: sonBolum }}
            ];
        }}
        const gorselOzet = `Eserde ${{sanatciAd || "sanatçının"}} biçim, renk ve ışık-gölge kullanımı sahnenin genel atmosferini kurar.`
            + (akim ? ` (${{akim}} akımının görsel yaklaşımı öne çıkar.)` : "");
        return [
            {{ baslik: "Eser Hakkında ve Genel Yorum", metin: tekMetin }},
            {{ baslik: "Görsel Dil ve Kompozisyon", metin: gorselOzet }},
            {{ baslik: "Tabloda Ne Anlatılmak İsteniyor?", metin: detayliAnlatimMetni(obj) }}
        ];
    }}

    const anlatimVarMi = bolumler.some(b => trKucuk(b.baslik).includes("anlatılmak isteniyor"));
    if (!anlatimVarMi) {{
        bolumler.push({{
            baslik: "Tabloda Ne Anlatılmak İsteniyor?",
            metin: detayliAnlatimMetni(obj)
        }});
    }}

    return bolumler.length ? bolumler : [{{ baslik: "Sanat Yorumu", metin: metin }}];
}}

function seciliEseriBelirle() {{
    const hedefId = seciliEserIdAl();
    const pythonId = (ESER_PYTHON && Number(ESER_PYTHON.id || 0) > 0) ? String(ESER_PYTHON.id) : "";

    if (hedefId && pythonId === hedefId && ESER_PYTHON && Array.isArray(ESER_PYTHON.yorum_bolumleri) && ESER_PYTHON.yorum_bolumleri.length > 0) {{
        return ESER_PYTHON;
    }}

    if (hedefId && Object.prototype.hasOwnProperty.call(ESERLER, hedefId)) {{
        const kaynak = ESERLER[hedefId];
        const yorumHam = String(kaynak.yorum_ham || "").trim();
        return {{
            id: kaynak.id,
            ad: kaynak.ad || "",
            sanatci: kaynak.sanatci || "",
            yil: kaynak.yil || "",
            muze: kaynak.muze || "",
            akim: kaynak.akim || "",
            teknik: kaynak.teknik || "",
            boyut: kaynak.boyut || "",
            dosya: kaynak.dosya || "",
            kart_url: kaynak.kart_url || "",
            buyuk_url: kaynak.buyuk_url || "",
            uzak_url: kaynak.uzak_url || "",
            yedek: kaynak.yedek || "",
            aciklama: "",
            yorum: "",
            yorum_metni: yorumHam,
            yorum_bolumleri: yorumBolumleriOlustur(yorumHam, kaynak)
        }};
    }}

    if (!hedefId && pythonId && ESER_PYTHON) {{
        return ESER_PYTHON;
    }}

    return {{
        id: Number(hedefId || 0),
        ad: "",
        sanatci: "",
        yil: "",
        muze: "",
        akim: "",
        teknik: "",
        boyut: "",
        dosya: "",
        kart_url: "",
        buyuk_url: "",
        uzak_url: "",
        yedek: "",
        aciklama: "",
        yorum: "",
        yorum_metni: "",
        yorum_bolumleri: yorumBolumleriOlustur("", {{}})
    }};
}}

const SANATCI_MODU = sanatciModuAktifMi();
const HEDEF_SANATCI_ADI = seciliSanatciAdiAl() || (ESER_PYTHON && ESER_PYTHON.sanatci) || "";
const ESER = seciliEseriBelirle();

function yildizliGeceMi(baslik, kaynak) {{
    const b = trKucuk(baslik);
    const k = trKucuk(kaynak);
    if (b.includes("rhone") || k.includes("rhone")) return false;
    return b === "yıldızlı gece" || b === "yildizli gece" || b.includes("starry night") || k.includes("yıldızlıgece") || k.includes("yildizligece");
}}

function yedekUrlBul(esObj) {{
    const anahtar = (esObj && esObj.yedek) || "";
    if (anahtar && YEDEK_URL_MAP[anahtar]) return YEDEK_URL_MAP[anahtar];
    const b = trKucuk(esObj && esObj.ad);
    if (yildizliGeceMi(b, esObj && esObj.dosya)) return YEDEK_URL_MAP.yildizli_gece || "";
    if (b.includes("nilüfer") || b.includes("nilufer")) return YEDEK_URL_MAP.niluferler || "";
    if (b.includes("büyük dalga") || b.includes("buyuk dalga")) return YEDEK_URL_MAP.buyuk_dalga || "";
    if (b.includes("ayçiçek") || b.includes("aycicek")) return YEDEK_URL_MAP.aycicekleri || "";
    return "";
}}

function gorselZinciriKur(esObj, mod = "detay") {{
    const k = String((esObj && esObj.dosya) || "").trim();
    const baslik = (esObj && esObj.ad) || "Sanat Eseri";
    const kartUrl = String((esObj && esObj.kart_url) || "").trim();
    const buyukUrl = String((esObj && esObj.buyuk_url) || "").trim();
    const uzakUrl = String((esObj && esObj.uzak_url) || "").trim();
    const yedekUrl = yedekUrlBul(esObj);

    const adaylar = [];
    if (mod === "detay") {{
        if (buyukUrl) adaylar.push(buyukUrl);
        if (kartUrl) adaylar.push(kartUrl);
    }} else {{
        if (kartUrl) adaylar.push(kartUrl);
        if (buyukUrl) adaylar.push(buyukUrl);
    }}
    if (yildizliGeceMi(baslik, k) && YEREL_GORSELLER["__yildizli_gece__"]) {{
        adaylar.push(YEREL_GORSELLER["__yildizli_gece__"]);
    }}
    if (k && Object.prototype.hasOwnProperty.call(YEREL_GORSELLER, k)) {{
        adaylar.push(YEREL_GORSELLER[k]);
    }} else if (k && (k.startsWith("/") || k.startsWith("data:"))) {{
        adaylar.push(k);
    }}
    if (uzakUrl) adaylar.push(uzakUrl);
    if (yedekUrl) adaylar.push(yedekUrl);
    if (YEREL_GORSELLER["__yedek__"]) adaylar.push(YEREL_GORSELLER["__yedek__"]);

    return [...new Set(adaylar.filter(Boolean))];
}}

function gorselImgHtml(zincir, alt, stil, extraClass = "") {{
    if (!zincir || zincir.length === 0) {{
        return `<div style="padding:80px 20px; color:#d9b088; font-size:22px;">Görsel bulunamadı</div>`;
    }}
    const src = zincir[0];
    const fb = zincir.slice(1);
    const fbAttr = fb.length > 0 ? ` data-fallbacks="${{metinEsc(JSON.stringify(fb))}}"` : "";
    return `<img src="${{metinEsc(src)}}" alt="${{metinEsc(alt)}}" class="${{extraClass}}" style="${{stil}}" loading="eager" decoding="async" referrerpolicy="no-referrer"${{fbAttr}}
        onerror="var fb=[]; try{{fb=JSON.parse(this.dataset.fallbacks||'[]');}}catch(e){{fb=[];}} if(fb.length>0){{var next=fb.shift(); this.dataset.fallbacks=JSON.stringify(fb); this.src=next;}}else{{this.style.display='none';}}">`;
}}

function gorselCoz(kaynak, baslik = "") {{
    const k = String(kaynak || "").trim();
    if (k && Object.prototype.hasOwnProperty.call(YEREL_GORSELLER, k)) {{
        return YEREL_GORSELLER[k];
    }}
    if (yildizliGeceMi(baslik, k) && YEREL_GORSELLER["__yildizli_gece__"]) {{
        return YEREL_GORSELLER["__yildizli_gece__"];
    }}
    return k;
}}

function kayitliFavorileriAl() {{
    try {{
        const ham = window.parent.localStorage.getItem(FAVORILER_ANAHTARI);
        const dizi = ham ? JSON.parse(ham) : [];
        return Array.isArray(dizi) ? dizi : [];
    }} catch (e) {{
        return [];
    }}
}}

function kayitliFavorileriYaz(dizi) {{
    try {{
        window.parent.localStorage.setItem(FAVORILER_ANAHTARI, JSON.stringify(dizi));
    }} catch (e) {{}}
}}

function favoriKayitBilgisiOlustur() {{
    const yedek = YEREL_GORSELLER["__yedek__"] || "";
    if (SANATCI_MODU && HEDEF_SANATCI_ADI) {{
        const sKayit = SANATCILAR_HARITA[trKucuk(HEDEF_SANATCI_ADI)] || {{
            id: 0,
            isim: HEDEF_SANATCI_ADI,
            yasam_yili: "Bilinmiyor",
            ulke: "Bilinmiyor",
            donem: "Bilinmiyor",
            biyografi: "",
            portre: ""
        }};
        const ilkEser = Object.values(ESERLER).find(
            x => trKucuk(x.sanatci) === trKucuk(HEDEF_SANATCI_ADI)
        );
        const cozulmusGorsel = gorselCoz(sKayit.portre, sKayit.isim)
            || (ilkEser ? gorselZinciriKur(ilkEser, "kart")[0] : "")
            || yedek;
        const sanatciId = Number(sKayit.id || 0) || ("ad_" + trKucuk(sKayit.isim || HEDEF_SANATCI_ADI).replace(/[^a-z0-9çğıöşü]+/gi, "_"));
        const biyoKisa = String(sKayit.biyografi || "").trim().slice(0, 180);
        return {{
            anahtar: "sanatci_" + sanatciId,
            tur: "Sanatçı",
            ad: sKayit.isim || HEDEF_SANATCI_ADI,
            alt_bilgi: sKayit.donem || sKayit.ulke || "Sanatçı",
            yil: sKayit.yasam_yili || "",
            dosya: cozulmusGorsel,
            gorsel: cozulmusGorsel,
            ikon: "👤",
            aciklama: biyoKisa
        }};
    }}

    const eserAd = (ESER && ESER.ad) || "Sanat Eseri";
    const eserSanatci = (ESER && ESER.sanatci) || "Bilinmeyen Sanatçı";
    const eserId = Number((ESER && ESER.id) || 0) || ("ad_" + trKucuk(eserAd).replace(/[^a-z0-9çğıöşü]+/gi, "_"));
    const cozulmusGorsel = gorselZinciriKur(ESER, "kart")[0] || yedek;
    const ilkBolumMetni = Array.isArray(ESER && ESER.yorum_bolumleri) && ESER.yorum_bolumleri.length > 0
        ? String(ESER.yorum_bolumleri[0].metin || "")
        : String((ESER && ESER.yorum_metni) || "");
    return {{
        anahtar: "eser_" + eserId,
        tur: "Eser",
        ad: eserAd,
        alt_bilgi: eserSanatci,
        yil: (ESER && ESER.yil && ESER.yil !== "Tarih belirtilmemiş") ? ESER.yil : "",
        dosya: cozulmusGorsel,
        gorsel: cozulmusGorsel,
        ikon: "🖼️",
        aciklama: ilkBolumMetni.trim().slice(0, 180)
    }};
}}

function favoriDurumunuGuncelle() {{
    const btn = document.getElementById("detayFavoriBtn");
    if (!btn) return;
    const bilgi = favoriKayitBilgisiOlustur();
    const liste = kayitliFavorileriAl();
    const varMi = liste.some(x => x && x.anahtar === bilgi.anahtar);
    btn.textContent = varMi ? "♥" : "♡";
    btn.classList.toggle("aktif", varMi);
    btn.title = varMi ? "Favorilerden Çıkar" : "Favorilere Ekle";
}}

function favoriDegistir() {{
    const bilgi = favoriKayitBilgisiOlustur();
    let liste = kayitliFavorileriAl();
    const mevcutIndex = liste.findIndex(x => x && x.anahtar === bilgi.anahtar);
    if (mevcutIndex >= 0) {{
        liste.splice(mevcutIndex, 1);
    }} else {{
        liste.unshift(bilgi);
    }}
    kayitliFavorileriYaz(liste);
    favoriDurumunuGuncelle();
}}

function sanatciSayfasinaGit(sanatciAdi, geriHedefSayfa = null) {{
    const temizAd = String(sanatciAdi || "").trim();
    if (!temizAd || trKucuk(temizAd) === "bilinmeyen sanatçı") return;

    const kayit = SANATCILAR_HARITA[trKucuk(temizAd)] || {{
        isim: temizAd,
        yasam_yili: "Bilinmiyor",
        ulke: "Bilinmiyor",
        donem: "Bilinmiyor",
        biyografi: "",
        portre: ""
    }};

    const aktifGeriHedef = geriHedefSayfa || GERI_SAYFA || "galeri";

    try {{
        window.parent.localStorage.setItem(GERI_SAYFA_ANAHTARI, aktifGeriHedef);
        if (aktifGeriHedef === "sanatcilar") {{
            window.parent.localStorage.setItem(GERI_DON_ANAHTARI, "1");
        }} else {{
            window.parent.localStorage.removeItem(GERI_DON_ANAHTARI);
        }}
        window.parent.localStorage.setItem("sanat_pusulasi_sanatci_mod_" + AKTIF_KULLANICI, "1");
        window.parent.localStorage.setItem("sanat_pusulasi_secili_sanatci_adi_" + AKTIF_KULLANICI, temizAd);
        window.parent.localStorage.setItem("sanat_pusulasi_secili_sanatci_" + AKTIF_KULLANICI, JSON.stringify(kayit));
        window.parent.localStorage.removeItem("sanat_pusulasi_secili_eser_id_" + AKTIF_KULLANICI);
        window.parent.localStorage.removeItem("sanat_pusulasi_secili_eser_ad_" + AKTIF_KULLANICI);

        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        u.searchParams.delete("gorsel");
        u.searchParams.set("detay", "1");
        u.searchParams.set("sanatci_mod", "1");
        u.searchParams.set("sanatci", temizAd);
        u.searchParams.set("geri", aktifGeriHedef);
        if (aktifGeriHedef === "sanatcilar") {{
            u.searchParams.set("sanatci_geri_don", "1");
        }}
        if (kayit.id) {{
            u.searchParams.set("sanatci_id", String(kayit.id));
        }}
        window.parent.history.replaceState({{}}, "", u.toString());
    }} catch (e) {{}}

    const btn = window.parent.document.querySelector(".st-key-gecis_eser_detay button");
    if (btn) {{
        btn.click();
    }}
    try {{
        window.parent.location.reload();
    }} catch (e) {{}}
}}

function muzeSayfasinaGit(muzeAdi) {{
    const temizMuze = String(muzeAdi || "").trim();
    const eslesen = muzeEslestirJs(temizMuze);
    const hedefAd = eslesen ? String(eslesen.ad || temizMuze) : temizMuze;
    const hedefId = (eslesen && eslesen.id !== undefined && eslesen.id !== null)
        ? String(eslesen.id)
        : "";

    try {{
        window.parent.localStorage.removeItem(GERI_DON_ANAHTARI);
        window.parent.localStorage.setItem(GERI_SAYFA_ANAHTARI, "muzeler");
        window.parent.localStorage.removeItem("sanat_pusulasi_sanatci_mod_" + AKTIF_KULLANICI);
        window.parent.localStorage.removeItem("sanat_pusulasi_secili_eser_id_" + AKTIF_KULLANICI);
        window.parent.localStorage.removeItem("sanat_pusulasi_secili_eser_ad_" + AKTIF_KULLANICI);

        if (eslesen) {{
            if (hedefId) {{
                window.parent.localStorage.setItem("sanat_pusulasi_secili_muze_id_" + AKTIF_KULLANICI, hedefId);
            }}
            window.parent.localStorage.setItem("sanat_pusulasi_hedef_muze_adi_" + AKTIF_KULLANICI, hedefAd);
        }} else {{
            window.parent.localStorage.removeItem("sanat_pusulasi_secili_muze_id_" + AKTIF_KULLANICI);
            window.parent.localStorage.removeItem("sanat_pusulasi_hedef_muze_adi_" + AKTIF_KULLANICI);
        }}
    }} catch (e) {{}}

    try {{
        const parentDoc = window.parent.document;
        const muzeBtn = parentDoc.querySelector(".st-key-gecis_muzeler button");
        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        ["detay", "eser_id", "eser_ad", "sanatci", "sanatci_id", "sanatci_mod", "sanatci_geri_don", "geri", "gorsel", "muze", "muze_id", "muze_adi", "sayfa"].forEach(k => u.searchParams.delete(k));
        if (hedefAd) {{
            u.searchParams.set("muze_adi", hedefAd);
        }}
        if (eslesen && hedefId) {{
            u.searchParams.set("muze_id", hedefId);
        }}
        window.parent.history.replaceState({{}}, "", u.toString());
        if (muzeBtn) {{
            muzeBtn.click();
            return;
        }}
        window.parent.location.assign(u.toString());
        return;
    }} catch (e) {{}}

    try {{
        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        ["detay", "eser_id", "eser_ad", "sanatci", "sanatci_id", "sanatci_mod", "sanatci_geri_don", "geri", "gorsel", "muze", "muze_id", "sayfa"].forEach(k => u.searchParams.delete(k));
        if (hedefAd) u.searchParams.set("muze_adi", hedefAd);
        window.parent.location.assign(u.toString());
    }} catch (e) {{}}
}}

function galeriyeDon() {{
    const sanatciSayfasindanMiGelindi = (GERI_SAYFA === "sanatcilar");

    if (!SANATCI_MODU && sanatciSayfasindanMiGelindi) {{
        const eserSanatci = (ESER && ESER.sanatci) || HEDEF_SANATCI_ADI || "";
        if (eserSanatci && trKucuk(eserSanatci) !== "bilinmeyen sanatçı") {{
            sanatciSayfasinaGit(eserSanatci, "sanatcilar");
            return;
        }}
    }}

    try {{
        if (sanatciSayfasindanMiGelindi) {{
            window.parent.localStorage.setItem(GERI_DON_ANAHTARI, "1");
        }} else {{
            window.parent.localStorage.removeItem(GERI_DON_ANAHTARI);
        }}
        window.parent.localStorage.removeItem(GERI_SAYFA_ANAHTARI);
        window.parent.localStorage.removeItem("sanat_pusulasi_sanatci_mod_" + AKTIF_KULLANICI);
        window.parent.localStorage.removeItem("sanat_pusulasi_secili_sanatci_adi_" + AKTIF_KULLANICI);
        window.parent.localStorage.removeItem("sanat_pusulasi_secili_sanatci_" + AKTIF_KULLANICI);
        window.parent.localStorage.removeItem("sanat_pusulasi_secili_eser_id_" + AKTIF_KULLANICI);
        window.parent.localStorage.removeItem("sanat_pusulasi_secili_eser_ad_" + AKTIF_KULLANICI);
    }} catch (e) {{}}

    try {{
        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        ["detay", "eser_id", "eser_ad", "sanatci", "sanatci_id", "sanatci_mod", "geri", "gorsel"].forEach(k => u.searchParams.delete(k));
        if (sanatciSayfasindanMiGelindi) {{
            u.searchParams.set("sanatci_geri_don", "1");
        }} else {{
            u.searchParams.delete("sanatci_geri_don");
        }}
        window.parent.history.replaceState({{}}, "", u.toString());
    }} catch (e) {{}}

    try {{
        const parentDoc = window.parent.document;
        const hedefBtn = parentDoc.querySelector(".st-key-gecis_" + GERI_SAYFA + " button")
            || parentDoc.querySelector(".st-key-gecis_galeri button");
        if (hedefBtn) {{
            hedefBtn.click();
            return;
        }}
    }} catch (e) {{}}

    try {{
        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        ["detay", "eser_id", "eser_ad", "sanatci", "sanatci_id", "sanatci_mod", "geri", "gorsel"].forEach(k => u.searchParams.delete(k));
        window.parent.location.assign(u.toString());
    }} catch (e) {{
        try {{
            window.parent.history.back();
        }} catch (e2) {{}}
    }}
}}

function metinEsc(str) {{
    return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}}

function zenginAnlatimEki(eserObj) {{
    const ad = (eserObj && eserObj.ad) || "bu tablo";
    const sanatci = (eserObj && eserObj.sanatci) || "sanatçısı";
    const yil = (eserObj && eserObj.yil && eserObj.yil !== "Tarih belirtilmemiş") ? ` (${{eserObj.yil}})` : "";
    const akim = (eserObj && eserObj.akim) ? ` ${{eserObj.akim}} yaklaşımının` : " sahnenin";
    const muze = (eserObj && eserObj.muze && eserObj.muze !== "Bilinmiyor") ? ` Bugün ${{eserObj.muze}} koleksiyonunda yer alan yapıtta,` : " Yapıtta,";
    return `'${{ad}}'${{yil}} tablosunda ${{sanatci}}, sahnedeki biçimleri, ışık-gölge dengesini ve mekân kurgusunu yalnızca görsel bir kayıt gibi değil, duygu ve anlam yüklü bir anlatı olarak kurgular.${{muze}}${{akim}} biçimsel özellikleri sahnenin genel atmosferini güçlendirir.\\n\\nTabloda anlatılmak istenen asıl fikir; ön plan ile arka plan, hareket ile dinginlik ve renk tonları arasındaki ilişki üzerinden izleyicinin dikkatini sahnenin derin anlam katmanına çekmek, bu sahnenin uyandırdığı duygu ve düşünce dünyasını görünür kılmaktır.`;
}}

function altBaslikliYorumHtml(eserObj) {{
    let bolumler = Array.isArray(eserObj && eserObj.yorum_bolumleri) && eserObj.yorum_bolumleri.length > 0
        ? eserObj.yorum_bolumleri.slice()
        : [
            {{
                baslik: "Eser Hakkında ve Bilgi",
                metin: (eserObj && eserObj.yorum_metni) || "Bu eser için henüz yorum eklenmemiş."
            }}
        ];

    const anlatimVarMi = bolumler.some(b => trKucuk(b && b.baslik).includes("anlatılmak isteniyor"));
    if (!anlatimVarMi) {{
        bolumler.push({{
            baslik: "Tabloda Ne Anlatılmak İsteniyor?",
            metin: zenginAnlatimEki(eserObj)
        }});
    }}

    return bolumler.map(b => {{
        const baslikMetin = b.baslik || "Sanat Yorumu";
        let icerikMetin = b.metin || "";
        if (trKucuk(baslikMetin).includes("anlatılmak isteniyor") && icerikMetin.length < 340) {{
            icerikMetin = icerikMetin ? `${{icerikMetin}}\\n\\n${{zenginAnlatimEki(eserObj)}}` : zenginAnlatimEki(eserObj);
        }}
        return `
            <div class="yorum-alt-blok">
                <div class="yorum-alt-baslik">${{metinEsc(baslikMetin)}}</div>
                <div class="yorum-metin">${{metinEsc(icerikMetin)}}</div>
            </div>
        `;
    }}).join("");
}}

function eserAc(id) {{
    const hedef = ESERLER[String(id)];
    if (!hedef) return;
    const profilSayfasindanMi = SANATCI_MODU || (GERI_SAYFA === "sanatcilar");
    const eserGeriHedefi = profilSayfasindanMi ? "sanatcilar" : (GERI_SAYFA || "galeri");

    try {{
        window.parent.localStorage.setItem(GERI_SAYFA_ANAHTARI, eserGeriHedefi);
        if (eserGeriHedefi === "sanatcilar") {{
            window.parent.localStorage.setItem(GERI_DON_ANAHTARI, "1");
        }}
        window.parent.localStorage.removeItem("sanat_pusulasi_sanatci_mod_" + AKTIF_KULLANICI);
        window.parent.localStorage.setItem("sanat_pusulasi_secili_eser_id_" + AKTIF_KULLANICI, String(hedef.id || 0));
        window.parent.localStorage.setItem("sanat_pusulasi_secili_eser_ad_" + AKTIF_KULLANICI, String(hedef.ad || ""));
        if (hedef.sanatci) {{
            window.parent.localStorage.setItem("sanat_pusulasi_secili_sanatci_adi_" + AKTIF_KULLANICI, String(hedef.sanatci));
        }}
        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        u.searchParams.delete("gorsel");
        u.searchParams.delete("sanatci_mod");
        u.searchParams.set("detay", "1");
        u.searchParams.set("eser_id", String(hedef.id || 0));
        u.searchParams.set("eser_ad", String(hedef.ad || ""));
        u.searchParams.set("geri", eserGeriHedefi);
        if (eserGeriHedefi === "sanatcilar") {{
            u.searchParams.set("sanatci_geri_don", "1");
        }}
        if (hedef.sanatci) {{
            u.searchParams.set("sanatci", String(hedef.sanatci));
        }}
        window.parent.history.replaceState({{}}, "", u.toString());
    }} catch (e) {{}}

    const btn = window.parent.document.querySelector(".st-key-gecis_eser_detay button");
    if (btn) {{
        btn.click();
    }}
    try {{
        window.parent.location.reload();
    }} catch (e) {{}}
}}

function sanatciEserleriniCiz(aktifSanatciAdi) {{
    const bolum = document.getElementById("sanatciEserleriBolumu");
    const grid = document.getElementById("sanatciEserleriGrid");
    const baslik = document.getElementById("sanatciEserleriBaslik");

    const ilgiliListe = Object.values(ESERLER).filter(
        x => trKucuk(x.sanatci) === trKucuk(aktifSanatciAdi)
    );

    if (!ilgiliListe || ilgiliListe.length === 0) {{
        bolum.style.display = "none";
        return;
    }}

    bolum.style.display = "block";
    baslik.textContent = `${{aktifSanatciAdi}} — Galerideki Eserleri (${{ilgiliListe.length}})`;
    grid.innerHTML = ilgiliListe.map(es => {{
        const zincir = gorselZinciriKur(es, "kart");
        const gorselHtml = gorselImgHtml(
            zincir,
            es.ad,
            "width:100%;height:100%;object-fit:cover;object-position:center center;display:block;"
        );
        return `
            <div class="galeri-kart" onclick="eserAc(${{es.id}})">
                <div class="altin-cerceve">${{gorselHtml}}</div>
                <div class="galeri-kart-alt">
                    <div class="galeri-eser-ad" title="${{metinEsc(es.ad)}}">${{metinEsc(es.ad)}}</div>
                    <div class="galeri-sanatci-ad" title="${{metinEsc(es.sanatci)}}">${{metinEsc(es.sanatci)}}</div>
                </div>
            </div>
        `;
    }}).join("");
}}

function ekraniDoldur() {{
    const sahne = document.getElementById("gorselSahne");
    const ozetKutusu = document.getElementById("bilgiOzet");
    const hap = document.getElementById("sanatciHap");

    if (SANATCI_MODU && HEDEF_SANATCI_ADI) {{
        const sanatciKayit = SANATCILAR_HARITA[trKucuk(HEDEF_SANATCI_ADI)] || {{
            isim: HEDEF_SANATCI_ADI,
            yasam_yili: "Bilinmiyor",
            ulke: "Bilinmiyor",
            donem: "Bilinmiyor",
            biyografi: "",
            portre: ""
        }};

        const portreSrc = gorselCoz(sanatciKayit.portre, sanatciKayit.isim);
        const ilkEser = Object.values(ESERLER).find(
            x => trKucuk(x.sanatci) === trKucuk(HEDEF_SANATCI_ADI)
        );
        const zincir = [
            ...(portreSrc ? [portreSrc] : []),
            ...(ilkEser ? gorselZinciriKur(ilkEser, "detay") : [])
        ];
        sahne.innerHTML = gorselImgHtml(
            [...new Set(zincir)],
            sanatciKayit.isim,
            "max-width:100%;max-height:580px;width:auto;height:auto;object-fit:contain;display:block;border-radius:10px;"
        );

        document.getElementById("ustBilgi").textContent = sanatciKayit.donem ? `${{sanatciKayit.donem}} • Sanatçı Profili` : "Sanatçı Profili";
        document.getElementById("eserBaslik").textContent = sanatciKayit.isim || HEDEF_SANATCI_ADI;
        hap.textContent = `👤 Sanatçı`;
        hap.classList.remove("tiklanabilir");
        hap.onclick = null;
        document.getElementById("yilBilgi").textContent = sanatciKayit.yasam_yili && sanatciKayit.yasam_yili !== "Bilinmiyor" ? `•  ${{sanatciKayit.yasam_yili}}` : "";

        const satirlar = [];
        satirlar.push(`<div class="bilgi-hucre"><strong>Doğum – Ölüm:</strong> ${{metinEsc(sanatciKayit.yasam_yili || "Bilinmiyor")}}</div>`);
        satirlar.push(`<div class="bilgi-hucre"><strong>Ülke:</strong> ${{metinEsc(sanatciKayit.ulke || "Bilinmiyor")}}</div>`);
        satirlar.push(`<div class="bilgi-hucre"><strong>Dönem / Akım:</strong> ${{metinEsc(sanatciKayit.donem || "Bilinmiyor")}}</div>`);

        ozetKutusu.innerHTML = satirlar.join("");
        ozetKutusu.style.display = "grid";

        let biyoMetni = (sanatciKayit.biyografi || "").trim();
        if (biyoMetni.length < 320) {{
            const ekParca = `${{sanatciKayit.isim}}, ${{sanatciKayit.donem && sanatciKayit.donem !== "Bilinmiyor" ? sanatciKayit.donem + " döneminde " : ""}}ürettiği çalışmalarla biçim, renk, ışık ve anlatım bütünlüğünü bir araya getiren bir sanatçıdır. Eserlerindeki kompozisyon kurgusu ve üslup özellikleri, izleyicinin sahnedeki duygu ve düşünce dünyasını daha yakından kavramasına olanak tanır.`;
            biyoMetni = biyoMetni ? `${{biyoMetni}}\\n\\n${{ekParca}}` : ekParca;
        }}
        document.getElementById("aciklamaBaslik").textContent = "Sanatçı Hakkında";
        document.getElementById("yorumMetni").innerHTML = `
            <div class="yorum-alt-blok">
                <div class="yorum-alt-baslik">Yaşam Öyküsü, Üslubu ve Sanat Tarihindeki Yeri</div>
                <div class="yorum-metin">${{metinEsc(biyoMetni)}}</div>
            </div>
        `;
        sanatciEserleriniCiz(sanatciKayit.isim);
        favoriDurumunuGuncelle();
        return;
    }}

    const zincir = gorselZinciriKur(ESER, "detay");
    sahne.innerHTML = gorselImgHtml(
        zincir,
        ESER.ad,
        "max-width:100%;max-height:580px;width:auto;height:auto;object-fit:contain;display:block;border-radius:10px;"
    );

    document.getElementById("ustBilgi").textContent = ESER.akim ? `${{ESER.akim}} • Sanat Pusulası` : "Sanat Pusulası";
    document.getElementById("eserBaslik").textContent = ESER.ad || "İsimsiz Sanat Eseri";

    const sanatciAdi = ESER.sanatci || "Bilinmeyen Sanatçı";
    hap.textContent = `🎨 ${{sanatciAdi}}`;
    if (trKucuk(sanatciAdi) !== "bilinmeyen sanatçı") {{
        hap.classList.add("tiklanabilir");
        hap.title = `${{sanatciAdi}} sayfasını aç`;
        hap.onclick = function() {{ sanatciSayfasinaGit(sanatciAdi); }};
    }} else {{
        hap.classList.remove("tiklanabilir");
        hap.onclick = null;
    }}

    document.getElementById("yilBilgi").textContent = ESER.yil && ESER.yil !== "Tarih belirtilmemiş" ? `•  ${{ESER.yil}}` : "";

    const satirlar = [];
    if (ESER.akim) satirlar.push(`<div class="bilgi-hucre"><strong>Akım:</strong> ${{metinEsc(ESER.akim)}}</div>`);
    if (ESER.yil) satirlar.push(`<div class="bilgi-hucre"><strong>Yapım Yılı:</strong> ${{metinEsc(ESER.yil)}}</div>`);
    if (ESER.muze) {{
        const muzeTemiz = String(ESER.muze).trim();
        const eslesenMuze = muzeEslestirJs(muzeTemiz);
        const muzeBaslik = eslesenMuze ? `${{muzeTemiz}} müzesini aç` : "Tüm Müzeler sayfasını aç";
        const muzeHtml = trKucuk(muzeTemiz) !== "bilinmiyor"
            ? `<span class="muze-baglanti" title="${{metinEsc(muzeBaslik)}}" onclick="muzeSayfasinaGit(${{metinEsc(JSON.stringify(muzeTemiz))}})">${{metinEsc(muzeTemiz)}}</span>`
            : metinEsc(muzeTemiz);
        satirlar.push(`<div class="bilgi-hucre"><strong>Müze / Koleksiyon:</strong> ${{muzeHtml}}</div>`);
    }}
    if (ESER.teknik) satirlar.push(`<div class="bilgi-hucre"><strong>Teknik:</strong> ${{metinEsc(ESER.teknik)}}</div>`);
    if (ESER.boyut) satirlar.push(`<div class="bilgi-hucre"><strong>Boyut:</strong> ${{metinEsc(ESER.boyut)}}</div>`);

    if (satirlar.length > 0) {{
        ozetKutusu.innerHTML = satirlar.join("");
        ozetKutusu.style.display = "grid";
    }} else {{
        ozetKutusu.style.display = "none";
    }}

    document.getElementById("aciklamaBaslik").textContent = "Sanat Yorumu";
    document.getElementById("yorumMetni").innerHTML = altBaslikliYorumHtml(ESER);
    sanatciEserleriniCiz(ESER.sanatci);
    favoriDurumunuGuncelle();
}}

document.getElementById("geriDonBtn").addEventListener("click", galeriyeDon);
bozukGorselParametresiniTemizle();
ekraniDoldur();
</script>
</body>
</html>
"""

    tahmini_satir = max(1, (len(sanatci_eserleri) + 2) // 3)
    dinamik_yukseklik = 1360 + (tahmini_satir * 290)
    eserler_kb = len(eserler_js.encode("utf-8")) / 1024.0
    html_mb = len(html_icerik.encode("utf-8")) / (1024.0 * 1024.0)
    print(f"Eser detay: ESERLER {eserler_kb:.1f} KB, toplam HTML {html_mb:.2f} MB")
    try:
        components.html(html_icerik, height=dinamik_yukseklik, scrolling=True)
    except Exception as exc:
        st.error(f"Eser detay görünümü yüklenemedi: {exc}")