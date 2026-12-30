import base64
import html
import json
import os
import sqlite3
import streamlit as st
import streamlit.components.v1 as components

KLASOR = os.path.dirname(os.path.abspath(__file__))
VERITABANI_YOLU = os.path.join(KLASOR, "sanat_pusulasi.db")
MUZE_GALERI_HARITASI_YOLU = os.path.join(KLASOR, "muze_galeri_haritasi.json")
STATIC_MUZE_KLASORU = os.path.join(KLASOR, "static", "muzeler")
STATIC_ESER_KLASORU = os.path.join(KLASOR, "static", "eserler")
STATIC_ARKA_KLASORU = os.path.join(KLASOR, "static", "arka")
ARKA_PLAN_DOSYASI = "galeri.png"
VARSAYILAN_GORUNEN_LIMIT = 25
GEMINI_MODEL_ADI = "gemini-3.5-flash-lite"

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

MUZE_GORSEL_DOSYALARI = {
    "louvre": "louvre.jpg",
    "van_gogh": "VanGoghMüzesi.webp",
    "british_museum": "BritishMuseum.avif",
    "prado": "MuseodelPrado.avif",
    "uffizi": "UffiziGalerisi.webp",
    "moma": "MuseumofModernArt.jpg",
    "rijksmuseum": "Rijksmuseum.webp",
    "orsay": "Muséed'Orsay.webp",
    "national_gallery": "TheNationalGallery.webp",
    "met": "MetropolitanMuseumof Art.webp",
    "san_zeno": "BasilicaofSanZeno.webp",
    "messina": "RegionalmuseumofMessina.webp",
    "lacma": "LosAngelesCountySanatMüzesi.webp",
    "abbots_palace": "AbbotspalaceMuseumJacquemart-André....jpg",
    "accademia": "Accademia.jpg",
    "albino_luciani": "AlbinoLucianiDiocesanMuseum.jpg",
    "allentown_art": "AllentownArtMuseum.webp",
    "alte_nationalgalerie": "AlteNationalgalerie.jpg",
    "alte_pinakothek": "AltePinakothek.jpg",
    "andrew_w_mellon": "AndrewW.Melloncollection.jpg",
    "anvers_kraliyet": "AnversKraliyetGüzelSanatlarMüzesi.jpg",
    "art_institute_chicago": "ArtInstituteofChicago.webp",
    "arte_antiga": "ArteAntigaMüzesi.webp",
    "ashmolean": "AshmoleanMüzesi.jpg",
    "asolo_duomo": "AsoloDuomo.webp",
    "assisi_san_francesco": "AssisiliFrancescoBazilikası.webp",
    "belvedere": "AvusturyaBelveredeGalerisi.webp",
    "aziz_john_katedrali": "AzizJohnEsKatedrali.jpg",
    "baltimore_sanat": "BaltimoreSanatMüzesi.jpg",
    "bavarian_state": "BavarianStatePaintingCollections.webp",
    "borghese": "BorgheseGalerisi.webp",
    "boston_guzel_sanatlar": "BostonGüzelSanatlarMüzesi.webp",
    "capitol_muzesi": "CapitolMüzesi.jpeg",
    "christ_church": "ChristChurchPictureGallery.webp",
    "saints_nazarius_celsus": "ChurchofSaintsNazariusandCelsus.jpg",
    "santo_tome": "ChurchofSantoTomé.jpg",
    "citta_di_castello": "CittadiCastelloCommunalArtGallery.webp",
    "citta_della_pieve": "CittàdellaPieveCo-Cathedral.jpg",
    "cleveland_museum": "ClevelandMuseumofArt.webp",
    "conde_museum": "CondéMuseum.webp",
    "courtauld_gallery": "CourtauldGallery.webp",
    "czartoryski_muzesi": "CzartoryskiMüzesi.webp",
    "detroit_institute": "DetroitInstituteofArts.jpg",
    "doge_sarayi": "DocSarayı.webp",
    "doria_pamphilj": "DoriaPamphiljGalerisi.jpg",
    "el_escorial": "ElEscorial.webp",
    "hermitage": "ErmitajMüzesi.webp",
    "exton_hall": "ExtonHall.jpg",
    "finlandiya_ulusal": "FinlandiyaUlusalGalerisi.jpg",
    "fitzwilliam": "FitzwilliamMüzesi.webp",
    "frari_bazilikasi": "FrariSantaMariaGloriosaBazilikası.jpg",
    "frick_collection": "FrickCollection.webp",
    "galleria_marche": "GalleriaNazionaledelleMarche.jpg",
    "galleria_palatina": "GalleriaPalatina.avif",
    "galleria_sicilia": "GalleriaRegionaledellaSicilia.jpg",
    "galleria_arte_moderna_milano": "Galleriad'ArteModernadiMilano.jpg",
    "galleria_nazionale_parma": "GallerianazionalediParma.jpg",
    "gemaldegalerie": "Gemäldegalerie.jpg",
    "gent_guzel_sanatlar": "GentGüzelSanatlarMüzesi.jpg",
    "gonzaga_collection": "Gonzagacollection.jpg",
    "granada_kraliyet_sapeli": "GranadaKraliyetŞapeli.webp",
    "grimani_santa_maria_formosa": "GrimanidiSantaMariaFormosaSarayı.webp",
    "groeningemuseum": "Groeningemuseum.jpg",
    "budapeste_guzel_sanatlar": "GüzelSanatlarMüzesi(Budapeşte).jpg",
    "heritage_malta": "HeritageMalta.jpg",
    "herzog_anton_ulrich": "HerzogAntonUlrichMuseum.webp",
    "huntington_kutuphanesi": "HuntingtonKütüphanesi.jpg",
    "j_paul_getty": "JPaulGettyMüzesi.webp",
    "keble_kolej_oxford": "KebleKolejOxford.webp",
    "kelvingrove": "KelvingroveSanatGalerisiveMüzesi.webp",
    "kimbell_sanat": "KimbellSanatMüzesi.jpg",
    "krakow_ulusal": "KrakowUlusalMüzesi.webp",
    "kralice_sofia": "KraliçeSofiaUlusalSanatMüzesi.jpg",
    "kroller_muller": "KröllerMüllerMüzesi.jpg",
    "kunsthalle_hamburg": "KunsthalleHamburg.webp",
    "kunsthistorisches": "KunsthistorischesMuseum.jpg",
    "kunstmuseum_basel": "KunstmuseumBasel.webp",
    "lady_lever": "LadyLeverSanatGalerisi.webp",
    "lazaro_galdiano": "LazaroGaldianoMüzesi.jpg",
    "leopold_muzesi": "LeopoldMüzesi.webp",
    "ludovisi_villasi": "LudovisiVillası.jpg",
    "lyon_guzel_sanatlar": "LyonGüzelSanatlarMüzesi.jpg",
    "macerata_musei": "MacerataMusei.jpg",
    "manchester_sanat": "ManchesterSanatGalerisi.jpg",
    "masaccio_museum": "MasaccioMuseum.webp",
    "minneapolis_institute": "MinneapolisInstituteofArt.jpg",
    "munich_central_collecting": "MunichCentralCollectingPoint.jpg",
    "museo_correr": "MuseoCorrer.avif",
    "museo_poldi_pezzoli": "MuseoPoldiPezzoli.jpg",
    "museo_arte_de_ponce": "MuseodeArtedePonce.jpg",
    "museo_degli_innocenti": "MuseodegliInnocenti.jpg",
    "museo_capodimonte": "MuseodiCapodimonte.webp",
    "museo_diocesano_santo_stefano": "MuseodiocesanodiSantoStefanoal Ponte....jpg",
    "museum_der_bildenden_kunste": "MuseumderbildendenKünste.jpg",
    "museum_of_montserrat": "MuseumofMontserrat.jpg",
    "marmottan_monet": "MuséeMarmottanMonet.jpg",
    "beaux_arts_de_rouen": "MuséedesBeauxArtsdeRouen.webp",
    "petit_palais": "MuséeduPetitPalais.webp",
    "nancy_guzel_sanatlar": "NancyGüzelSanatlarMüzesi.webp",
    "napoli_katedrali": "NapoliKatedrali.jpg",
    "tr_adana": "AdanaMüzesi.png",
    "tr_adiyaman": "AdıyamanMüzesi.jpg",
    "tr_afyon": "AfyonkarahisarArkeolojiMüzesi.jpg",
    "tr_agri": "İshakPaşaSarayıveÇevreMüzesi.jpg",
    "tr_amasya": "AmasyaArkeolojiveMumyalarMüzesi.webp",
    "tr_ankara_am": "AnadoluMedeniyetleriMüzesi.jpg",
    "tr_ankara_rh": "AnkaraDevletResimveHeykelMüzesi.jpg",
    "tr_antalya": "AntalyaMüzesi.jpg",
    "tr_artvin": "ArtvinKültürveTarihMüzesi.jpg",
    "tr_aydin": "AydınArkeolojiMüzesi.jpg",
    "tr_balikesir": "BalıkesirKuvayıMilliyeMüzesi.jpg",
    "tr_bartin": "AmasraMüzesi.jpg",
    "tr_batman": "BatmanMüzesi.jpg",
    "tr_bayburt": "BaksıMüzesi.webp",
    "tr_bilecik": "BilecikYaşayanŞehirMüzesi.jpg",
    "tr_bitlis": "BitlisEtnografyaMüzesi.jpg",
    "tr_bolu": "BoluMüzesi.avif",
    "tr_burdur": "BurdurArkeolojiMüzesi.webp",
    "tr_bursa": "BursaResimveHeykelMüzesi.jpg",
    "tr_canakkale": "CanakkaleDenizMüzesi.jpg",
    "tr_corum": "ÇorumArkeolojiMüzesi.jpg",
    "tr_denizli": "HierapolisArkeolojiMüzesi.webp",
    "tr_diyarbakir": "DiyarbakırİçkaleMüzeKompleksi.webp",
    "tr_edirne": "EdirneSultanII.BayezidKülliyesiSağlıkMüz...webp",
    "tr_elazig": "ElazığArkeolojiveEtnografyaMüzesi.jpg",
    "tr_erzincan": "ErzincanBakırveKültürMüzesi.jpg",
    "tr_erzurum": "ErzurumMüzesi.jpg",
    "tr_eskisehir": "OdunpazarıModernMüze.webp",
    "tr_gaziantep": "ZeugmaMozaikMüzesi.jpg",
    "tr_hakkari": "HakkariTasHeykellerMüzesi.jpg",
    "tr_hatay": "HatayArkeolojiMüzesi.jpg",
    "istanbul_resim_heykel": "İstanbulResimveHeykelMüzesi.jpg",
    "istanbul_modern": "İstanbulModern.jpg",
    "tr_izmir_arkeoloji": "İzmirArkeolojiMüzesi.jpg",
    "tr_izmir_arkas": "ArkasSanatMerkezi.webp",
    "tr_kahramanmaras": "KahramanmarasArkeolojiMüzesi.jpg",
    "tr_karabuk": "SafranboluKentTarihiMüzesi.jpg",
    "tr_karaman": "KaramanMüzesi.jpg",
    "tr_kars": "KarsArkeolojiveEtnografyaMüzesi.jpg",
    "tr_kastamonu": "KastamonuKentTarihiMüzesi.webp",
    "tr_kayseri": "KayseriSelçukluUygarlığıMüzesi.jpg",
    "tr_kirikkale": "KırıkkaleMKESanayiveSilah Müzesi.jpg",
    "tr_kirklareli": "KırklareliMüzesi.jpg",
    "tr_kirsehir": "KırsehirNesetErtasKültürveSanatMüzesi.jpg",
    "tr_kilis": "KilisMüzesi.jpg",
    "tr_kocaeli": "KocaeliSEKAkağitMüzesi.webp",
    "tr_konya": "KonyaKaratayMedresesiCiniEserlerMügesi.jpg",
    "tr_kutahya": "KütahyaCiniMüzesi.webp",
    "tr_malatya": "ArslantepeÖrenYeriveMüzesi.jpg",
    "tr_manisa": "ManisaMüzesi.jpg",
    "tr_mardin": "MardinMüzesi.webp",
    "tr_mersin": "MersinMüzesi.webp",
    "tr_mugla": "BodrumSualtıArkeolojiMüzesi.jpeg",
    "tr_mus": "MuşKentMüzesi.jpg",
    "tr_nevsehir": "GöremeAçıkHavaMüzesi.jpg",
    "tr_nigde": "NiğdeMüzesi.jpeg",
    "tr_ordu": "OrduPaşaoğluKonağiveEtnografyaMüzesi.webp",
    "tr_osmaniye": "KaratepeAslantaşAçıkHavaMüzesi.jpg",
    "tr_rize": "RizeAtatürkEviMüzesi.webp",
    "tr_sakarya": "SakaryaİlKültürveTarihMüzesi.jpg",
    "tr_samsun": "SamsunArkeolojiveEtnografyaMüzesi.jpg",
    "tr_siirt": "SiirtKültürveSanatEviMüzesi.jpg",
    "tr_sinop": "sinopMüzesi.jpg",
    "tr_sivas": "SivasAtatürkKongreveEtnografyaMüzesi.j...jpg",
    "tr_sanliurfa": "ŞanlıurfaArkeolojiMüzesi.jpg",
    "tr_sirnak": "ŞırnakKültürveTarihEvi.jpg",
    "tr_tekirdag": "TekirdağRakocziMüzesi.jpg",
    "tr_tokat": "TokatLatifoğluKonağıMüzesi.jpg",
    "tr_trabzon": "TrabzonMüzesi.jpg",
    "tr_tunceli": "TunceliMüzesi.webp",
    "tr_usak": "UşakArkeolojiMüzesi.jpg",
    "tr_van": "VanMüzesi.webp",
    "tr_yalova": "YalovaYürüyenKöşkMüzesi.jpg",
    "tr_yozgat": "YozgatMüzesi.jpg",
    "tr_zonguldak": "ZonguldakMadenMüzesi.jpg",
}

HARIC_TUTULAN_MUZELER = {
    "bilinmiyor", "bilinmeyen", "unknown", "diger", "diğer",
    "i. francois", "i. françoi̇s", "francois i", "francis i",
    "johann wilhelm, elector palatine", "johann wilhelm elector palatine",
    "centre for old arts 't vliegend peert", "centre for old arts t vliegend peert",
    "'t vliegend peert", "t vliegend peert",
    "galleria nazionale dell'umbria", "galleria nazionale dell umbria",
}

ONCELIKLI_ANA_MUZELER = {
    "louvre", "van_gogh", "british_museum", "prado", "uffizi",
    "moma", "rijksmuseum", "orsay", "national_gallery", "met",
}

MUZE_ES_ANLAMLAR = {
    "louvre": ["louvre", "louvre muzesi", "musee du louvre"],
    "van_gogh": ["van gogh", "van gogh muzesi", "van gogh museum", "van goh", "van goh muzesi"],
    "british_museum": ["british museum", "ingiliz muzesi"],
    "prado": ["prado", "museo del prado", "prado muzesi"],
    "uffizi": ["uffizi", "uffizi galerisi", "galleria degli uffizi"],
    "moma": ["moma", "museum of modern art", "modern sanat muzesi"],
    "rijksmuseum": ["rijksmuseum", "devlet muzesi amsterdam"],
    "orsay": ["orsay", "musee d'orsay", "musee d orsay", "orsay muzesi"],
    "national_gallery": ["the national gallery", "national gallery", "national gallery londra"],
    "met": ["metropolitan museum of art", "metropolitan sanat muzesi", "the met"],
}

TUM_ILLER_81 = [
    "Adana", "Adıyaman", "Afyonkarahisar", "Ağrı", "Aksaray", "Amasya", "Ankara", "Antalya",
    "Ardahan", "Artvin", "Aydın", "Balıkesir", "Bartın", "Batman", "Bayburt", "Bilecik",
    "Bingöl", "Bitlis", "Bolu", "Burdur", "Bursa", "Çanakkale", "Çankırı", "Çorum",
    "Denizli", "Diyarbakır", "Düzce", "Edirne", "Elazığ", "Erzincan", "Erzurum", "Eskişehir",
    "Gaziantep", "Giresun", "Gümüşhane", "Hakkari", "Hatay", "Iğdır", "Isparta", "İstanbul",
    "İzmir", "Kahramanmaraş", "Karabük", "Karaman", "Kars", "Kastamonu", "Kayseri", "Kilis",
    "Kırıkkale", "Kırklareli", "Kırşehir", "Kocaeli", "Konya", "Kütahya", "Malatya", "Manisa",
    "Mardin", "Mersin", "Muğla", "Muş", "Nevşehir", "Niğde", "Ordu", "Osmaniye",
    "Rize", "Sakarya", "Samsun", "Siirt", "Sinop", "Sivas", "Şanlıurfa", "Şırnak",
    "Tekirdağ", "Tokat", "Trabzon", "Tunceli", "Uşak", "Van", "Yalova", "Yozgat",
    "Zonguldak",
]

TURKIYE_MUZELERI = [
    {"id": "tr_adana", "ad": "Adana Müzesi", "sehir": "Adana", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1924", "ziyaretci": "~120.000 / yıl", "gercek_eser_sayisi": "~15.000+ Eser", "detay_yazi": "1924 yılında kurulan Adana Müzesi, Çukurova'nın Neolitik çağdan Roma, Bizans ve İslam dönemine uzanan arkeolojik ve etnografik mirasını sergiler. Bölgesel uygarlıkların maddi kültürünü ve taş-seramik işçiliğini tek çatı altında görünür kılar."},
    {"id": "tr_adiyaman", "ad": "Adıyaman Müzesi", "sehir": "Adıyaman", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1978", "ziyaretci": "~85.000 / yıl", "gercek_eser_sayisi": "~22.000+ Eser", "detay_yazi": "1978'de açılan Adıyaman Müzesi, Kommagene Krallığı ve çevre höyüklerden çıkarılan arkeolojik eserler ve sikkelerle bölge tarihini aktarır. Doğu ve Batı kültürlerinin kesişimindeki görsel ve tarihsel mirası anlamlandırmaya katkı sunar."},
    {"id": "tr_afyon", "ad": "Afyonkarahisar Arkeoloji Müzesi", "sehir": "Afyonkarahisar", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1933", "ziyaretci": "~95.000 / yıl", "gercek_eser_sayisi": "~40.000+ Eser", "detay_yazi": "1933'te temelleri atılan müze; Frig uygarlığına ait eserler ile Roma döneminin mermer lahit ve heykel koleksiyonlarını barındırır. Antik heykeltraşlık geleneğinin İç Batı Anadolu'daki sürekliliğini izlemeye olanak tanır."},
    {"id": "tr_agri", "ad": "İshak Paşa Sarayı ve Çevre Müzesi", "sehir": "Ağrı", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏰", "oncelik": 50, "kurulus": "1784", "ziyaretci": "~250.000 / yıl", "gercek_eser_sayisi": "Anıtsal Saray ve Çevre Koleksiyonu", "detay_yazi": "Doğubayazıt yakınlarında inşa edilen İshak Paşa Sarayı, Osmanlı taş işçiliği, divan ve harem bölümleriyle Doğu Anadolu'nun en önemli tarihi yapılarındandır. Mimari bezeme, kabartma ve mekân kurgusuyla geç dönem Osmanlı sanatının özgün bir örneğini oluşturur."},
    {"id": "tr_amasya", "ad": "Amasya Arkeoloji ve Mumyalar Müzesi", "sehir": "Amasya", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1925", "ziyaretci": "~140.000 / yıl", "gercek_eser_sayisi": "~23.000+ Eser", "detay_yazi": "1925'te kurulan müze, Tunç Çağı'ndan Osmanlı'ya uzanan arkeolojik eserlerin yanı sıra İlhanlı dönemine ait mumyalarıyla dikkat çeker. Farklı çağların defin geleneklerini, el sanatlarını ve bölgesel tarihi bir arada sunar."},
    {"id": "tr_ankara_am", "ad": "Anadolu Medeniyetleri Müzesi", "sehir": "Ankara", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 20, "kurulus": "1921", "ziyaretci": "~450.000 / yıl", "gercek_eser_sayisi": "~200.000+ Eser", "detay_yazi": "Ankara Kalesi eteğinde yer alan müze, Paleolitik Çağ'dan günümüze Anadolu uygarlıklarını kronolojik düzende sunan uluslararası öneme sahip bir arkeoloji müzesidir. Hitit, Frig ve Urartu sanatının simgesel yapıtlarıyla Anadolu sanat tarihinin temel taşlarını birleştirir."},
    {"id": "tr_ankara_rh", "ad": "Ankara Devlet Resim ve Heykel Müzesi", "sehir": "Ankara", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🎨", "oncelik": 45, "kurulus": "1980", "ziyaretci": "~90.000 / yıl", "gercek_eser_sayisi": "~10.000+ Eser", "detay_yazi": "Mimar Arif Hikmet Koyunoğlu imzalı binada hizmet veren müze, 19. yüzyıl sonundan Cumhuriyet dönemine Türk resim ve heykel sanatını sergiler. Modern Türk plastik sanatlarının kurumsal gelişimini ve kuşaklar arası üslup dönüşümlerini belgeler."},
    {"id": "tr_antalya", "ad": "Antalya Müzesi", "sehir": "Antalya", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 35, "kurulus": "1922", "ziyaretci": "~500.000 / yıl", "gercek_eser_sayisi": "~30.000+ Eser", "detay_yazi": "1922'de kurulan Antalya Müzesi, Likya, Pamfilya ve Pisidia antik kentlerinden çıkarılan heykel ve lahit koleksiyonlarıyla Akdeniz arkeolojisinin başlıca merkezlerindendir. Antik Roma heykel sanatının anıtsal örneklerini geniş ve bütüncül bir seçkiyle sunar."},
    {"id": "tr_artvin", "ad": "Artvin Kültür ve Tarih Müzesi", "sehir": "Artvin", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 60, "kurulus": "Yerel Müze", "ziyaretci": "~30.000 / yıl", "gercek_eser_sayisi": "~1.500+ Eser", "detay_yazi": "Artvin ve Çoruh Vadisi çevresinin yöresel el sanatlarını, gündelik yaşam objelerini ve yerel tarih mirasını bir araya getirir. Dağlık coğrafyanın zanaat bilgisini ve kültürel sürekliliğini korur."},
    {"id": "tr_aydin", "ad": "Aydın Arkeoloji Müzesi", "sehir": "Aydın", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1959", "ziyaretci": "~75.000 / yıl", "gercek_eser_sayisi": "~35.000+ Eser", "detay_yazi": "Büyük Menderes Havzası'ndaki antik kentlerden elde edilen Hellenistik ve Roma dönemi heykel, kabartma ve seramik eserlerini sergiler. İyon ve Batı Anadolu kent kültürlerinin görsel mirasını yansıtır."},
    {"id": "tr_balikesir", "ad": "Balıkesir Kuvayı Milliye Müzesi", "sehir": "Balıkesir", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1996", "ziyaretci": "~70.000 / yıl", "gercek_eser_sayisi": "~2.000+ Eser", "detay_yazi": "Balıkesir Kongreleri'nin toplandığı tarihi yapıda yer alan müze, Milli Mücadele dönemine ait belge, fotoğraf ve objeleri korur. Yakın tarihin toplumsal ve siyasal belleğini somut tanıklıklarla aktarır."},
    {"id": "tr_bartin", "ad": "Amasra Müzesi", "sehir": "Bartın", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1982", "ziyaretci": "~65.000 / yıl", "gercek_eser_sayisi": "~2.500+ Eser", "detay_yazi": "Amasra'nın Hellenistik, Roma, Bizans, Ceneviz ve Osmanlı dönemlerine ait arkeolojik buluntularıyla bölge etnografyasını sunar. Karadeniz kıyısındaki liman kültürünün çok katmanlı tarihini görünür kılar."},
    {"id": "tr_batman", "ad": "Batman Müzesi", "sehir": "Batman", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "2010", "ziyaretci": "~60.000 / yıl", "gercek_eser_sayisi": "~12.000+ Eser", "detay_yazi": "2010 yılında açılan Batman Müzesi, Dicle Vadisi ve Hasankeyf çevresindeki kazılardan çıkarılan tarih öncesi ve tarihi dönem eserlerini sergiler. Mezopotamya ve Anadolu etkileşimlerini yansıtan geniş bir arkeolojik seçki sunar."},
    {"id": "tr_bayburt", "ad": "Baksı Müzesi", "sehir": "Bayburt", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🎨", "oncelik": 45, "kurulus": "2010", "ziyaretci": "~55.000 / yıl", "gercek_eser_sayisi": "~1.000+ Eser", "detay_yazi": "Bayburt'un Bayraktar Köyü'nde kurulan Baksı Müzesi, çağdaş sanat eserleriyle geleneksel Anadolu el sanatları ve dokumalarını buluşturur. Çağdaş plastik arayışlarla yerel zanaat geleneği arasında özgün bir diyalog kurar."},
    {"id": "tr_bilecik", "ad": "Bilecik Yaşayan Şehir Müzesi", "sehir": "Bilecik", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "2012", "ziyaretci": "~50.000 / yıl", "gercek_eser_sayisi": "~1.200+ Eser", "detay_yazi": "Bilecik'in kuruluş ve kurtuluş dönemlerindeki toplumsal yaşamını, zanaatlarını ve yerel tarihini canlandırmalarla aktarır. Kentin gündelik yaşam ve üretim kültürünü ziyaretçiye doğrudan hissettirir."},
    {"id": "tr_bitlis", "ad": "Bitlis Etnografya Müzesi", "sehir": "Bitlis", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1982", "ziyaretci": "~35.000 / yıl", "gercek_eser_sayisi": "~2.000+ Eser", "detay_yazi": "Bitlis ve çevresinin dokuma, bakır işçiliği, silah ve yöresel giysi koleksiyonlarıyla bölge etnografyasını sergiler. Geleneksel el sanatlarındaki bezeme ve malzeme ustalığını korur."},
    {"id": "tr_bolu", "ad": "Bolu Müzesi", "sehir": "Bolu", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1981", "ziyaretci": "~60.000 / yıl", "gercek_eser_sayisi": "~3.500+ Eser", "detay_yazi": "Bolu ve çevresinin Bithynia döneminden Osmanlı'ya uzanan arkeolojik eserlerini ve yerel kültür koleksiyonunu sunar. Bölgenin tarihsel ve etnografik geçişlerini derli toplu bir bütünlük içinde gösterir."},
    {"id": "tr_burdur", "ad": "Burdur Arkeoloji Müzesi", "sehir": "Burdur", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1969", "ziyaretci": "~80.000 / yıl", "gercek_eser_sayisi": "~50.000+ Eser", "detay_yazi": "1969'da kurulan müze; Hacılar, Sagalassos ve Kibyra gibi antik yerleşimlerden çıkarılan heykel ve kabartmalarla öne çıkar. Göller Yöresi'nin tarih öncesi seramiklerinden İmparatorluk dönemi heykellerine geniş bir yelpaze sunar."},
    {"id": "tr_bursa", "ad": "Bursa Resim ve Heykel Müzesi", "sehir": "Bursa", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🎨", "oncelik": 50, "kurulus": "2010", "ziyaretci": "~75.000 / yıl", "gercek_eser_sayisi": "~1.000+ Eser", "detay_yazi": "Kültürpark içinde yer alan müze, Türk resim ve heykel sanatından klasik ve çağdaş yapıtları izleyiciyle buluşturur. Farklı dönemlerden Türk sanatçıların tuval ve heykel çalışmalarını bir arada sunar."},
    {"id": "tr_canakkale", "ad": "Çanakkale Deniz Müzesi", "sehir": "Çanakkale", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "⚓", "oncelik": 45, "kurulus": "1982", "ziyaretci": "~320.000 / yıl", "gercek_eser_sayisi": "~3.000+ Eser", "detay_yazi": "Çanakkale Boğazı'nın savunma tarihini ve denizcilik mirasını tarihi objeler, haritalar ve belgelerle aktarır. Deniz savaşları ve kıyı savunmasına ilişkin zengin tarihsel ve görsel belgeler barındırır."},
    {"id": "tr_cankiri", "ad": "Çankırı Tuz Mağarası Yer Altı Müzesi", "sehir": "Çankırı", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "2015", "ziyaretci": "~150.000 / yıl", "gercek_eser_sayisi": "Yer Altı Heykel ve Galeri Alanı", "detay_yazi": "Doğal kaya tuzu yataklarının içinde oluşturulan müze, tuzdan heykeller ve galerilerle özgün bir yer altı sergi alanı sunar. Jeolojik dokuyu heykelsi müdahalelerle birleştirerek sıra dışı bir mekân deneyimi yaratır."},
    {"id": "tr_corum", "ad": "Çorum Arkeoloji Müzesi", "sehir": "Çorum", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1968", "ziyaretci": "~70.000 / yıl", "gercek_eser_sayisi": "~28.000+ Eser", "detay_yazi": "Hattuşa ve Alacahöyük başta olmak üzere bölgedeki kazılardan elde edilen Hitit ve diğer dönem eserlerini sergiler. Tunç Çağı Anadolu uygarlıklarının dinsel, siyasi ve sanatsal üretimini aydınlatır."},
    {"id": "tr_denizli", "ad": "Hierapolis Arkeoloji Müzesi", "sehir": "Denizli", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 45, "kurulus": "1984", "ziyaretci": "~400.000 / yıl", "gercek_eser_sayisi": "~12.000+ Eser", "detay_yazi": "Pamukkale Hierapolis Antik Kenti hamam yapısında yer alan müze, tiyatro frizleri, heykeller ve lahitleri sergiler. Antik kentin mimari kabartma ve heykel mirasını kendi tarihsel bağlamı içinde sunar."},
    {"id": "tr_diyarbakir", "ad": "Diyarbakır İçkale Müze Kompleksi", "sehir": "Diyarbakır", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 45, "kurulus": "1934", "ziyaretci": "~110.000 / yıl", "gercek_eser_sayisi": "~30.000+ Eser", "detay_yazi": "İçkale yerleşkesinde konumlanan müze kompleksi, Neolitik dönemden Artuklu ve Osmanlı dönemine uzanan buluntuları barındırır. Diyarbakır'ın çok kültürlü tarihini arkeolojik ve etnografik katmanlarıyla ortaya koyar."},
    {"id": "tr_duzce", "ad": "Konuralp Müzesi", "sehir": "Düzce", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1994", "ziyaretci": "~55.000 / yıl", "gercek_eser_sayisi": "~4.000+ Eser", "detay_yazi": "Antik Prusias ad Hypium kentinde yer alan müze, Roma dönemine ait heykeller, lahitler, yazıtlar ve sikkeler sergiler. Batı Karadeniz'deki antik kent yaşamının görsel ve epigrafik izlerini taşır."},
    {"id": "tr_edirne", "ad": "Edirne Sultan II. Bayezid Külliyesi Sağlık Müzesi", "sehir": "Edirne", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 45, "kurulus": "1997", "ziyaretci": "~180.000 / yıl", "gercek_eser_sayisi": "~2.000+ Eser", "detay_yazi": "15. yüzyıl Osmanlı külliyesinin darüşşifa bölümünde hizmet veren müze, Osmanlı tıp ve tedavi tarihini canlandırmalarla anlatır. Şifa geleneğinin mimari ve kültürel boyutunu anlaşılır kılar."},
    {"id": "tr_elazig", "ad": "Elazığ Arkeoloji ve Etnografya Müzesi", "sehir": "Elazığ", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1965", "ziyaretci": "~50.000 / yıl", "gercek_eser_sayisi": "~15.000+ Eser", "detay_yazi": "Harput ve çevre kazılardan çıkarılan arkeolojik eserlerle Yukarı Fırat havzasının etnografik koleksiyonunu bir araya getirir. Bölgenin antik ve geleneksel kültür birikimini sergiler."},
    {"id": "tr_erzincan", "ad": "Erzincan Bakır ve Kültür Müzesi", "sehir": "Erzincan", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "Yerel Müze", "ziyaretci": "~40.000 / yıl", "gercek_eser_sayisi": "~1.000+ Eser", "detay_yazi": "Erzincan'ın geleneksel bakır işlemeciliği geleneğini, zanaatlarını ve yerel kültürel mirasını tanıtır. El işçiliğinin estetik ve zanaatkarlık boyutunu ön plana çıkarır."},
    {"id": "tr_erzurum", "ad": "Erzurum Müzesi", "sehir": "Erzurum", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1947", "ziyaretci": "~75.000 / yıl", "gercek_eser_sayisi": "~20.000+ Eser", "detay_yazi": "1947'de kurulan müze; Urartu, Saltuklu, İlhanlı ve Osmanlı dönemlerine ait arkeolojik ve etnografik eserler sergiler. Doğu Anadolu'nun yüksek plato kültürünü ve tarihsel çeşitliliğini yansıtır."},
    {"id": "tr_eskisehir", "ad": "Odunpazarı Modern Müze (OMM)", "sehir": "Eskişehir", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🎨", "oncelik": 45, "kurulus": "2019", "ziyaretci": "~220.000 / yıl", "gercek_eser_sayisi": "~1.000+ Eser", "detay_yazi": "Odunpazarı'nda yer alan OMM, ulusal ve uluslararası sanatçıların modern ve çağdaş eserlerine ev sahipliği yapar. Çağdaş sanat üretimlerini çağdaş mimari bir mekânda izleyiciyle buluşturur."},
    {"id": "tr_gaziantep", "ad": "Zeugma Mozaik Müzesi", "sehir": "Gaziantep", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 35, "kurulus": "2011", "ziyaretci": "~420.000 / yıl", "gercek_eser_sayisi": "~2.500+ Eser (Mozaik ve Arkeoloji)", "detay_yazi": "Antik Zeugma kentinden çıkarılan Roma mozaikleri ve heykelleriyle dünyanın en önemli mozaik müzelerinden biridir. Antik mozaik sanatının renk, desen ve anlatı gücünü olağanüstü bir ölçekte sunar."},
    {"id": "tr_giresun", "ad": "Giresun Müzesi", "sehir": "Giresun", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1988", "ziyaretci": "~45.000 / yıl", "gercek_eser_sayisi": "~2.000+ Eser", "detay_yazi": "Tarihi kilise yapısında hizmet veren Giresun Müzesi, Doğu Karadeniz'in arkeolojik ve etnografik mirasını sergiler. Mimari geçmişi ile bölgesel kültür varlıklarını bir araya getirir."},
    {"id": "tr_gumushane", "ad": "Gümüşhane Kent ve Kültür Müzesi", "sehir": "Gümüşhane", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "Yerel Müze", "ziyaretci": "~35.000 / yıl", "gercek_eser_sayisi": "~1.000+ Eser", "detay_yazi": "Gümüşhane'nin konak kültürü, madencilik geçmişi ve yerel yaşam mirasına dair seçkin eserler sunar. Kentin sosyal tarihini ve geleneksel yaşam alışkanlıklarını aktarır."},
    {"id": "tr_hakkari", "ad": "Hakkari Taş Heykeller Müzesi", "sehir": "Hakkari", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🗿", "oncelik": 50, "kurulus": "2018", "ziyaretci": "~25.000 / yıl", "gercek_eser_sayisi": "13+ Anıtsal Taş Heykel ve Buluntu", "detay_yazi": "MÖ 2. binyıla tarihlenen taş stelleri ve kabartmalarıyla Anadolu'nun erken anıtsal taş sanatını sergiler. Erken dönem figüratif taş işçiliğinin nadir ve güçlü örneklerini korur."},
    {"id": "tr_hatay", "ad": "Hatay Arkeoloji Müzesi", "sehir": "Hatay", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 40, "kurulus": "1939", "ziyaretci": "~160.000 / yıl", "gercek_eser_sayisi": "~35.000+ Eser", "detay_yazi": "Antakya ve çevresinin zengin mozaik koleksiyonu ile Hitit, Hellenistik, Roma, Bizans ve İslam dönemi eserlerini barındırır. Doğu Akdeniz'in antik mozaik ve heykel mirasını öne çıkarır."},
    {"id": "tr_isparta", "ad": "Isparta Müzesi", "sehir": "Isparta", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1934", "ziyaretci": "~55.000 / yıl", "gercek_eser_sayisi": "~15.000+ Eser", "detay_yazi": "Pisidia antik kentlerinden elde edilen arkeolojik eserlerle Isparta'nın halı ve dokuma kültürünü birleştirir. Antik kent buluntularını geleneksel dokuma sanatıyla tamamlar."},
    {"id": "istanbul_resim_heykel", "ad": "İstanbul Resim ve Heykel Müzesi", "sehir": "İstanbul", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 30, "kurulus": "1937", "ziyaretci": "~190.000 / yıl", "gercek_eser_sayisi": "~12.000+ Eser", "detay_yazi": "1937 yılında kurulan müze, Türk resim ve heykel sanatının en kapsamlı koleksiyon ve arşivlerinden birine sahiptir. Osmanlı son döneminden günümüze Türk plastik sanatlarının temel serüvenini izlemeye imkân verir."},
    {"id": "istanbul_modern", "ad": "İstanbul Modern", "sehir": "İstanbul", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 25, "kurulus": "2004", "ziyaretci": "~550.000 / yıl", "gercek_eser_sayisi": "~4.000+ Eser", "detay_yazi": "Karaköy'de bulunan İstanbul Modern, Türkiye'nin ilk modern ve çağdaş sanat müzesidir; resim, heykel, fotoğraf ve tasarım sergileri sunar. Türkiye ve dünyadan modern ve çağdaş sanat pratiklerini görünür kılar."},
    {"id": "tr_izmir_arkeoloji", "ad": "İzmir Arkeoloji Müzesi", "sehir": "İzmir", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 45, "kurulus": "1927", "ziyaretci": "~130.000 / yıl", "gercek_eser_sayisi": "~45.000+ Eser", "detay_yazi": "Batı Anadolu'daki antik kentlerden çıkarılan heykel, seramik, sikke ve cam eserlerle Ege arkeolojisini yansıtır. Antik Ege'nin sanatsal ve ticari ağlarını yansıtan zengin koleksiyonlar barındırır."},
    {"id": "tr_izmir_arkas", "ad": "Arkas Sanat Merkezi", "sehir": "İzmir", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🖼️", "oncelik": 45, "kurulus": "2011", "ziyaretci": "~250.000 / yıl", "gercek_eser_sayisi": "~2.500+ Eser", "detay_yazi": "Alsancak'taki tarihi binada faaliyet gösteren merkez, resim sanatı odağında tematik sergiler ve yayınlar düzenler. Farklı dönem ve coğrafyalardan resim sanatını nitelikli tematik seçkilerle sunar."},
    {"id": "tr_kahramanmaras", "ad": "Kahramanmaraş Arkeoloji Müzesi", "sehir": "Kahramanmaraş", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1961", "ziyaretci": "~95.000 / yıl", "gercek_eser_sayisi": "~25.000+ Eser", "detay_yazi": "Geç Hitit dönemine ait kabartmalar ve çevre höyüklerden gelen buluntularla bölge tarihini sergiler. Anadolu ile Suriye-Mezopotamya arasındaki Geç Hitit sanat geleneğini temsil eder."},
    {"id": "tr_karabuk", "ad": "Safranbolu Kent Tarihi Müzesi", "sehir": "Karabük", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "2006", "ziyaretci": "~135.000 / yıl", "gercek_eser_sayisi": "~2.000+ Eser", "detay_yazi": "Safranbolu'nun konak mimarisini, çarşı zanaatlarını, geleneksel yaşam biçimini ve kent tarihini aktarır. Osmanlı kent yaşamının ve ahşap mimari kültürünün belleğini korur."},
    {"id": "tr_karaman", "ad": "Karaman Müzesi", "sehir": "Karaman", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1980", "ziyaretci": "~45.000 / yıl", "gercek_eser_sayisi": "~6.000+ Eser", "detay_yazi": "Karaman çevresindeki arkeolojik buluntular ile Karamanoğulları Beyliği dönemine ait eserleri bir araya getirir. Bölgenin erken dönem ve beylikler çağı mirasını tanıtır."},
    {"id": "tr_kars", "ad": "Kars Arkeoloji ve Etnografya Müzesi", "sehir": "Kars", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1979", "ziyaretci": "~70.000 / yıl", "gercek_eser_sayisi": "~6.000+ Eser", "detay_yazi": "Ani ve Kars çevresinin tarihi kalıntılarından çıkarılan eserlerle Kuzeydoğu Anadolu etnografyasını sergiler. Kafkasya ve Anadolu sınırındaki mimari ve kültürel etkileşimleri yansıtır."},
    {"id": "tr_kastamonu", "ad": "Kastamonu Kent Tarihi Müzesi", "sehir": "Kastamonu", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "2002", "ziyaretci": "~65.000 / yıl", "gercek_eser_sayisi": "~1.500+ Eser", "detay_yazi": "Kastamonu'nun ahşap mimari geleneğini, zanaatlarını, yazma eserlerini ve kent tarihini tanıtır. Batı Karadeniz'in kentsel ve zanaatsal geçmişini belgeleyerek sunar."},
    {"id": "tr_kayseri", "ad": "Kayseri Selçuklu Uygarlığı Müzesi", "sehir": "Kayseri", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "2012", "ziyaretci": "~125.000 / yıl", "gercek_eser_sayisi": "~1.500+ Eser", "detay_yazi": "Anadolu Selçuklu döneminin mimari, sanat, vakıf ve gündelik yaşam mirasını Kayseri dokusu içinde ele alır. Selçuklu estetiğini, taş işçiliğini ve toplumsal kurumlarını tanıtır."},
    {"id": "tr_kirikkale", "ad": "Kırıkkale MKE Sanayi ve Silah Müzesi", "sehir": "Kırıkkale", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "2010", "ziyaretci": "~40.000 / yıl", "gercek_eser_sayisi": "~600+ Eser", "detay_yazi": "Osmanlı'dan Cumhuriyet dönemine uzanan çeşitli ateşli silahları, topları ve sanayi ekipmanlarını sergiler. Sanayi ve savunma teknolojilerinin tarihsel gelişimini belgeler."},
    {"id": "tr_kirklareli", "ad": "Kırklareli Müzesi", "sehir": "Kırklareli", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1994", "ziyaretci": "~35.000 / yıl", "gercek_eser_sayisi": "~3.500+ Eser", "detay_yazi": "Trakya'nın tarih öncesi yerleşimlerinden elde edilen buluntularla bölge etnografyasını bir araya getirir. Trakya coğrafyasının yerleşim ve kültür tarihini yansıtır."},
    {"id": "tr_kirsehir", "ad": "Kırşehir Neşet Ertaş Kültür ve Sanat Müzesi", "sehir": "Kırşehir", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🎶", "oncelik": 50, "kurulus": "2013", "ziyaretci": "~60.000 / yıl", "gercek_eser_sayisi": "~500+ Eser", "detay_yazi": "Neşet Ertaş'ın hayatı, sanatı ve abdallık geleneğine ait enstrümanlar, kişisel eşyalar ve arşiv kayıtlarını sunar. Orta Anadolu halk müziği ve ozanlık geleneğinin canlı belleğini yaşatır."},
    {"id": "tr_kilis", "ad": "Kilis Müzesi", "sehir": "Kilis", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1979", "ziyaretci": "~30.000 / yıl", "gercek_eser_sayisi": "~4.000+ Eser", "detay_yazi": "Kilis ve çevresindeki arkeolojik kazılardan elde edilen eserlerle yöresel el sanatlarını sergiler. Bölgenin tarihsel ve geleneksel kültür birikimini sunar."},
    {"id": "tr_kocaeli", "ad": "Kocaeli SEKA Kağıt Müzesi", "sehir": "Kocaeli", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "2016", "ziyaretci": "~145.000 / yıl", "gercek_eser_sayisi": "~1.500+ Eser", "detay_yazi": "Eski kağıt fabrikası alanında kurulan müze, kağıt üretim makineleri ve endüstriyel mirası ziyaretçilere sunar. Sanayi mirasının korunarak yeni bir kültürel işleve kavuşturulmasının örneğidir."},
    {"id": "tr_konya", "ad": "Konya Karatay Medresesi Çini Eserler Müzesi", "sehir": "Konya", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 45, "kurulus": "1955", "ziyaretci": "~240.000 / yıl", "gercek_eser_sayisi": "~1.500+ Çini ve Seramik Eser", "detay_yazi": "1251 tarihli Selçuklu medresesinde yer alan müze, Anadolu Selçuklu çini ve seramik eserlerini sergiler. Selçuklu çini sanatının geometrik ve bitkisel bezeme ustalığını eşsiz bir mimari içinde sunar."},
    {"id": "tr_kutahya", "ad": "Kütahya Çini Müzesi", "sehir": "Kütahya", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏺", "oncelik": 50, "kurulus": "1999", "ziyaretci": "~95.000 / yıl", "gercek_eser_sayisi": "~800+ Eser", "detay_yazi": "Kütahya ve İznik çiniciliğinin seçkin örneklerini, tabak, pano ve seramik eserleri bir araya getirir. Osmanlı ve Cumhuriyet dönemi seramik sanatının renk ve form zenginliğini gösterir."},
    {"id": "tr_malatya", "ad": "Arslantepe Ören Yeri ve Müzesi", "sehir": "Malatya", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 45, "kurulus": "2021 (UNESCO)", "ziyaretci": "~115.000 / yıl", "gercek_eser_sayisi": "~2.000+ Eser", "detay_yazi": "UNESCO Dünya Mirası Listesi'ndeki Arslantepe, kerpiç saray kalıntıları ve erken Tunç Çağı buluntularıyla öne çıkar. Erken devletleşme, bürokrasi ve metal işçiliği tarihine ışık tutar."},
    {"id": "tr_manisa", "ad": "Manisa Müzesi", "sehir": "Manisa", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1935", "ziyaretci": "~70.000 / yıl", "gercek_eser_sayisi": "~12.000+ Eser", "detay_yazi": "Sardes ve çevresindeki antik buluntular ile Osmanlı dönemine ait eserleri bir arada sunar. Lidya ve Osmanlı mirasının Manisa coğrafyasındaki izlerini görünür kılar."},
    {"id": "tr_mardin", "ad": "Mardin Müzesi", "sehir": "Mardin", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 45, "kurulus": "1995", "ziyaretci": "~185.000 / yıl", "gercek_eser_sayisi": "~6.000+ Eser", "detay_yazi": "Yukarı Mezopotamya'nın Tunç Çağı'ndan Artuklu ve Osmanlı dönemine uzanan sikke, arkeoloji ve etnografya eserlerini sergiler. Bölgenin çok dilli ve çok kültürlü tarihini taş, metal ve sikke koleksiyonlarıyla aktarır."},
    {"id": "tr_mersin", "ad": "Mersin Müzesi", "sehir": "Mersin", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1978", "ziyaretci": "~75.000 / yıl", "gercek_eser_sayisi": "~4.000+ Eser", "detay_yazi": "Yümüktepe'den başlayarak Kilikya, Roma, Bizans ve İslam dönemlerine uzanan arkeolojik ve etnografik eserleri barındırır. Çukurova batısındaki yerleşim sürekliliğini izlemeye olanak verir."},
    {"id": "tr_mugla", "ad": "Bodrum Sualtı Arkeoloji Müzesi", "sehir": "Muğla", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "⚓", "oncelik": 35, "kurulus": "1964", "ziyaretci": "~350.000 / yıl", "gercek_eser_sayisi": "~15.000+ Eser", "detay_yazi": "Bodrum Kalesi içinde yer alan müze, antik gemi batıkları ve sualtı arkeolojisi buluntularıyla dünya çapında tanınır. Akdeniz deniz ticaretinin ve sualtı kazılarının en seçkin koleksiyonlarından birine ev sahipliği yapar."},
    {"id": "tr_mus", "ad": "Muş Kent Müzesi", "sehir": "Muş", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "Yerel Müze", "ziyaretci": "~30.000 / yıl", "gercek_eser_sayisi": "~1.000+ Eser", "detay_yazi": "Muş'un yerleşim geçmişini, geleneksel yaşam kültürünü ve yerel tarih mirasını bir araya getirir. Bölgenin gündelik yaşam ve kültür tarihini sergiler."},
    {"id": "tr_nevsehir", "ad": "Göreme Açık Hava Müzesi", "sehir": "Nevşehir", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 30, "kurulus": "1985 (UNESCO)", "ziyaretci": "~1.200.000 / yıl", "gercek_eser_sayisi": "Kaya Kiliseler ve Duvar Resimleri", "detay_yazi": "Kapadokya'nın kayalara oyulmuş kilise, şapel ve manastır yapılarıyla erken dönem duvar resimlerini barındırır. Bizans kaya mimarisi ve duvar resmi geleneğinin en özgün açık hava merkezlerinden biridir."},
    {"id": "tr_nigde", "ad": "Niğde Müzesi", "sehir": "Niğde", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1972", "ziyaretci": "~65.000 / yıl", "gercek_eser_sayisi": "~22.000+ Eser", "detay_yazi": "Köşk Höyük ve Tyana çevresinden elde edilen Neolitik, Roma ve Bizans dönemi eserlerini sergiler. Orta Anadolu'nun tarih öncesi kabartmalı kaplarından antik dönem buluntularına geniş bir seçki sunar."},
    {"id": "tr_ordu", "ad": "Ordu Paşaoğlu Konağı ve Etnografya Müzesi", "sehir": "Ordu", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1987", "ziyaretci": "~85.000 / yıl", "gercek_eser_sayisi": "~2.000+ Eser", "detay_yazi": "1896 tarihli konakta yer alan müze, 19. yüzyıl Karadeniz sivil mimarisi içinde bölge etnografyasını sunar. Konak yaşamının iç mekân düzenini ve yöresel el sanatlarını yaşatır."},
    {"id": "tr_osmaniye", "ad": "Karatepe-Aslantaş Açık Hava Müzesi", "sehir": "Osmaniye", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1958", "ziyaretci": "~55.000 / yıl", "gercek_eser_sayisi": "Bazalt Kabartmalar ve Yazıtlar", "detay_yazi": "Geç Hitit dönemine ait bazalt kabartmaları ve iki dilli yazıtlarıyla açık hava arkeoloji alanıdır. Anadolu hiyeroglifleri ve Fenike yazısının bir arada bulunduğu önemli bir kültür mirasıdır."},
    {"id": "tr_rize", "ad": "Rize Atatürk Evi Müzesi", "sehir": "Rize", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1985", "ziyaretci": "~90.000 / yıl", "gercek_eser_sayisi": "~500+ Eser", "detay_yazi": "Tarihi konakta hizmet veren müze, Rize'nin yerel kültürünü ve Cumhuriyet dönemine ait hatıraları sergiler. Bölgenin mimari ve tarihi mirasını ziyaretçilere aktarır."},
    {"id": "tr_sakarya", "ad": "Sakarya İl Kültür ve Tarih Müzesi", "sehir": "Sakarya", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "Yerel Müze", "ziyaretci": "~45.000 / yıl", "gercek_eser_sayisi": "~1.000+ Eser", "detay_yazi": "Sakarya ve çevresinin tarihsel gelişimini, gündelik yaşam izlerini ve yerel kültür mirasını tanıtır. Bölgenin tarihsel ve toplumsal geçmişine dair belgeler sunar."},
    {"id": "tr_samsun", "ad": "Samsun Arkeoloji ve Etnografya Müzesi", "sehir": "Samsun", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1976", "ziyaretci": "~110.000 / yıl", "gercek_eser_sayisi": "~18.000+ Eser", "detay_yazi": "İkiztepe ve Amisos buluntularıyla Orta Karadeniz'in arkeolojik ve etnografik mirasını sergiler. Bakır Çağı metal işçiliğinden Karadeniz kültür tarihine uzanan zengin bir seçki sunar."},
    {"id": "tr_siirt", "ad": "Siirt Kültür ve Sanat Evi Müzesi", "sehir": "Siirt", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "Yerel Müze", "ziyaretci": "~30.000 / yıl", "gercek_eser_sayisi": "~800+ Eser", "detay_yazi": "Siirt'in geleneksel dokumalarını, el sanatlarını ve yerel yaşam kültürünü yaşatır. Battaniye dokumacılığı ve yerel zanaatların kültürel değerini korur."},
    {"id": "tr_sinop", "ad": "Sinop Arkeoloji Müzesi", "sehir": "Sinop", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1941", "ziyaretci": "~80.000 / yıl", "gercek_eser_sayisi": "~25.000+ Eser", "detay_yazi": "Antik Sinope'nin Hellenistik, Roma, Bizans ve İslam dönemlerine ait heykel, sikke ve seramik eserlerini barındırır. Karadeniz'in en köklü liman kentlerinden birinin sanat ve tarih mirasını gösterir."},
    {"id": "tr_sivas", "ad": "Sivas Atatürk Kongre ve Etnografya Müzesi", "sehir": "Sivas", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 45, "kurulus": "1984", "ziyaretci": "~160.000 / yıl", "gercek_eser_sayisi": "~4.000+ Eser", "detay_yazi": "Sivas Kongresi'nin yapıldığı binada Milli Mücadele belgeleri ile Selçuklu ve Sivas etnografya eserlerini sunar. Cumhuriyet tarihinin dönüm noktalarını ve bölgesel el sanatlarını bir arada barındırır."},
    {"id": "tr_sanliurfa", "ad": "Şanlıurfa Arkeoloji Müzesi", "sehir": "Şanlıurfa", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 35, "kurulus": "1969", "ziyaretci": "~380.000 / yıl", "gercek_eser_sayisi": "~70.000+ Eser", "detay_yazi": "Göbeklitepe ve Karahantepe kazılarından çıkarılan Neolitik dönem buluntularıyla bölge arkeolojisini sergiler. İnsanlık tarihinin yerleşik yaşam ve sembolik sanat anlayışına dair en erken kanıtları sunar."},
    {"id": "tr_sirnak", "ad": "Şırnak Kültür ve Tarih Evi", "sehir": "Şırnak", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "Yerel Müze", "ziyaretci": "~25.000 / yıl", "gercek_eser_sayisi": "~700+ Eser", "detay_yazi": "Cizre ve Şırnak çevresinin tarihsel dokusunu, el sanatlarını ve yerel yaşam mirasını tanıtır. Bölgenin kültürel çeşitliliğini ve geleneksel üretim biçimlerini yansıtır."},
    {"id": "tr_tekirdag", "ad": "Tekirdağ Rakoczi Müzesi", "sehir": "Tekirdağ", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1982", "ziyaretci": "~45.000 / yıl", "gercek_eser_sayisi": "~1.200+ Eser", "detay_yazi": "II. Ferenc Rákóczi'nin hatırasına adanan müze, Tekirdağ ve Trakya kültür tarihinden kesitler sunar. Osmanlı ve Orta Avrupa arasındaki tarihsel bağların kültürel izlerini taşır."},
    {"id": "tr_tokat", "ad": "Tokat Latifoğlu Konağı Müzesi", "sehir": "Tokat", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1980", "ziyaretci": "~70.000 / yıl", "gercek_eser_sayisi": "~1.500+ Eser", "detay_yazi": "1776 tarihli konakta Osmanlı sivil mimarisi, kalem işi süslemeler ve yöresel etnografik eserler sergilenir. Geç Osmanlı iç mekân bezeme anlayışını koruyan seçkin bir örnektir."},
    {"id": "tr_trabzon", "ad": "Trabzon Müzesi (Kostaki Konağı)", "sehir": "Trabzon", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 45, "kurulus": "2001", "ziyaretci": "~155.000 / yıl", "gercek_eser_sayisi": "~4.000+ Eser", "detay_yazi": "20. yüzyıl başında yaptırılan tarihi konakta Karadeniz'in arkeolojik, sikke ve etnografik eserleri sergilenir. Eklektik konak mimarisi ile bölgesel kültür mirasını birleştirir."},
    {"id": "tr_tunceli", "ad": "Tunceli Müzesi", "sehir": "Tunceli", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "2018", "ziyaretci": "~40.000 / yıl", "gercek_eser_sayisi": "~3.500+ Eser", "detay_yazi": "Tunceli ve Munzur çevresinin arkeolojik geçmişi ile yöresel etnografik koleksiyonunu bir araya getirir. Bölgenin tarihsel katmanlarını ve kültürel mirasını görünür kılar."},
    {"id": "tr_usak", "ad": "Uşak Arkeoloji Müzesi", "sehir": "Uşak", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 50, "kurulus": "1970", "ziyaretci": "~65.000 / yıl", "gercek_eser_sayisi": "~30.000+ Eser", "detay_yazi": "Lidya dönemi buluntuları ile Uşak'ın geleneksel halı ve dokuma sanatından örnekler barındırır. Lidya maden ve takı sanatının zarafetini bölgesel dokuma geleneğiyle buluşturur."},
    {"id": "tr_van", "ad": "Van Müzesi", "sehir": "Van", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 45, "kurulus": "1932", "ziyaretci": "~170.000 / yıl", "gercek_eser_sayisi": "~35.000+ Eser", "detay_yazi": "Tuşpa ve çevresindeki kazılardan çıkarılan Urartu maden sanatları, takılar ve çivi yazılı belgeleri sergiler. Urartu uygarlığının madencilik, mimari ve yazı kültürünü kapsamlı biçimde ortaya koyar."},
    {"id": "tr_yalova", "ad": "Yalova Yürüyen Köşk Müzesi", "sehir": "Yalova", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏡", "oncelik": 50, "kurulus": "1929", "ziyaretci": "~195.000 / yıl", "gercek_eser_sayisi": "Tarihi Köşk ve Çevre Mirası", "detay_yazi": "1929'da inşa edilen ve 1930'da raylar üzerinde kaydırılan tarihi köşk, çevre ve doğa koruma mirasının simgesidir. Mühendislik yaklaşımı ile doğa duyarlılığını birleştiren özgün bir tarihsel mekândır."},
    {"id": "tr_yozgat", "ad": "Yozgat Müzesi (Nizamoğlu Konağı)", "sehir": "Yozgat", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "🏛️", "oncelik": 55, "kurulus": "1985", "ziyaretci": "~50.000 / yıl", "gercek_eser_sayisi": "~3.500+ Eser", "detay_yazi": "Nizamoğlu Konağı'nda bölgeden elde edilen arkeolojik ve etnografik eserler ile konak mimarisi sergilenir. Orta Anadolu'nun kırsal ve kentsel tarihine dair seçkin örnekler sunar."},
    {"id": "tr_zonguldak", "ad": "Zonguldak Maden Müzesi", "sehir": "Zonguldak", "ulke": "Türkiye", "bolge": "Türkiye", "ikon": "⛏️", "oncelik": 50, "kurulus": "2016", "ziyaretci": "~90.000 / yıl", "gercek_eser_sayisi": "~1.000+ Eser", "detay_yazi": "Taşkömürü madenciliği tarihini, yer altı çalışma koşullarını, ekipmanları ve fosilleri ziyaretçilere sunar. Sanayi emeğinin ve yer altı kültürünün tarihsel deneyimini yansıtır."},
]

YURT_DISI_MUZE_META = {
    "louvre": {"ad": "Louvre Müzesi", "sehir": "Paris", "ulke": "Fransa", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 1, "kurulus": "1793", "ziyaretci": "~8.700.000 / yıl", "gercek_eser_sayisi": "~500.000+ Eser", "detay_yazi": "1793 yılında halk müzesine dönüştürülen Louvre Müzesi, Antik Yakın Doğu ve Mısır eserlerinden Yunan-Roma heykellerine ve Avrupa resim sanatına kadar uzanan kapsamlı koleksiyonuyla dünyanın en bilinen sanat kurumlarından biridir. Farklı coğrafyaların ve yüzyılların estetik anlayışlarını tek bir mekânsal bütünlük içinde karşılaştırma imkânı sunar."},
    "van_gogh": {"ad": "Van Gogh Müzesi", "sehir": "Amsterdam", "ulke": "Hollanda", "bolge": "Avrupa", "ikon": "🌻", "oncelik": 2, "kurulus": "1973", "ziyaretci": "~1.600.000 / yıl", "gercek_eser_sayisi": "~200+ Tablo, ~500+ Çizim ve Mektup", "detay_yazi": "Amsterdam'da 1973'te açılan Van Gogh Müzesi, Vincent van Gogh'un resim, çizim ve mektuplarından oluşan en geniş koleksiyonu barındırır. Sanatçının renk kullanımındaki, fırça dokusundaki ve düşünsel dünyasındaki dönüşümü kronolojik olarak izlemeyi sağlar."},
    "british_museum": {"ad": "British Museum", "sehir": "Londra", "ulke": "İngiltere", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 3, "kurulus": "1753", "ziyaretci": "~6.400.000 / yıl", "gercek_eser_sayisi": "~8.000.000 Eser", "detay_yazi": "1753'te kurulan British Museum, Londra'da yer alır; Antik Mısır, Mezopotamya, Yunan, Roma ve Asya koleksiyonlarıyla dünya kültür ve arkeoloji tarihini sunar. İnsanlık tarihinin yazı, heykel, seramik ve gündelik yaşam mirasını küresel bir perspektifle bir araya getirir."},
    "prado": {"ad": "Museo del Prado", "sehir": "Madrid", "ulke": "İspanya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 4, "kurulus": "1819", "ziyaretci": "~3.300.000 / yıl", "gercek_eser_sayisi": "~20.000+ Eser (8.600+ Tablo)", "detay_yazi": "Madrid'de 1819'da kurulan Museo del Prado; Velázquez, Goya ve El Greco başta olmak üzere İspanyol ve Avrupa resim sanatının önemli eserlerini sergiler. İspanyol kraliyet koleksiyonlarından beslenen yapısıyla Avrupa yağlıboya geleneğinin en güçlü merkezlerinden biridir."},
    "uffizi": {"ad": "Uffizi Galerisi", "sehir": "Floransa", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 5, "kurulus": "1581 (Müze 1769)", "ziyaretci": "~5.200.000 / yıl", "gercek_eser_sayisi": "~10.000+ Eser", "detay_yazi": "Floransa'da yer alan Uffizi Galerisi; Botticelli, Leonardo da Vinci, Michelangelo, Raphael ve Caravaggio'nun yapıtlarıyla İtalyan Rönesansı'nın en önemli galerilerindendir. Perspektif, insan figürü ve ışık-gölge anlayışının Rönesans'tan Barok'a evrimini doğrudan gözler önüne serer."},
    "moma": {"ad": "Museum of Modern Art (MoMA)", "sehir": "New York", "ulke": "ABD", "bolge": "Amerika", "ikon": "🌌", "oncelik": 6, "kurulus": "1929", "ziyaretci": "~2.800.000 / yıl", "gercek_eser_sayisi": "~200.000+ Eser", "detay_yazi": "1929'da New York'ta kurulan MoMA, 19. yüzyıl sonundan günümüze modern ve çağdaş resim, heykel, fotoğraf, tasarım ve mimari eserleri sergiler. Modern sanatın biçimsel kırılmalarını ve disiplinlerarası arayışlarını biçimlendiren başlıca kurumlardan biridir."},
    "rijksmuseum": {"ad": "Rijksmuseum", "sehir": "Amsterdam", "ulke": "Hollanda", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 7, "kurulus": "1800", "ziyaretci": "~2.400.000 / yıl", "gercek_eser_sayisi": "~1.000.000 Eser", "detay_yazi": "Amsterdam'daki Rijksmuseum, Hollanda sanat ve tarihinin ulusal müzesidir; 17. yüzyıl Hollanda Altın Çağı tabloları ile seramik ve tarih eserlerini barındırır. Rembrandt ve Vermeer gibi ustaların yapıtlarıyla ışık, gündelik yaşam ve portre sanatının doruklarını yansıtır."},
    "orsay": {"ad": "Musée d'Orsay", "sehir": "Paris", "ulke": "Fransa", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 8, "kurulus": "1986", "ziyaretci": "~3.800.000 / yıl", "gercek_eser_sayisi": "~100.000+ Eser", "detay_yazi": "Paris'te 1986'da açılan Musée d'Orsay, 1848–1914 yılları arasındaki Batı sanatına ve özellikle Empresyonizm ile Post-Empresyonizm yapıtlarına odaklanır. Akademik gelenekten modern görsel algıya geçişin en belirleyici yapıtlarını bir arada sunar."},
    "national_gallery": {"ad": "The National Gallery", "sehir": "Londra", "ulke": "İngiltere", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 9, "kurulus": "1824", "ziyaretci": "~4.800.000 / yıl", "gercek_eser_sayisi": "~2.300+ Tablo", "detay_yazi": "Londra'da Trafalgar Square'de bulunan The National Gallery, 13. yüzyıl ortalarından 20. yüzyıl başlarına uzanan Batı Avrupa resim koleksiyonunu sergiler. Avrupa resim sanatının yüzlerce yıllık üslup gelişimini kesintisiz bir çizgide takip etmeye olanak tanır."},
    "met": {"ad": "Metropolitan Museum of Art", "sehir": "New York", "ulke": "ABD", "bolge": "Amerika", "ikon": "🏛️", "oncelik": 10, "kurulus": "1870", "ziyaretci": "~5.300.000 / yıl", "gercek_eser_sayisi": "~1.500.000+ Eser", "detay_yazi": "1870'te New York'ta kurulan Metropolitan Museum of Art, beş bin yılı aşan insanlık tarihini kapsayan geniş ve çok kültürlü sanat koleksiyonlarıyla tanınır. Farklı kıtalara ve dönemlere ait sanat geleneklerini kapsamlı bir çeşitlilik içinde birleştirir."},
    "san_zeno": {"ad": "Basilica of San Zeno", "sehir": "Verona", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 20, "kurulus": "9.-12. Yüzyıl", "ziyaretci": "Tarihi Kutsal Yapı", "gercek_eser_sayisi": "Mimari, Bronz Kapı ve Freskler", "detay_yazi": "Verona'da Romanesk mimarinin önemli örneklerinden biri olan San Zeno Bazilikası, taş kabartmaları, bronz kapıları ve iç mekânındaki sanat eserleriyle öne çıkar. Orta Çağ Kuzey İtalya mimarisi ve heykel süslemesinin seçkin bir temsilcisidir."},
    "messina": {"ad": "Regional museum of Messina", "sehir": "Messina", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 22, "kurulus": "1806", "ziyaretci": "Bölgesel Sanat Müzesi", "gercek_eser_sayisi": "~3.000+ Eser", "detay_yazi": "İtalya'nın Sicilya bölgesindeki Messina kentinde yer alan müze, bölgeye ait resim, heykel ve dekoratif sanat eserlerini bir araya getirir. Güney İtalya'nın sanat ve kültür tarihini bölgesel üretimlerle yansıtır."},
    "lacma": {"ad": "Los Angeles County Sanat Müzesi", "sehir": "Los Angeles", "ulke": "ABD", "bolge": "Amerika", "ikon": "🏛️", "oncelik": 24, "kurulus": "1961", "ziyaretci": "~1.100.000 / yıl", "gercek_eser_sayisi": "~150.000+ Eser", "detay_yazi": "Los Angeles'ta 1961'de kurulan LACMA, antik çağlardan çağdaş sanata uzanan geniş koleksiyonlarıyla ABD'nin batısındaki en büyük sanat müzelerinden biridir. Farklı kültürlerin görsel sanat mirasını geniş bir zaman dilimine yayarak sunar."},
    "abbots_palace": {"ad": "Abbots palace - Museum Jacquemart-André", "sehir": "Paris", "ulke": "Fransa", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 25, "kurulus": "1913", "ziyaretci": "Özel Sanat Müzesi", "gercek_eser_sayisi": "~2.000+ Eser", "detay_yazi": "Paris'te yer alan Jacquemart-André Müzesi, 18. yüzyıl Fransız sanatı ve İtalyan Rönesans eserlerinden oluşan özel bir koleksiyon sunar. Özel koleksiyonculuk kültürünün ve saray estetiğinin zarif bir örneğidir."},
    "accademia": {"ad": "Accademia", "sehir": "Venedik", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 26, "kurulus": "1750", "ziyaretci": "~500.000 / yıl", "gercek_eser_sayisi": "~1.500+ Eser", "detay_yazi": "Venedik'te bulunan Accademia Galerisi, Gotik dönemden 18. yüzyıla uzanan Venedik resim sanatının başlıca yapıtlarını barındırır. Venedik okulunun renk zenginliğini ve atmosferik anlatımını öne çıkarır."},
    "albino_luciani": {"ad": "Albino Luciani Diocesan Museum", "sehir": "Vittorio Veneto", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 27, "kurulus": "Piskoposluk Müzesi", "ziyaretci": "Bölgesel Müze", "gercek_eser_sayisi": "~1.000+ Eser", "detay_yazi": "İtalya'nın Vittorio Veneto kentinde yer alan müze, dini resim, liturjik objeler ve yerel tarih koleksiyonlarını korur. Bölgesel kutsal sanat ve el işçiliği mirasını görünür kılar."},
    "allentown_art": {"ad": "Allentown Art Museum", "sehir": "Allentown", "ulke": "ABD", "bolge": "Amerika", "ikon": "🖼️", "oncelik": 28, "kurulus": "1959", "ziyaretci": "Sanat Müzesi", "gercek_eser_sayisi": "~18.000+ Eser", "detay_yazi": "ABD'nin Pensilvanya eyaletindeki Allentown kentinde 1959'da kurulan müze, Avrupa ve Amerikan resim ile dekoratif sanat eserlerini sergiler. Farklı dönem ve coğrafyalardan sanat üretimlerini bir araya getirir."},
    "alte_nationalgalerie": {"ad": "Alte Nationalgalerie", "sehir": "Berlin", "ulke": "Almanya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 29, "kurulus": "1876", "ziyaretci": "~500.000 / yıl", "gercek_eser_sayisi": "~1.800+ Tablo ve ~1.500+ Heykel", "detay_yazi": "Berlin'deki Müze Adası'nda 1876'da açılan Alte Nationalgalerie, 19. yüzyıl Klasisizm, Romantizm ve Empresyonizm eserlerini barındırır. 19. yüzyıl Avrupa resim ve heykel sanatındaki duygusal ve biçimsel arayışları yansıtır."},
    "alte_pinakothek": {"ad": "Alte Pinakothek", "sehir": "Münih", "ulke": "Almanya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 30, "kurulus": "1836", "ziyaretci": "~450.000 / yıl", "gercek_eser_sayisi": "~700+ Sergilenen Tablo", "detay_yazi": "Münih'te 1836'da açılan Alte Pinakothek, Orta Çağ'dan 18. yüzyıl sonuna uzanan Alman, Flaman, Hollanda ve İtalyan resim sanatından eserler sunar. Avrupa resim tarihinin köklü ustalarını bir arada inceleme olanağı verir."},
    "andrew_w_mellon": {"ad": "Andrew W. Mellon collection", "sehir": "Washington", "ulke": "ABD", "bolge": "Amerika", "ikon": "🖼️", "oncelik": 31, "kurulus": "1937", "ziyaretci": "Ulusal Galeri Koleksiyonu", "gercek_eser_sayisi": "~150+ Seçkin Yapıt", "detay_yazi": "ABD'nin başkenti Washington'daki Ulusal Sanat Galerisi'nin temelini oluşturan Mellon koleksiyonu, Avrupa eski ustalarından seçkin tablolar içerir. Klasik Avrupa resim geleneğinin seçkin örneklerini bir araya getirir."},
    "anvers_kraliyet": {"ad": "Anvers Kraliyet Güzel Sanatlar Müzesi", "sehir": "Anvers", "ulke": "Belçika", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 32, "kurulus": "1810", "ziyaretci": "~300.000 / yıl", "gercek_eser_sayisi": "~8.400+ Eser", "detay_yazi": "Belçika'nın Anvers kentinde yer alan müze, Flaman sanatının beş yüzyıllık gelişimini yansıtan önemli resim koleksiyonlarına sahiptir. Flaman ve Avrupa resim sanatının tarihsel sürekliliğini ortaya koyar."},
    "art_institute_chicago": {"ad": "Art Institute of Chicago", "sehir": "Chicago", "ulke": "ABD", "bolge": "Amerika", "ikon": "🏛️", "oncelik": 14, "kurulus": "1879", "ziyaretci": "~1.500.000 / yıl", "gercek_eser_sayisi": "~300.000+ Eser", "detay_yazi": "Chicago'da 1879'da kurulan müze, antik çağlardan çağdaş sanata uzanan geniş koleksiyonları ve güçlü seçkisiyle tanınır. Farklı dönemlerden resim, heykel, fotoğraf ve tasarım eserlerini yüksek bir çeşitlilikle sunar."},
    "arte_antiga": {"ad": "Arte Antiga Müzesi", "sehir": "Bologna", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 33, "kurulus": "1936", "ziyaretci": "Sanat ve Tarih Müzesi", "gercek_eser_sayisi": "~1.000+ Eser", "detay_yazi": "İtalya'nın Bologna kentindeki Palazzo Comunale içinde yer alan müze, Orta Çağ ve erken modern dönem heykel ve sanat eserlerini sergiler. Emilia-Romagna bölgesinin sanat ve tarih mirasını görünür kılar."},
    "ashmolean": {"ad": "Ashmolean Müzesi", "sehir": "Oxford", "ulke": "İngiltere", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 16, "kurulus": "1683", "ziyaretci": "~900.000 / yıl", "gercek_eser_sayisi": "~1.000.000+ Nesne", "detay_yazi": "İngiltere'deki Oxford kentinde 1683'te açılan Ashmolean Müzesi, arkeoloji, antik sanat, çizimler ve Avrupa resimlerinden oluşan zengin bir seçki sunar. Erken dönem koleksiyonculuk geleneğinden beslenen köklü bir üniversite müzesidir."},
    "asolo_duomo": {"ad": "Asolo Duomo", "sehir": "Asolo", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 34, "kurulus": "Tarihi Katedral", "ziyaretci": "Kutsal Yapı", "gercek_eser_sayisi": "Katedral ve Sanat Eserleri", "detay_yazi": "İtalya'nın Veneto bölgesindeki Asolo kentinde bulunan katedral, mimari yapısı ve iç mekânındaki sanat eserleriyle tanınır. Kentin tarihsel ve sanatsal dokusunun önemli parçalarından biridir."},
    "assisi_san_francesco": {"ad": "Assisili Francesco Bazilikası", "sehir": "Assisi", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 19, "kurulus": "1228", "ziyaretci": "UNESCO Kutsal Alan", "gercek_eser_sayisi": "Fresk Döngüleri ve Mimari", "detay_yazi": "İtalya'nın Assisi kentinde yer alan bazilika, erken İtalyan resim tarihinin önemli fresk döngüleri ve mimarisiyle sanat tarihinde seçkin bir yere sahiptir. Orta Çağ'dan erken Rönesans'a geçişte duvar resmi sanatının dönüşümünü gösterir."},
    "aziz_john_katedrali": {"ad": "Aziz John Eş-Katedrali", "sehir": "Valletta", "ulke": "Malta", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 23, "kurulus": "1577", "ziyaretci": "Barok Sanat Alanı", "gercek_eser_sayisi": "Barok İç Mekân ve Yapıtlar", "detay_yazi": "Malta'nın başkenti Valletta'da yer alan katedral, Barok iç mekân bezemeleri ve sanat eserleriyle dikkat çeker. Görkemli süsleme programı ve tarihsel sanat eserleriyle Barok estetiğin öne çıkan örneklerindendir."},
    "baltimore_sanat": {"ad": "Baltimore Sanat Müzesi", "sehir": "Baltimore", "ulke": "ABD", "bolge": "Amerika", "ikon": "🖼️", "oncelik": 35, "kurulus": "1914", "ziyaretci": "Sanat Müzesi", "gercek_eser_sayisi": "~97.000+ Eser", "detay_yazi": "ABD'nin Maryland eyaletindeki Baltimore kentinde 1914'te kurulan müze, modern ve çağdaş sanat ile uluslararası koleksiyonlar sunar. Farklı dönemlerden sanatçıların yapıtlarını geniş bir koleksiyon içinde birleştirir."},
    "bavarian_state": {"ad": "Bavarian State Painting Collections", "sehir": "Münih", "ulke": "Almanya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 36, "kurulus": "19. Yüzyıl", "ziyaretci": "Eyalet Koleksiyonu", "gercek_eser_sayisi": "~20.000+ Eser", "detay_yazi": "Almanya'nın Münih merkezli eyalet resim koleksiyonları kurumu, farklı dönemlerden Avrupa sanatına ait eserleri korur ve sergiler. Avrupa resim tarihinin çeşitli evrelerini kapsayan köklü bir kurumsal mirasa sahiptir."},
    "borghese": {"ad": "Borghese Galerisi", "sehir": "Roma", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 12, "kurulus": "1903", "ziyaretci": "~500.000 / yıl", "gercek_eser_sayisi": "~800+ Seçkin Eser", "detay_yazi": "Roma'daki Villa Borghese içinde yer alan galeri, Bernini heykelleri ile Caravaggio, Raphael ve Titian tablolarını bir araya getirir. Barok heykelin hareket ve dramatik gerilimiyle Rönesans-Barok resim sanatını buluşturur."},
    "boston_guzel_sanatlar": {"ad": "Boston Güzel Sanatlar Müzesi", "sehir": "Boston", "ulke": "ABD", "bolge": "Amerika", "ikon": "🏛️", "oncelik": 17, "kurulus": "1870", "ziyaretci": "~1.200.000 / yıl", "gercek_eser_sayisi": "~500.000+ Eser", "detay_yazi": "Boston'da 1870'te kurulan müze, antik çağlardan günümüze farklı kültürlere ait kapsamlı resim, heykel ve sanat koleksiyonlarına sahiptir. Dünya sanat mirasını ansiklopedik bir genişlikte izleyiciyle buluşturur."},
    "capitol_muzesi": {"ad": "Capitol Müzesi", "sehir": "Roma", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 13, "kurulus": "1471", "ziyaretci": "~600.000 / yıl", "gercek_eser_sayisi": "~4.000+ Eser", "detay_yazi": "Roma'da Kapitol Tepesi'nde bulunan müze, antik Roma heykel ve sanat koleksiyonlarıyla dünyanın en eski kamusal müzeleri arasındadır. Antik Roma'nın kamusal heykel, portre ve sanat geleneğini doğrudan gözlemler."},
    "christ_church": {"ad": "Christ Church Picture Gallery", "sehir": "Oxford", "ulke": "İngiltere", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 37, "kurulus": "1760'lar", "ziyaretci": "Koleksiyon Galerisi", "gercek_eser_sayisi": "~300+ Tablo ve ~2.000+ Çizim", "detay_yazi": "İngiltere'deki Oxford bünyesinde yer alan galeri, Rönesans ve Barok dönemden seçkin tablolar ve çizimler barındırır. Özellikle eski ustaların desen ve etüt çalışmalarını incelemek için değerli bir seçki sunar."},
    "saints_nazarius_celsus": {"ad": "Church of Saints Nazarius and Celsus", "sehir": "Verona", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 38, "kurulus": "Tarihi Kilise", "ziyaretci": "Fresk Alanı", "gercek_eser_sayisi": "Tarihi Fresk ve İç Mekân", "detay_yazi": "İtalya'nın Verona kentinde yer alan tarihi yapı, iç mekânındaki fresklerle bölgesel sanat mirasını yansıtır. Yerel duvar resmi geleneğinin tarihsel katmanlarını barındırır."},
    "santo_tome": {"ad": "Church of Santo Tomé", "sehir": "Toledo", "ulke": "İspanya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 21, "kurulus": "14. Yüzyıl", "ziyaretci": "Sanat ve Tarih Alanı", "gercek_eser_sayisi": "Özgün Yapıt ve Mimari", "detay_yazi": "İspanya'nın Toledo kentinde bulunan kilise, El Greco'nun ünlü yapıtına ve tarihi mimari dokuya ev sahipliği yapar. Toledo'nun sanatsal ve tarihsel atmosferi içinde önemli bir duraktır."},
    "citta_di_castello": {"ad": "Citta di Castello Communal Art Gallery", "sehir": "Città di Castello", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 39, "kurulus": "Belediye Galerisi", "ziyaretci": "İtalyan Resim Seçkisi", "gercek_eser_sayisi": "~500+ Eser", "detay_yazi": "İtalya'nın Città di Castello kentindeki Palazzo Vitelli alla Cannoniera'da yer alan galeri, bölgesel resim sanatından eserler sunar. Umbria ve çevre bölgenin resim geleneğini kendi mekânında tanıtır."},
    "citta_della_pieve": {"ad": "Città della Pieve Co-Cathedral", "sehir": "Città della Pieve", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 40, "kurulus": "Tarihi Katedral", "ziyaretci": "Rönesans Sanat Alanı", "gercek_eser_sayisi": "Rönesans Eserleri ve Mimari", "detay_yazi": "İtalya'nın Città della Pieve kentinde yer alan katedral, Rönesans sanat mirası ve tarihi iç mekânıyla öne çıkar. Bölgesel Rönesans ustalarının izlerini taşıyan önemli bir yapıdır."},
    "cleveland_museum": {"ad": "Cleveland Museum of Art", "sehir": "Cleveland", "ulke": "ABD", "bolge": "Amerika", "ikon": "🏛️", "oncelik": 18, "kurulus": "1913", "ziyaretci": "Sanat Müzesi", "gercek_eser_sayisi": "~63.000+ Eser", "detay_yazi": "ABD'nin Ohio eyaletindeki Cleveland kentinde 1913'te kurulan müze, Asya, Avrupa, Orta Çağ ve modern sanat koleksiyonları sunar. Farklı kültürlerin sanatsal üretimini yüksek nitelikli yapıtlarla bir araya getirir."},
    "conde_museum": {"ad": "Condé Museum", "sehir": "Chantilly", "ulke": "Fransa", "bolge": "Avrupa", "ikon": "🏰", "oncelik": 38, "kurulus": "1897", "ziyaretci": "Şato Müzesi", "gercek_eser_sayisi": "~800+ Tablo ve Geniş Arşiv", "detay_yazi": "Fransa'nın Chantilly şatosunda yer alan müze, seçkin resim, el yazması ve sanat koleksiyonlarıyla tanınır. Tarihi şato atmosferi içinde klasik sanat ve yazma kültürünü buluşturur."},
    "courtauld_gallery": {"ad": "Courtauld Gallery", "sehir": "Londra", "ulke": "İngiltere", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 15, "kurulus": "1932", "ziyaretci": "Somerset House Galerisi", "gercek_eser_sayisi": "~500+ Tablo ve ~7.000+ Çizim", "detay_yazi": "Londra'da Somerset House içinde yer alan galeri, Empresyonizm ve Post-Empresyonizm dönemlerinden önemli tablolar barındırır. Modernizm öncesi ve modern resim arasındaki geçişi yakından incelemeye olanak verir."},
    "czartoryski_muzesi": {"ad": "Czartoryski Müzesi", "sehir": "Kraków", "ulke": "Polonya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 11, "kurulus": "1801", "ziyaretci": "Tarih ve Sanat Müzesi", "gercek_eser_sayisi": "~250.000+ Eser", "detay_yazi": "Polonya'nın Kraków kentinde yer alan müze, Avrupa resim ve dekoratif sanatlarından önemli eserlere ev sahipliği yapar. Orta Avrupa'nın köklü sanat ve tarih koleksiyonlarından birini sunar."},
    "detroit_institute": {"ad": "Detroit Institute of Arts", "sehir": "Detroit", "ulke": "ABD", "bolge": "Amerika", "ikon": "🏛️", "oncelik": 21, "kurulus": "1885", "ziyaretci": "Sanat Müzesi", "gercek_eser_sayisi": "~65.000+ Eser", "detay_yazi": "ABD'nin Michigan eyaletindeki Detroit kentinde 1885'te kurulan müze, resim, heykel ve duvar resmi koleksiyonlarıyla öne çıkar. Farklı kültürlerin sanat tarihini geniş galerilerinde bütüncül biçimde sunar."},
    "doge_sarayi": {"ad": "Doç Sarayı", "sehir": "Venedik", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏰", "oncelik": 12, "kurulus": "14.-16. Yüzyıl", "ziyaretci": "~1.500.000 / yıl", "gercek_eser_sayisi": "Saray Salonları ve Resim Seçkisi", "detay_yazi": "İtalya'nın Venedik kentinde yer alan Doç Sarayı, Venedik mimarisi, salonları ve Rönesans resim koleksiyonuyla tanınır. Venedik Cumhuriyeti'nin siyasal gücünü ve görsel sanat görkemini yansıtır."},
    "doria_pamphilj": {"ad": "Doria Pamphilj Galerisi", "sehir": "Roma", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 23, "kurulus": "17. Yüzyıl", "ziyaretci": "Saray Galerisi", "gercek_eser_sayisi": "~400+ Seçkin Tablo ve Heykel", "detay_yazi": "İtalya'nın başkenti Roma'daki tarihi sarayda bulunan galeri, Rönesans ve Barok dönemden seçkin tablolar sergiler. Roma soylu saray koleksiyonlarının zenginliğini koruyan önemli bir merkezdir."},
    "el_escorial": {"ad": "El Escorial", "sehir": "San Lorenzo de El Escorial", "ulke": "İspanya", "bolge": "Avrupa", "ikon": "🏰", "oncelik": 19, "kurulus": "1584", "ziyaretci": "UNESCO Külliyesi", "gercek_eser_sayisi": "Kraliyet Külliyesi, Kütüphane ve Tablolar", "detay_yazi": "İspanya'da yer alan El Escorial, Rönesans mimarisi, kütüphanesi ve resim koleksiyonuyla öne çıkan tarihi külliyedir. İspanyol Rönesans mimarisinin sade ve anıtsal karakterini sanat eserleriyle birleştirir."},
    "hermitage": {"ad": "Ermitaj Müzesi", "sehir": "Sankt-Peterburg", "ulke": "Rusya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 8, "kurulus": "1764", "ziyaretci": "~3.500.000 / yıl", "gercek_eser_sayisi": "~3.150.000+ Eser", "detay_yazi": "Rusya'nın Sankt-Peterburg kentinde 1764'te temelleri atılan Ermitaj Müzesi, dünyanın en büyük ve kapsamlı sanat müzelerinden biridir. Avrupa resim ve heykelinden antik sanat ve dekoratif eserlere uzanan dev bir birikime sahiptir."},
    "exton_hall": {"ad": "Exton Hall", "sehir": "Exton", "ulke": "İngiltere", "bolge": "Avrupa", "ikon": "🏰", "oncelik": 41, "kurulus": "Tarihi Malikane", "ziyaretci": "Tarihi Yapı", "gercek_eser_sayisi": "Malikâne Koleksiyonu", "detay_yazi": "İngiltere'nin Rutland bölgesindeki Exton kentinde yer alan tarihi malikane, portre ve sanat eserleriyle dikkat çeker. İngiliz kır mimarisi ve aile koleksiyonculuğu geleneğinden izler taşır."},
    "finlandiya_ulusal": {"ad": "Finlandiya Ulusal Galerisi", "sehir": "Helsinki", "ulke": "Finlandiya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 24, "kurulus": "19. Yüzyıl", "ziyaretci": "Ulusal Sanat Kurumu", "gercek_eser_sayisi": "~40.000+ Eser", "detay_yazi": "Finlandiya'nın başkenti Helsinki merkezli kurum, klasik, modern ve çağdaş sanat koleksiyonlarını çatısı altında toplar. Kuzey Avrupa ve Finlandiya sanatının tarihsel ve çağdaş gelişimini yansıtır."},
    "fitzwilliam": {"ad": "Fitzwilliam Müzesi", "sehir": "Cambridge", "ulke": "İngiltere", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 22, "kurulus": "1816", "ziyaretci": "~450.000 / yıl", "gercek_eser_sayisi": "~500.000+ Eser", "detay_yazi": "İngiltere'deki Cambridge Üniversitesi bünyesinde 1816'da kurulan müze, antik sanat, el yazmaları ve Avrupa resimleri sergiler. Akademik araştırma ile geniş izleyici kitlesini buluşturan zengin bir sanat müzesidir."},
    "frari_bazilikasi": {"ad": "Santa Maria Gloriosa dei Frari Bazilikası", "sehir": "Venedik", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 25, "kurulus": "14.-15. Yüzyıl", "ziyaretci": "Tarihi Bazilika", "gercek_eser_sayisi": "Sunak Panoları, Anıtlar ve Mimari", "detay_yazi": "İtalya'nın Venedik kentinde yer alan bazilika, Venedik Gotik ve Rönesans sanatının önemli tablolarına ev sahipliği yapar. Venedik resim sanatının anıtsal sunak yapıtlarını kendi kutsal mekânında sunar."},
    "frick_collection": {"ad": "Frick Collection", "sehir": "New York", "ulke": "ABD", "bolge": "Amerika", "ikon": "🖼️", "oncelik": 17, "kurulus": "1935", "ziyaretci": "Özel Sanat Müzesi", "gercek_eser_sayisi": "~1.600+ Eser", "detay_yazi": "ABD'nin New York kentinde 1935'te açılan Frick Collection, seçkin Avrupa tabloları, heykelleri ve dekoratif sanat eserleri barındırır. Seçici koleksiyonculuk anlayışını samimi bir mekân düzeniyle birleştirir."},
    "galleria_marche": {"ad": "Galleria Nazionale delle Marche", "sehir": "Urbino", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏰", "oncelik": 26, "kurulus": "1912", "ziyaretci": "Saray Galerisi", "gercek_eser_sayisi": "~1.500+ Eser", "detay_yazi": "İtalya'nın Urbino kentindeki Dükalık Sarayı'nda bulunan galeri, Rönesans döneminin seçkin resim ve sanat eserlerini sergiler. İtalyan Rönesansı'nın önemli kültür merkezlerinden birinin mirasını yaşatır."},
    "galleria_palatina": {"ad": "Galleria Palatina", "sehir": "Floransa", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 16, "kurulus": "1828", "ziyaretci": "Saray Koleksiyonu", "gercek_eser_sayisi": "~500+ Sergilenen Tablo", "detay_yazi": "İtalya'nın Floransa kentindeki Pitti Sarayı içinde yer alan galeri, Rönesans ve Barok dönemden çok sayıda tabloyu sunar. Saray salonlarının görkemli düzeni içinde klasik Avrupa resim sanatını sergiler."},
    "galleria_sicilia": {"ad": "Galleria Regionale della Sicilia", "sehir": "Palermo", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 35, "kurulus": "Palazzo Abatellis", "ziyaretci": "Bölgesel Galeri", "gercek_eser_sayisi": "~1.000+ Eser", "detay_yazi": "İtalya'nın Sicilya bölgesindeki Palermo kentinde yer alan galeri, Orta Çağ ve Rönesans dönemi eserlerini barındırır. Sicilya'nın Akdeniz sanat tarihindeki özgün yerini görünür kılar."},
    "galleria_arte_moderna_milano": {"ad": "Galleria d'Arte Moderna di Milano", "sehir": "Milano", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 27, "kurulus": "1921", "ziyaretci": "Modern Sanat Galerisi", "gercek_eser_sayisi": "~4.000+ Eser", "detay_yazi": "İtalya'nın Milano kentindeki Villa Reale'de yer alan galeri, 18. ve 19. yüzyıl ile modern dönem sanat eserlerini sergiler. İtalyan modern sanatının ve Neoklasik-Romantik geçişinin izlerini sunar."},
    "galleria_nazionale_parma": {"ad": "Galleria Nazionale di Parma", "sehir": "Parma", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 28, "kurulus": "1752", "ziyaretci": "Sanat Galerisi", "gercek_eser_sayisi": "~800+ Eser", "detay_yazi": "İtalya'nın Parma kentindeki Pilotta Sarayı'nda bulunan galeri, İtalyan resim sanatının önemli yapıtlarına ev sahipliği yapar. Emilia bölgesinin Rönesans ve Barok resim birikimini barındırır."},
    "gemaldegalerie": {"ad": "Gemäldegalerie", "sehir": "Berlin", "ulke": "Almanya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 13, "kurulus": "1830", "ziyaretci": "~600.000 / yıl", "gercek_eser_sayisi": "~3.500+ Tablo", "detay_yazi": "Almanya'nın başkenti Berlin'deki Kulturforum'da yer alan Gemäldegalerie, 13.–18. yüzyıl Avrupa resim sanatından geniş bir seçki sunar. Kuzey ve Güney Avrupa resim geleneklerini yan yana karşılaştırma imkânı verir."},
    "gent_guzel_sanatlar": {"ad": "Gent Güzel Sanatlar Müzesi", "sehir": "Gent", "ulke": "Belçika", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 36, "kurulus": "1798", "ziyaretci": "Sanat Müzesi", "gercek_eser_sayisi": "~4.500+ Eser", "detay_yazi": "Belçika'nın Gent kentinde 1798'de kurulan müze, Orta Çağ'dan 20. yüzyıla uzanan Flaman ve Avrupa tablolarını sergiler. Flaman sanatının erken dönemlerinden modernizme uzanan çizgisini gösterir."},
    "gonzaga_collection": {"ad": "Gonzaga Collection", "sehir": "Mantua", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏰", "oncelik": 37, "kurulus": "Rönesans Koleksiyonu", "ziyaretci": "Tarihi Koleksiyon", "gercek_eser_sayisi": "Rönesans Koleksiyonu", "detay_yazi": "İtalya'nın Mantua kentindeki Gonzaga mirasıyla ilişkilendirilen koleksiyon, İtalyan Rönesans döneminin sanat birikimini yansıtır. Rönesans hamiliğinin ve saray sanatının tarihsel etkisini gösterir."},
    "granada_kraliyet_sapeli": {"ad": "Granada Kraliyet Şapeli", "sehir": "Granada", "ulke": "İspanya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 29, "kurulus": "16. Yüzyıl", "ziyaretci": "Tarihi Yapı", "gercek_eser_sayisi": "Şapel, Mezar Anıtları ve Tablolar", "detay_yazi": "İspanya'nın Granada kentinde yer alan Kraliyet Şapeli, mimari dokusu ve seçkin Flaman ile İtalyan Rönesans tablolarıyla tanınır. İspanyol tarihinin ve Rönesans sanatının kesiştiği önemli bir mekândır."},
    "grimani_santa_maria_formosa": {"ad": "Grimani di Santa Maria Formosa Sarayı", "sehir": "Venedik", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏰", "oncelik": 39, "kurulus": "16. Yüzyıl", "ziyaretci": "Saray Müzesi", "gercek_eser_sayisi": "Saray Koleksiyonu ve Antikalar", "detay_yazi": "İtalya'nın Venedik kentinde yer alan tarihi Grimani Sarayı, iç mekânları ve sanat koleksiyonlarıyla ziyaretçilere açıktır. Venedikli koleksiyonerlerin antik ve Rönesans sanatına ilgisini yansıtır."},
    "groeningemuseum": {"ad": "Groeningemuseum", "sehir": "Brugge", "ulke": "Belçika", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 20, "kurulus": "1930", "ziyaretci": "~1.500+ Eser", "gercek_eser_sayisi": "~1.500+ Eser", "detay_yazi": "Belçika'nın Brugge kentinde 1930'da açılan müze, altı yüzyıllık Belçika resim sanatını ve erken Flaman ustalarını sergiler. Erken Flaman yağlıboya tekniğinin detay ve ışık ustalığını gözler önüne serer."},
    "budapeste_guzel_sanatlar": {"ad": "Güzel Sanatlar Müzesi (Budapeşte)", "sehir": "Budapeşte", "ulke": "Macaristan", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 18, "kurulus": "1906", "ziyaretci": "~550.000 / yıl", "gercek_eser_sayisi": "~100.000+ Eser", "detay_yazi": "Macaristan'ın başkenti Budapeşte'de bulunan müze, antik çağlardan 18. yüzyıl sonuna uzanan kapsamlı bir uluslararası sanat seçkisi sunar. Orta Avrupa'nın en zengin klasik sanat koleksiyonlarından birini barındırır."},
    "heritage_malta": {"ad": "Heritage Malta", "sehir": "Valletta", "ulke": "Malta", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 40, "kurulus": "2002", "ziyaretci": "Ulusal Miras Kurumu", "gercek_eser_sayisi": "Ulusal Miras ve Sanat Koleksiyonları", "detay_yazi": "Malta'nın Valletta merkezli ulusal miras kurumu, adanın tarih öncesi, Akdeniz ve sanat mirası koleksiyonlarını korur ve sergiler. Akdeniz adalarının katmanlı tarihini ve sanat üretimini görünür kılar."},
    "herzog_anton_ulrich": {"ad": "Herzog Anton Ulrich Museum", "sehir": "Braunschweig", "ulke": "Almanya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 31, "kurulus": "1754", "ziyaretci": "Sanat ve Kültür Müzesi", "gercek_eser_sayisi": "~100.000+ Eser", "detay_yazi": "Almanya'nın Braunschweig kentinde 1754'te kurulan müze, Rönesans ve Barok dönemden önemli resim ve sanat eserleri barındırır. Kuzey Avrupa'nın en eski kamusal sanat müzelerinden biri olarak köklü bir geçmişe sahiptir."},
    "huntington_kutuphanesi": {"ad": "Huntington Kütüphanesi", "sehir": "San Marino", "ulke": "ABD", "bolge": "Amerika", "ikon": "🏛️", "oncelik": 26, "kurulus": "1919", "ziyaretci": "Kütüphane ve Sanat Merkezi", "gercek_eser_sayisi": "Sanat, Yazma ve Botanik Koleksiyonu", "detay_yazi": "ABD'nin Kaliforniya eyaletindeki San Marino kentinde yer alan kurum, sanat koleksiyonları, nadir yazmalar ve bahçeleri bir araya getirir. Görsel sanatlar, kitap kültürü ve peyzaj tasarımını bütüncül bir deneyimle sunar."},
    "j_paul_getty": {"ad": "J. Paul Getty Müzesi", "sehir": "Los Angeles", "ulke": "ABD", "bolge": "Amerika", "ikon": "🏛️", "oncelik": 15, "kurulus": "1953", "ziyaretci": "~1.600.000 / yıl", "gercek_eser_sayisi": "~100.000+ Eser", "detay_yazi": "ABD'nin Los Angeles kentinde bulunan J. Paul Getty Müzesi, antik sanat, çizimler, fotoğraflar ve Avrupa tablolarından oluşan zengin koleksiyonlar sunar. Görsel sanatların farklı disiplinlerini ve dönemlerini geniş bir seçkiyle izleyiciye ulaştırır."},
    "keble_kolej_oxford": {"ad": "Keble Kolej Oxford", "sehir": "Oxford", "ulke": "İngiltere", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 42, "kurulus": "1870", "ziyaretci": "Kolej ve Şapel", "gercek_eser_sayisi": "Viktorya Mimarisi ve Şapel Eserleri", "detay_yazi": "İngiltere'deki Oxford bünyesinde 1870'te kurulan Keble Kolej, Viktorya dönemi mimarisi ve şapelindeki sanat eserleriyle öne çıkar. 19. yüzyıl İngiliz mimari ve bezeme anlayışının dikkat çekici örneklerindendir."},
    "kelvingrove": {"ad": "Kelvingrove Sanat Galerisi ve Müzesi", "sehir": "Glasgow", "ulke": "İskoçya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 25, "kurulus": "1901", "ziyaretci": "~1.300.000 / yıl", "gercek_eser_sayisi": "~8.000+ Sergilenen Eser", "detay_yazi": "İskoçya'nın Glasgow kentinde 1901'de açılan müze, geniş galerilerinde resim, heykel ve kültür koleksiyonlarını sergiler. İskoçya ve dünya sanatından çok yönlü eserleri bir arada sunar."},
    "kimbell_sanat": {"ad": "Kimbell Sanat Müzesi", "sehir": "Fort Worth", "ulke": "ABD", "bolge": "Amerika", "ikon": "🏛️", "oncelik": 29, "kurulus": "1972", "ziyaretci": "Sanat Müzesi", "gercek_eser_sayisi": "~350+ Seçkin Eser", "detay_yazi": "ABD'nin Teksas eyaletindeki Fort Worth kentinde yer alan müze, mimarisi ve seçkin resim ile heykel koleksiyonlarıyla tanınır. Doğal ışığın sergi mekânıyla kurduğu dengeli ilişki sayesinde yapıtları öne çıkarır."},
    "krakow_ulusal": {"ad": "Krakow Ulusal Müzesi", "sehir": "Kraków", "ulke": "Polonya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 24, "kurulus": "1879", "ziyaretci": "Ulusal Sanat Müzesi", "gercek_eser_sayisi": "~900.000+ Eser", "detay_yazi": "Polonya'nın Kraków kentinde 1879'de kurulan ulusal müze, Polonya ve Avrupa sanatından geniş bir seçki sunar. Polonya sanat tarihinin temel yapıtlarını ve el sanatlarını kapsamlı biçimde korur."},
    "kralice_sofia": {"ad": "Kraliçe Sofía Ulusal Sanat Müzesi", "sehir": "Madrid", "ulke": "İspanya", "bolge": "Avrupa", "ikon": "🎨", "oncelik": 11, "kurulus": "1992", "ziyaretci": "~1.500.000 / yıl", "gercek_eser_sayisi": "~23.000+ Eser", "detay_yazi": "İspanya'nın başkenti Madrid'de bulunan müze, 20. yüzyıl İspanyol ve uluslararası modern/çağdaş sanat yapıtlarına ev sahipliği yapar. Modernizmin ve avangard hareketlerin tarihsel ve politik bağlamını güçlü eserlerle anlatır."},
    "kroller_muller": {"ad": "Kröller-Müller Müzesi", "sehir": "Otterlo", "ulke": "Hollanda", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 16, "kurulus": "1938", "ziyaretci": "~350.000 / yıl", "gercek_eser_sayisi": "~22.000+ Eser", "detay_yazi": "Hollanda'nın Otterlo kasabasında bulunan müze, Van Gogh tabloları ve açık hava heykel bahçesiyle tanınır. Modern resim sanatını doğa içindeki heykel parkıyla birleştiren özgün bir sanat alanı sunar."},
    "kunsthalle_hamburg": {"ad": "Kunsthalle Hamburg", "sehir": "Hamburg", "ulke": "Almanya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 23, "kurulus": "1869", "ziyaretci": "~650.000 / yıl", "gercek_eser_sayisi": "~15.000+ Eser", "detay_yazi": "Almanya'nın Hamburg kentinde 1869'da açılan Kunsthalle, Orta Çağ'dan çağdaş sanata uzanan geniş bir koleksiyon barındırır. Kuzey Almanya'nın sanat yaşamında yüzyıllardır merkezi bir rol üstlenir."},
    "kunsthistorisches": {"ad": "Kunsthistorisches Museum", "sehir": "Viyana", "ulke": "Avusturya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 10, "kurulus": "1891", "ziyaretci": "~1.800.000 / yıl", "gercek_eser_sayisi": "~1.688.000+ Eser", "detay_yazi": "Avusturya'nın başkenti Viyana'da 1891'de açılan müze, Avrupa'nın en zengin resim, heykel ve sanat koleksiyonlarından birini sunar. Habsburg koleksiyonculuğundan beslenen yapısı ve görkemli mimarisiyle sanat tarihinde özel bir yere sahiptir."},
    "kunstmuseum_basel": {"ad": "Kunstmuseum Basel", "sehir": "Basel", "ulke": "İsviçre", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 17, "kurulus": "1661", "ziyaretci": "~450.000 / yıl", "gercek_eser_sayisi": "~300.000+ Eser", "detay_yazi": "İsviçre'nin Basel kentinde yer alan Kunstmuseum Basel, erken dönem ustalarından modern sanata uzanan kapsamlı bir seçki sunar. En eski kamusal sanat koleksiyonlarından biri olarak Avrupa resim ve desen sanatının derin bir kesitini verir."},
    "lady_lever": {"ad": "Lady Lever Sanat Galerisi", "sehir": "Port Sunlight", "ulke": "İngiltere", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 38, "kurulus": "1922", "ziyaretci": "Sanat Galerisi", "gercek_eser_sayisi": "~10.000+ Eser", "detay_yazi": "İngiltere'nin Port Sunlight yerleşkesinde 1922'de açılan galeri, resim, heykel ve dekoratif sanat eserleri sergiler. Viktorya dönemi ve erken 20. yüzyıl İngiliz sanat ve tasarım anlayışını yansıtır."},
    "lazaro_galdiano": {"ad": "Lázaro Galdiano Müzesi", "sehir": "Madrid", "ulke": "İspanya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 36, "kurulus": "1951", "ziyaretci": "Özel Sanat Müzesi", "gercek_eser_sayisi": "~12.600+ Eser", "detay_yazi": "İspanya'nın başkenti Madrid'de 1951'de kurulan müze, resimden kuyumculuğa pek çok alanda seçkin eserler barındırır. Kapsamlı özel koleksiyonculuğun farklı malzeme ve sanat dallarına yayılan bir örneğidir."},
    "leopold_muzesi": {"ad": "Leopold Müzesi", "sehir": "Viyana", "ulke": "Avusturya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 19, "kurulus": "2001", "ziyaretci": "~450.000 / yıl", "gercek_eser_sayisi": "~8.000+ Eser", "detay_yazi": "Avusturya'nın başkenti Viyana'da 2001'de açılan müze, Egon Schiele ve Gustav Klimt başta olmak üzere Viyana Modernizmi eserleriyle öne çıkar. 20. yüzyıl başı Avusturya sanatının dışavurumcu ve simgesel arayışlarını görünür kılar."},
    "ludovisi_villasi": {"ad": "Ludovisi Villası", "sehir": "Roma", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 37, "kurulus": "16.-17. Yüzyıl", "ziyaretci": "Tarihi Koleksiyon Alanı", "gercek_eser_sayisi": "Antik Heykeller ve Tavan Freski", "detay_yazi": "İtalya'nın başkenti Roma'daki tarihi Ludovisi mirası, antik heykeller ve Caravaggio'nun tavan freskiyle sanat tarihinde yer alır. Barok dönem Roma koleksiyonculuğunun ve fresk sanatının tarihsel izlerini taşır."},
    "lyon_guzel_sanatlar": {"ad": "Lyon Güzel Sanatlar Müzesi", "sehir": "Lyon", "ulke": "Fransa", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 22, "kurulus": "1801", "ziyaretci": "Güzel Sanatlar Müzesi", "gercek_eser_sayisi": "~70.000+ Eser", "detay_yazi": "Fransa'nın Lyon kentinde 1801'de kurulan müze, antik sanat, Rönesans, Empresyonizm ve modern resim koleksiyonları sunar. Fransa'nın en zengin bölgesel güzel sanatlar müzelerinden biri olarak geniş bir yelpaze sunar."},
    "macerata_musei": {"ad": "Macerata Musei", "sehir": "Macerata", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 41, "kurulus": "Belediye Müzesi", "ziyaretci": "Bölgesel Müze", "gercek_eser_sayisi": "~2.000+ Eser", "detay_yazi": "İtalya'nın Marche bölgesindeki Macerata kentinde yer alan müze, bölgesel resim, tarih ve kültür mirasını bir araya getirir. Kentin sanatsal ve kültürel geçmişini yerel koleksiyonlarla aktarır."},
    "manchester_sanat": {"ad": "Manchester Sanat Galerisi", "sehir": "Manchester", "ulke": "İngiltere", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 30, "kurulus": "1823", "ziyaretci": "Sanat Galerisi", "gercek_eser_sayisi": "~25.000+ Eser", "detay_yazi": "İngiltere'nin Manchester kentinde 1823'te kurulan galeri, İngiliz resim koleksiyonu ve çağdaş sergileriyle öne çıkar. 19. yüzyıl İngiliz sanatından günümüz çağdaş üretimine uzanan zengin bir seçki barındırır."},
    "masaccio_museum": {"ad": "Masaccio Museum", "sehir": "San Giovanni Valdarno", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 42, "kurulus": "Sanat Müzesi", "ziyaretci": "Bölgesel Sanat Müzesi", "gercek_eser_sayisi": "Bölgesel Rönesans ve Sanat Seçkisi", "detay_yazi": "İtalya'nın Toskana bölgesindeki San Giovanni Valdarno'da yer alan müze, erken Rönesans ve yerel sanat mirasını tanıtır. Toskana'nın erken Rönesans dönemindeki sanatsal köklerini görünür kılar."},
    "minneapolis_institute": {"ad": "Minneapolis Institute of Art", "sehir": "Minneapolis", "ulke": "ABD", "bolge": "Amerika", "ikon": "🏛️", "oncelik": 28, "kurulus": "1883", "ziyaretci": "Sanat Müzesi", "gercek_eser_sayisi": "~100.000+ Eser", "detay_yazi": "ABD'nin Minnesota eyaletindeki Minneapolis kentinde 1883'te kurulan müze, farklı kültürlerden geniş bir sanat koleksiyonu sunar. Dünya sanat tarihinin farklı coğrafyalardaki üretimlerini bir arada incelemeye olanak verir."},
    "munich_central_collecting": {"ad": "Munich Central Collecting Point", "sehir": "Münih", "ulke": "Almanya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 43, "kurulus": "1945", "ziyaretci": "Tarihi Merkez", "gercek_eser_sayisi": "Tarihsel Belge ve Koruma Arşivi", "detay_yazi": "Almanya'nın Münih kentinde 1945 sonrası sanat eserlerinin korunması ve iadesi çalışmalarında yer alan tarihsel merkezdir. Sanat mirasının korunması ve kültürel bellek açısından önemli bir tarihsel tanıklığa sahiptir."},
    "museo_correr": {"ad": "Museo Correr", "sehir": "Venedik", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 21, "kurulus": "1830", "ziyaretci": "Venedik Müzesi", "gercek_eser_sayisi": "~70.000+ Eser", "detay_yazi": "İtalya'nın Venedik kentindeki San Marco Meydanı'nda yer alan müze, Venedik'in sanat, heykel ve kent tarihini sergiler. Venedik'in kentsel, sanatsal ve kültürel kimliğini bütüncül biçimde yansıtır."},
    "museo_poldi_pezzoli": {"ad": "Museo Poldi Pezzoli", "sehir": "Milano", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 24, "kurulus": "1881", "ziyaretci": "Ev-Müze", "gercek_eser_sayisi": "~3.500+ Eser", "detay_yazi": "İtalya'nın Milano kentinde 1881'de açılan müze, İtalyan Rönesans tabloları ve dekoratif sanat koleksiyonlarıyla tanınır. Seçkin bir konut atmosferinde Rönesans resmi ve el sanatlarını bir araya getirir."},
    "museo_arte_de_ponce": {"ad": "Museo de Arte de Ponce", "sehir": "Ponce", "ulke": "Porto Riko", "bolge": "Amerika", "ikon": "🖼️", "oncelik": 35, "kurulus": "1959", "ziyaretci": "Sanat Müzesi", "gercek_eser_sayisi": "~4.500+ Eser", "detay_yazi": "Porto Riko'nun Ponce kentinde 1959'da kurulan müze, Avrupa ve Amerika resimlerinden oluşan geniş bir koleksiyon barındırır. Karayipler ve Amerika kıtasında önemli bir klasik ve modern sanat koleksiyonuna ev sahipliği yapar."},
    "museo_degli_innocenti": {"ad": "Museo degli Innocenti", "sehir": "Floransa", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 29, "kurulus": "1419", "ziyaretci": "Rönesans Müzesi", "gercek_eser_sayisi": "~1.000+ Eser", "detay_yazi": "İtalya'nın Floransa kentinde yer alan müze, erken Rönesans mimarisi ve seçkin resim-seramik eserleriyle dikkat çeker. Erken Rönesans mimarisi ile toplumsal kurum tarihini sanat yapıtlarıyla buluşturur."},
    "museo_capodimonte": {"ad": "Museo di Capodimonte", "sehir": "Napoli", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 15, "kurulus": "1957", "ziyaretci": "Napoli Ulusal Müzesi", "gercek_eser_sayisi": "~47.000+ Eser", "detay_yazi": "İtalya'nın Napoli kentindeki kraliyet sarayında yer alan müze, Titian, Caravaggio ve Raphael başta olmak üzere İtalyan resim sanatından eserler sunar. Güney İtalya'nın en önemli resim galerilerinden biri olarak geniş bir koleksiyon barındırır."},
    "museo_diocesano_santo_stefano": {"ad": "Museo diocesano di Santo Stefano al Ponte", "sehir": "Floransa", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 42, "kurulus": "Piskoposluk Alanı", "ziyaretci": "Sergi ve Sanat Alanı", "gercek_eser_sayisi": "Sergi ve Kutsal Sanat Alanı", "detay_yazi": "İtalya'nın Floransa kentinde yer alan tarihi yapı, kutsal sanat mirası ve kültürel sergilerle ziyaretçileri ağırlar. Floransa'nın tarihsel ve sanatsal dokusuna katkıda bulunan sergi mekânlarından biridir."},
    "museum_der_bildenden_kunste": {"ad": "Museum der bildenden Künste", "sehir": "Leipzig", "ulke": "Almanya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 32, "kurulus": "1848", "ziyaretci": "Güzel Sanatlar Müzesi", "gercek_eser_sayisi": "~4.000+ Eser", "detay_yazi": "Almanya'nın Leipzig kentinde 1848'de kurulan müze, Orta Çağ'dan çağdaş sanata uzanan resim ve heykel eserleri sergiler. Alman ve Avrupa resim sanatının farklı dönemlerini bir arada sunar."},
    "museum_of_montserrat": {"ad": "Museum of Montserrat", "sehir": "Monistrol de Montserrat", "ulke": "İspanya", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 33, "kurulus": "1911", "ziyaretci": "Manastır Müzesi", "gercek_eser_sayisi": "~1.300+ Eser", "detay_yazi": "İspanya'nın Katalonya bölgesindeki Montserrat'ta yer alan müze, klasik ve modern İspanyol sanatından önemli eserler sunar. Manastır geleneği içinde klasik ustalarla modern sanat yapıtlarını yan yana getirir."},
    "marmottan_monet": {"ad": "Musée Marmottan Monet", "sehir": "Paris", "ulke": "Fransa", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 12, "kurulus": "1934", "ziyaretci": "~550.000 / yıl", "gercek_eser_sayisi": "~3.000+ Eser", "detay_yazi": "Fransa'nın başkenti Paris'te 1934'te açılan müze, Claude Monet yapıtları ve Empresyonizm koleksiyonlarıyla öne çıkar. Empresyonist ışık ve renk anlayışının en yoğun izlenebileceği özel müzelerden biridir."},
    "beaux_arts_de_rouen": {"ad": "Musée des Beaux-Arts de Rouen", "sehir": "Rouen", "ulke": "Fransa", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 27, "kurulus": "1801", "ziyaretci": "Güzel Sanatlar Müzesi", "gercek_eser_sayisi": "~8.000+ Eser", "detay_yazi": "Fransa'nın Rouen kentinde 1801'de kurulan müze, Rönesans'tan Empresyonizm ve modern sanata uzanan geniş bir resim koleksiyonuna sahiptir. Fransa'nın önde gelen bölgesel resim koleksiyonlarından birini barındırır."},
    "petit_palais": {"ad": "Musée du Petit Palais", "sehir": "Paris", "ulke": "Fransa", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 18, "kurulus": "1902", "ziyaretci": "Paris Sanat Müzesi", "gercek_eser_sayisi": "~1.300+ Sergilenen Eser", "detay_yazi": "Fransa'nın başkenti Paris'te yer alan Petit Palais, antik çağlardan 20. yüzyıla uzanan sanat ve dekoratif eserler sergiler. 1900 Dünya Sergisi'nden kalan zarif mimari yapısı içinde zengin bir sanat koleksiyonu sunar."},
    "nancy_guzel_sanatlar": {"ad": "Nancy Güzel Sanatlar Müzesi", "sehir": "Nancy", "ulke": "Fransa", "bolge": "Avrupa", "ikon": "🖼️", "oncelik": 34, "kurulus": "1793", "ziyaretci": "Güzel Sanatlar Müzesi", "gercek_eser_sayisi": "~2.000+ Eser", "detay_yazi": "Fransa'nın Nancy kentinde 1793'te kurulan müze, klasik resimlerden Art Nouveau ve modern dönem eserlerine uzanan seçkin bir koleksiyon sunar. Klasik Avrupa resim sanatıyla Art Nouveau estetiğini bir arada barındırır."},
    "napoli_katedrali": {"ad": "Napoli Katedrali", "sehir": "Napoli", "ulke": "İtalya", "bolge": "Avrupa", "ikon": "🏛️", "oncelik": 31, "kurulus": "13.-14. Yüzyıl", "ziyaretci": "Tarihi Katedral", "gercek_eser_sayisi": "Katedral, Şapeller ve Sanat Eserleri", "detay_yazi": "İtalya'nın Napoli kentinde bulunan katedral, farklı mimari dönemlerin izlerini ve iç mekânındaki sanat eserlerini barındırır. Napoli'nin dinsel, mimari ve sanatsal tarihinin merkezlerinden biridir."},
    "tokyo_national": {"ad": "Tokyo Ulusal Müzesi", "sehir": "Tokyo", "ulke": "Japonya", "bolge": "Asya", "ikon": "🏛️", "oncelik": 15, "kurulus": "1872", "ziyaretci": "~2.100.000 / yıl", "gercek_eser_sayisi": "~120.000+ Eser", "detay_yazi": "Japonya'nın başkenti Tokyo'da 1872'de kurulan en eski ulusal müze; Japon resim, hat, seramik, zırh ve Ukiyo-e baskılarını sergiler. Japonya ve Doğu Asya sanat tarihinin en kapsamlı ve köklü koleksiyonunu barındırır."},
    "kyoto_national": {"ad": "Kyoto Ulusal Müzesi", "sehir": "Kyoto", "ulke": "Japonya", "bolge": "Asya", "ikon": "🏯", "oncelik": 18, "kurulus": "1897", "ziyaretci": "~950.000 / yıl", "gercek_eser_sayisi": "~14.000+ Eser", "detay_yazi": "Japonya'nın Kyoto kentinde 1897'de kurulan müze, Heian, Kamakura, Muromachi ve Edo dönemlerine ait Japon sanat eserlerini korur. Kyoto'nun geleneksel saray ve tapınak kültüründen beslenen seçkin sanat eserlerini sunar."},
}


def _mime_turu(dosya_adi: str) -> str:
    uzanti = os.path.splitext(str(dosya_adi or ""))[1].lower()
    return {
        ".png": "image/png",
        ".webp": "image/webp",
        ".avif": "image/avif",
    }.get(uzanti, "image/jpeg")


def _yerel_dosya_yolu(dosya_adi: str) -> str:
    if not dosya_adi:
        return ""
    temiz = str(dosya_adi).strip().replace("\\", "/")
    for yol in (
        os.path.join(KLASOR, "assets", temiz),
        os.path.join(KLASOR, "assets", os.path.basename(temiz)),
        os.path.join(KLASOR, temiz),
    ):
        if os.path.isfile(yol):
            return yol
    return ""


@st.cache_data(show_spinner=False)
def _resim_b64(dosya_adi: str) -> str:
    yol = _yerel_dosya_yolu(dosya_adi)
    if not yol:
        return ""
    try:
        with open(yol, "rb") as f:
            return base64.b64encode(f.read()).decode("ascii")
    except Exception:
        return ""


def _static_muze_url(anahtar: str, boy: str = "k") -> str:
    if not anahtar:
        return ""
    dosya = f"{anahtar}_{'b' if boy == 'b' else 'k'}.jpg"
    if os.path.isfile(os.path.join(STATIC_MUZE_KLASORU, dosya)):
        return f"/app/static/muzeler/{dosya}"
    return ""


def _static_eser_url(eser_id: int, gorsel_ham: str) -> str:
    if eser_id > 0:
        dosya = f"{eser_id}_k.jpg"
        if os.path.isfile(os.path.join(STATIC_ESER_KLASORU, dosya)):
            return f"/app/static/eserler/{dosya}"
    temiz = (gorsel_ham or "").strip()
    if temiz.startswith(("http://", "https://")):
        if "width=" in temiz:
            return temiz.replace("width=1400", "width=500").replace("width=800", "width=500")
        return temiz
    return ""


def _klasor_mtime(yol: str) -> float:
    if not os.path.isdir(yol):
        return 0.0
    try:
        en_yeni = os.path.getmtime(yol)
        for ad in os.listdir(yol):
            p = os.path.join(yol, ad)
            if os.path.isfile(p):
                en_yeni = max(en_yeni, os.path.getmtime(p))
        return en_yeni
    except OSError:
        return 0.0


def _sayfa_verisi_anahtari() -> tuple:
    db_mtime = os.path.getmtime(VERITABANI_YOLU) if os.path.isfile(VERITABANI_YOLU) else 0.0
    galeri_mtime = os.path.getmtime(MUZE_GALERI_HARITASI_YOLU) if os.path.isfile(MUZE_GALERI_HARITASI_YOLU) else 0.0
    return (
        db_mtime,
        _klasor_mtime(STATIC_MUZE_KLASORU),
        _klasor_mtime(STATIC_ESER_KLASORU),
        galeri_mtime,
    )


def _tr_normalize(metin: str) -> str:
    s = str(metin or "").strip().replace("İ", "i").replace("I", "ı").lower()
    return s.translate(str.maketrans({
        "ğ": "g", "ü": "u", "ş": "s", "ı": "i", "ö": "o", "ç": "c"
    }))


def _kisa_muze_adi(ad: str) -> str:
    return _tr_normalize(
        str(ad or "")
        .replace("Sanat Müzesi", "")
        .replace("Müzesi", "")
        .replace("Galerisi", "")
        .replace("Musée", "")
        .replace("Museum", "")
    )


def _gecerli_muze_adi_mi(muze_adi: str) -> bool:
    ham = str(muze_adi or "").strip()
    norm = _tr_normalize(ham)
    if not norm or len(norm) < 2:
        return False
    if norm in HARIC_TUTULAN_MUZELER or any(y in norm for y in HARIC_TUTULAN_MUZELER):
        return False
    if ham.startswith(("http://", "https://")) or any(k in norm for k in ("www.", "wikidata", "genid")):
        return False
    return True


def _muze_eslesir_mi(eser_muze: str, muze_ad: str) -> bool:
    if not _gecerli_muze_adi_mi(eser_muze) or not _gecerli_muze_adi_mi(muze_ad):
        return False
    e_norm, m_norm = _tr_normalize(eser_muze), _tr_normalize(muze_ad)
    if e_norm == m_norm:
        return True
    for anahtar, es_anlamlar in MUZE_ES_ANLAMLAR.items():
        meta = YURT_DISI_MUZE_META.get(anahtar)
        if meta and (_tr_normalize(meta["ad"]) == m_norm or m_norm in es_anlamlar):
            if any(ea == e_norm or ea in e_norm for ea in es_anlamlar):
                return True
    e_kisa, m_kisa = _kisa_muze_adi(eser_muze), _kisa_muze_adi(muze_ad)
    return bool(e_kisa and m_kisa and e_kisa == m_kisa)


def _yurt_disi_meta_bul(muze_adi: str):
    if not _gecerli_muze_adi_mi(muze_adi):
        return None, None
    norm = _tr_normalize(muze_adi)
    for anahtar, es_anlamlar in MUZE_ES_ANLAMLAR.items():
        if any(ea == norm or ea in norm for ea in es_anlamlar):
            return anahtar, YURT_DISI_MUZE_META[anahtar]
    for anahtar, meta in YURT_DISI_MUZE_META.items():
        m_norm, m_kisa = _tr_normalize(meta["ad"]), _kisa_muze_adi(meta["ad"])
        if norm == m_norm or (m_kisa and norm == m_kisa):
            return anahtar, meta
    return None, None


def _muze_dosya_bul(muze_key: str, muze_adi: str) -> str:
    dosya = MUZE_GORSEL_DOSYALARI.get(muze_key, "")
    if not dosya:
        hedef_norm = _tr_normalize(muze_adi).replace(" ", "")
        for aday_dosya in MUZE_GORSEL_DOSYALARI.values():
            govde = os.path.splitext(aday_dosya)[0].rstrip(".")
            if _tr_normalize(govde).replace(" ", "") == hedef_norm:
                dosya = aday_dosya
                break
    return dosya if _yerel_dosya_yolu(dosya) else ""


def _galeri_eserlerini_yukle():
    eserler = []
    if os.path.isfile(VERITABANI_YOLU):
        conn = None
        try:
            conn = sqlite3.connect(VERITABANI_YOLU)
            cur = conn.cursor()
            cur.execute("""
                SELECT
                    t.id, t.eser_adi, COALESCE(s.isim, 'Bilinmeyen Sanatçı') AS sanatci_adi,
                    COALESCE(t.yapilis_yili, '') AS yapilis_yili, COALESCE(t.akim, '') AS akim,
                    COALESCE(t.muze, '') AS muze, COALESCE(t.gorsel_url, '') AS gorsel_url
                FROM tablolar t
                LEFT JOIN sanatcilar s ON t.sanatci_id = s.id
                ORDER BY t.rowid ASC
            """)
            for idx, r in enumerate(cur.fetchall(), start=1):
                ad = (r[1] or "").strip()
                if not ad or _tr_normalize(ad) in KALDIRILACAK_ESER_ADLARI:
                    continue
                eid = int(r[0]) if r[0] and int(r[0]) > 0 else idx
                muze_ham = (r[5] or "").strip()
                gorsel_ham = (r[6] or "").strip()
                eserler.append({
                    "id": eid,
                    "ad": ad,
                    "sanatci": (r[2] or "Bilinmeyen Sanatçı").strip(),
                    "yil": str(r[3] or "").strip(),
                    "akim": (r[4] or "").strip(),
                    "muze": muze_ham if _gecerli_muze_adi_mi(muze_ham) else "",
                    "gorsel": _static_eser_url(eid, gorsel_ham),
                })
        except Exception:
            pass
        finally:
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass
    return eserler


def _kayitli_muze_rehberlerini_yukle() -> dict:
    rehberler = {}
    if not os.path.isfile(VERITABANI_YOLU):
        return rehberler
    conn = None
    try:
        conn = sqlite3.connect(VERITABANI_YOLU)
        cur = conn.cursor()
        cur.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' AND name='muze_rehberleri'
        """)
        if cur.fetchone():
            cur.execute("SELECT muze_adi, rehber_metni FROM muze_rehberleri")
            for muze_adi, metin in cur.fetchall():
                temiz_ad = (muze_adi or "").strip()
                temiz_metin = (metin or "").strip()
                if temiz_ad and temiz_metin:
                    rehberler[_tr_normalize(temiz_ad)] = temiz_metin
    except Exception:
        pass
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    return rehberler


def _gorsel_kimligi(url: str) -> str:
    temiz = str(url or "").split("?", 1)[0].strip().lower()
    return os.path.basename(temiz.rstrip("/"))


HARIC_GALERI_KELIMELERI = (
    "plan", "floorplan", "floor_plan", "map", "diagram", "kroki", "layout",
    "exterior", "facade", "outside", "dis_", "aerial", "satellite",
    "painting", "portrait", "self-portrait", "sculpture", "statue",
    "bust", "relief", "coin", "medal", "drawing", "sketch", "canvas",
)

IC_MEKAN_KELIMELERI = (
    "interior", "ic_", "gallery", "galeri", "hall", "salon", "room",
    "exhibition", "atrium", "courtyard", "staircase", "wing",
)


def _muze_galerilerini_yukle(muzeler_tum: list[dict], eserler_tum: list[dict] | None = None) -> dict:
    harita = {}
    if os.path.isfile(MUZE_GALERI_HARITASI_YOLU):
        try:
            with open(MUZE_GALERI_HARITASI_YOLU, "r", encoding="utf-8") as f:
                ham = json.load(f)
            if isinstance(ham, dict):
                for k, v in ham.items():
                    if not isinstance(v, list):
                        continue
                    temiz_yollar = []
                    for p in v:
                        if not isinstance(p, str):
                            continue
                        p_temiz = p.strip()
                        if p_temiz.startswith(("http://", "https://", "data:")):
                            temiz_yollar.append(p_temiz)
                            continue
                        rel = p_temiz.lstrip("/").replace("\\", "/")
                        if rel.startswith("app/"):
                            rel = rel[4:]
                        if os.path.isfile(os.path.join(KLASOR, rel)):
                            temiz_yollar.append("/app/" + rel)
                    if temiz_yollar:
                        harita[str(k)] = temiz_yollar
        except Exception:
            pass

    sonuc = {}
    for m in muzeler_tum:
        mid = m["id"]
        anahtar = mid.replace("yd_", "")
        afis = (m.get("gorsel_buyuk") or m.get("gorsel") or "").strip()
        afis_kimlik = _gorsel_kimligi(afis)

        ham_liste = list(harita.get(mid) or harita.get(anahtar) or [])
        ic_mekan = []
        diger = []
        for url in ham_liste:
            kim = _gorsel_kimligi(url)
            if not url or (afis_kimlik and (url == afis or kim == afis_kimlik)):
                continue
            if any(etiket in kim for etiket in HARIC_GALERI_KELIMELERI):
                continue
            if any(etiket in kim for etiket in IC_MEKAN_KELIMELERI):
                ic_mekan.append(url)
            else:
                diger.append(url)

        serit = []
        gorulen = set()
        for url in (ic_mekan + diger):
            kim = _gorsel_kimligi(url)
            if kim in gorulen:
                continue
            gorulen.add(kim)
            serit.append(url)
            if len(serit) >= 5:
                break

        sonuc[mid] = serit
    return sonuc


def _muze_rehber_metni_hazirla(muze: dict, ozel_rehber: str = "") -> str:
    if ozel_rehber:
        return ozel_rehber

    temel_detay = (muze.get("detay_yazi") or "").strip()
    ad = (muze.get("ad") or "Bu müze").strip()
    sehir = (muze.get("sehir") or "").strip()
    ulke = (muze.get("ulke") or "").strip()
    kurulus = (muze.get("kurulus") or "").strip()
    konum_metni = f"{ulke}, {sehir}".strip(", ")

    kurulus_cumlesi = (
        f"Kuruluş geçmişi {kurulus} dönemine dayanan {ad}, {konum_metni} hattında sanat, tarih ve kültürel mirası bir araya getiren seçkin kurumlardan biridir."
        if kurulus and konum_metni
        else f"{ad}, sanat ve kültür mirasını izleyiciyle buluşturan önemli bir kurumdur."
    )
    onem_cumlesi = (
        "Sanat tarihi açısından bu tür müzeleri değerli kılan temel unsur; tekil yapıtları yalnızca kendi döneminin nesneleri olarak değil, insanlığın estetik arayışlarını, malzeme ve teknik birikimini ve kültürel dönüşümlerini bütüncül bir bağlamda izlemeye olanak sunmasıdır."
    )
    return " ".join([p for p in (temel_detay, kurulus_cumlesi, onem_cumlesi) if p])


def muze_rehberi_uret_ve_kaydet(muze_adi: str, istemci=None):
    api_anahtari = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_anahtari and istemci is None:
        return None

    if istemci is None:
        from google import genai
        istemci = genai.Client(api_key=api_anahtari)

    _, meta = _yurt_disi_meta_bul(muze_adi)
    tr_eslesme = next((m for m in TURKIYE_MUZELERI if _muze_eslesir_mi(muze_adi, m["ad"])), None)
    kaynak_meta = meta or tr_eslesme or {"ad": muze_adi, "sehir": "", "ulke": "", "kurulus": "", "detay_yazi": ""}

    istem = (
        "Sen bir sanat tarihi asistanısın. Aşağıdaki müze hakkında genel,"
        " gerçekçi, akıcı ve sanat tarihi odaklı bir Türkçe tanıtım metni"
        " yaz.\n\n"
        f"Müze Adı: {kaynak_meta.get('ad') or muze_adi}\n"
        f"Konum: {kaynak_meta.get('ulke', '')}, {kaynak_meta.get('sehir', '')}\n"
        f"Kuruluş Bilgisi: {kaynak_meta.get('kurulus', 'Bilinmiyor')}\n"
        f"Mevcut Özet: {kaynak_meta.get('detay_yazi', '')}\n\n"
        "Kurallar:\n"
        "1. Herhangi bir kişisel galeriden, kullanıcı koleksiyonundan veya"
        " belirli bir galerideki eser/sanatçı listelerinden bahsetme.\n"
        "2. Müzenin neden önemli olduğunu, sanat tarihi açısından değerini ve"
        " koleksiyon karakterini genel ve nesnel bir üslupla açıkla.\n"
        "3. Emin olmadığın tarih veya bilgi uydurma."
    )

    yanit = istemci.models.generate_content(
        model=GEMINI_MODEL_ADI,
        contents=[istem],
    )
    metin = (getattr(yanit, "text", None) or "").strip()
    if not metin:
        return None

    conn = None
    try:
        db_klasor = os.path.dirname(VERITABANI_YOLU)
        if db_klasor:
            os.makedirs(db_klasor, exist_ok=True)
        conn = sqlite3.connect(VERITABANI_YOLU)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS muze_rehberleri (
                muze_adi TEXT PRIMARY KEY,
                rehber_metni TEXT NOT NULL
            )
        """)
        kanonik_ad = kaynak_meta.get("ad") or muze_adi
        cur.execute(
            "INSERT OR REPLACE INTO muze_rehberleri (muze_adi, rehber_metni) VALUES (?, ?)",
            (kanonik_ad, metin),
        )
        conn.commit()
        _sayfa_verisi_hazirla.clear()
    except Exception:
        pass
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass

    return metin


def _muze_kaydi_olustur(muze_id: str, meta: dict, eser_sayisi: int = 0) -> dict:
    sehir, ulke = meta["sehir"], meta["ulke"]
    kurulus = meta.get("kurulus") or "Tarihi Müze"
    anahtar = muze_id.replace("yd_", "")
    return {
        "id": muze_id,
        "ad": meta["ad"],
        "sehir": sehir,
        "ulke": ulke,
        "bolge": meta.get("bolge") or "Avrupa",
        "ikon": meta.get("ikon") or "🏛️",
        "gorsel": _static_muze_url(anahtar, "k"),
        "gorsel_buyuk": _static_muze_url(anahtar, "b"),
        "oncelik": meta.get("oncelik") or 40,
        "kurulus": kurulus,
        "ziyaretci": meta.get("ziyaretci") or "Uluslararası Sanat Müzesi",
        "gercek_eser_sayisi": meta.get("gercek_eser_sayisi") or "Geniş Koleksiyon",
        "ulke_sehir": f"{ulke}, {sehir}",
        "detay_yazi": meta.get("detay_yazi") or "",
        "eser_sayisi": eser_sayisi,
        "aciklama": f"{ulke}, {sehir} • Kuruluş: {kurulus}",
    }


def _muzeleri_hazirla(eserler):
    tr_muze_adlari = {m["ad"] for m in TURKIYE_MUZELERI}
    yurt_disi_kayitli = {}

    for meta_key in ONCELIKLI_ANA_MUZELER:
        meta = YURT_DISI_MUZE_META.get(meta_key)
        if meta:
            yurt_disi_kayitli[meta["ad"]] = _muze_kaydi_olustur(f"yd_{meta_key}", meta, 0)

    tr_kayitlar = {
        m["id"]: {
            **m,
            "gorsel": _static_muze_url(m["id"], "k"),
            "gorsel_buyuk": _static_muze_url(m["id"], "b"),
            "gercek_eser_sayisi": m.get("gercek_eser_sayisi") or "Koleksiyon Seçkisi",
            "eser_sayisi": 0,
            "ulke_sehir": f"{m['ulke']}, {m['sehir']}",
            "aciklama": f"{m['ulke']}, {m['sehir']} • Kuruluş: {m['kurulus']}",
        }
        for m in sorted(TURKIYE_MUZELERI, key=lambda x: (x.get("oncelik", 50), x["ad"]))
    }

    eslesme_sozlugu = {}
    for m_id, m_obj in tr_kayitlar.items():
        for aday in (_tr_normalize(m_obj["ad"]), _kisa_muze_adi(m_obj["ad"])):
            if aday:
                eslesme_sozlugu[aday] = ("tr", m_id)

    for meta_key, meta in YURT_DISI_MUZE_META.items():
        for ea in MUZE_ES_ANLAMLAR.get(meta_key, []):
            n = _tr_normalize(ea)
            if n:
                eslesme_sozlugu[n] = ("yd", meta_key)
        for aday in (_tr_normalize(meta["ad"]), _kisa_muze_adi(meta["ad"])):
            if aday:
                eslesme_sozlugu[aday] = ("yd", meta_key)

    for e in eserler:
        muze_adi = (e.get("muze") or "").strip()
        if not _gecerli_muze_adi_mi(muze_adi):
            continue
        e_norm = _tr_normalize(muze_adi)
        e_kisa = _kisa_muze_adi(muze_adi)
        hedef = eslesme_sozlugu.get(e_norm) or eslesme_sozlugu.get(e_kisa)
        if not hedef:
            continue
        tur, key = hedef
        if tur == "tr":
            tr_kayitlar[key]["eser_sayisi"] += 1
            continue
        if any(_muze_eslesir_mi(muze_adi, tr_ad) for tr_ad in tr_muze_adlari):
            continue
        meta = YURT_DISI_MUZE_META.get(key)
        if not meta:
            continue
        dosya_adi = _muze_dosya_bul(key, meta["ad"])
        if not dosya_adi and key not in ONCELIKLI_ANA_MUZELER:
            continue
        sehir, ulke = meta["sehir"], meta["ulke"]
        if not sehir or not ulke or sehir == "Diğer" or ulke == "Diğer":
            continue
        kanonik_ad = meta["ad"]
        if kanonik_ad not in yurt_disi_kayitli:
            yurt_disi_kayitli[kanonik_ad] = _muze_kaydi_olustur(f"yd_{key}", meta, 0)
        yurt_disi_kayitli[kanonik_ad]["eser_sayisi"] += 1

    yurt_disi_liste = sorted(
        [
            m for m in yurt_disi_kayitli.values()
            if m["eser_sayisi"] > 0 or m["id"].replace("yd_", "") in ONCELIKLI_ANA_MUZELER
        ],
        key=lambda x: (x.get("oncelik", 40), x["ad"]),
    )
    tr_liste = sorted(tr_kayitlar.values(), key=lambda x: (x.get("oncelik", 50), x["ad"]))
    return yurt_disi_liste + tr_liste


@st.cache_resource(show_spinner=False)
def _sayfa_verisi_hazirla_cached(_db_mtime: float, _muze_mtime: float, _eser_mtime: float, _galeri_mtime: float):
    eserler_tum = _galeri_eserlerini_yukle()
    muzeler_tum = _muzeleri_hazirla(eserler_tum)
    kayitli_rehberler = _kayitli_muze_rehberlerini_yukle()
    muze_galerileri = _muze_galerilerini_yukle(muzeler_tum, eserler_tum)

    muze_rehberleri_haritasi = {}
    for m in muzeler_tum:
        ozel = kayitli_rehberler.get(_tr_normalize(m["ad"]), "")
        muze_rehberleri_haritasi[m["id"]] = _muze_rehber_metni_hazirla(m, ozel)

    ulkeler_sirali = sorted(
        {m["ulke"] for m in muzeler_tum if m.get("ulke") and m["ulke"] not in {"Dünya", "Uluslararası", "Diğer"}} | {"Türkiye"},
        key=lambda x: (0 if x == "Türkiye" else 1, x),
    )

    sehir_haritasi = {}
    for m in muzeler_tum:
        if m.get("ulke") and m.get("sehir") and "Diğer" not in (m["ulke"], m["sehir"]):
            sehir_haritasi.setdefault(m["ulke"], set()).add(m["sehir"])
    sehir_haritasi["Türkiye"] = set(TUM_ILLER_81)
    for u in list(sehir_haritasi.keys()):
        sehir_haritasi[u] = sorted(sehir_haritasi[u], key=lambda s: s.replace("İ", "I"))

    arka_hedef = os.path.join(STATIC_ARKA_KLASORU, "galeri_arka.jpg")
    if os.path.isfile(arka_hedef):
        arka_plan_css = (
            "linear-gradient(155deg, rgba(24, 18, 15, 0.72) 0%, rgba(18, 13, 11, 0.78) 52%, rgba(13, 10, 9, 0.84) 100%),"
            ' url("/app/static/arka/galeri_arka.jpg") center center / cover no-repeat fixed'
        )
    else:
        arka_b64 = _resim_b64(ARKA_PLAN_DOSYASI)
        if arka_b64:
            mime = _mime_turu(ARKA_PLAN_DOSYASI)
            arka_plan_css = (
                "linear-gradient(155deg, rgba(24, 18, 15, 0.72) 0%, rgba(18, 13, 11, 0.78) 52%, rgba(13, 10, 9, 0.84) 100%),"
                f' url("data:{mime};base64,{arka_b64}") center center / cover no-repeat fixed'
            )
        else:
            arka_plan_css = (
                "radial-gradient(ellipse at 65% 22%, rgba(168, 118, 72, 0.22) 0%, transparent 52%),"
                " linear-gradient(155deg, #241b16 0%, #171210 52%, #110d0c 100%)"
            )

    muzeler_json = json.dumps(muzeler_tum, ensure_ascii=False)
    eserler_json = json.dumps(eserler_tum, ensure_ascii=False)
    return (
        muzeler_json,
        eserler_json,
        json.dumps(ulkeler_sirali, ensure_ascii=False),
        json.dumps(sehir_haritasi, ensure_ascii=False),
        json.dumps(MUZE_ES_ANLAMLAR, ensure_ascii=False),
        json.dumps(muze_rehberleri_haritasi, ensure_ascii=False),
        json.dumps(muze_galerileri, ensure_ascii=False),
        arka_plan_css,
        len(muzeler_json.encode("utf-8")),
        len(eserler_json.encode("utf-8")),
    )


class _SayfaVerisiProxy:
    def __call__(self):
        db_m, muze_m, eser_m, galeri_m = _sayfa_verisi_anahtari()
        return _sayfa_verisi_hazirla_cached(db_m, muze_m, eser_m, galeri_m)

    def clear(self):
        _sayfa_verisi_hazirla_cached.clear()


_sayfa_verisi_hazirla = _SayfaVerisiProxy()


def render_muzeler():
    kullanici_ham = str(st.session_state.get("kullanici", "Elif"))
    kullanici = html.escape(kullanici_ham)
    kullanici_js = json.dumps(kullanici_ham, ensure_ascii=False)

    st.markdown(
        """
        <style>
        #MainMenu, header, footer, [data-testid="stHeader"] {display: none !important;}
        .stApp, [data-testid="stAppViewContainer"], .main {
            background: #141010 !important;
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

    (
        muzeler_js,
        eserler_js,
        ulkeler_js,
        sehir_haritasi_js,
        es_anlamlar_js,
        muze_rehberleri_js,
        muze_galerileri_js,
        arka_plan_css,
        muzeler_bayt,
        eserler_bayt,
    ) = _sayfa_verisi_hazirla()

    html_icerik = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,400;1,500&display=swap" rel="stylesheet">
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    background: {arka_plan_css};
    font-family: 'Cormorant Garamond', Georgia, serif;
    color: #f3e4cf;
    min-height: 100vh;
    width: 100%;
    display: flex;
    overflow-x: hidden;
}}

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

.ana-icerik {{
    margin-left: 260px;
    width: calc(100% - 260px);
    padding: 22px 30px 42px 30px;
    min-height: 100vh;
}}
.ust-satir {{
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 18px;
    margin-bottom: 18px;
}}
.baslik-grubu {{ display: flex; align-items: center; gap: 14px; }}
.buyuk-muze-ikon {{ font-size: 38px; color: #e3bc89; line-height: 1; }}
.sayfa-baslik {{ font-size: 44px; font-weight: 600; color: #f5e6d0; line-height: 1.02; }}
.sayfa-alt-baslik {{ font-style: italic; font-size: 17.5px; color: #c9a77e; margin-top: 3px; }}
.sag-aksiyonlar {{ display: flex; align-items: center; gap: 12px; margin-top: 6px; }}
.arama-kutu {{
    width: 310px;
    height: 40px;
    background: rgba(24, 18, 15, 0.85);
    border: 1px solid rgba(214, 173, 124, 0.34);
    border-radius: 999px;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 0 16px;
}}
.arama-kutu input {{
    background: transparent;
    border: none;
    outline: none;
    color: #f3e4cf;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 16px;
    width: 100%;
}}
.profil-daire {{
    width: 40px;
    height: 40px;
    border-radius: 50%;
    border: 1px solid rgba(214, 173, 124, 0.45);
    background: rgba(29, 22, 18, 0.9);
    color: #e3bc89;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    cursor: pointer;
    flex-shrink: 0;
}}
.filtre-satir {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 18px;
}}
.bolge-haplar {{ display: flex; align-items: center; flex-wrap: wrap; gap: 9px; }}
.bolge-btn {{
    background: rgba(26, 20, 17, 0.85);
    border: 1px solid rgba(214, 173, 124, 0.32);
    color: #e4c69e;
    border-radius: 999px;
    padding: 6px 15px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 15.5px;
    font-weight: 600;
    cursor: pointer;
}}
.bolge-btn.aktif {{
    background: linear-gradient(90deg, #c99c63 0%, #dfb884 100%);
    color: #1b130e;
    border-color: #e5be8b;
}}
.filtrele-kapsayici {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
.filtre-secim {{
    background: rgba(26, 20, 17, 0.92);
    border: 1px solid rgba(214, 173, 124, 0.38);
    color: #ebd0ab;
    border-radius: 999px;
    padding: 6px 14px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 15.5px;
    font-weight: 600;
    outline: none;
    cursor: pointer;
}}
.filtre-secim option {{ background: #1a1310; color: #f3e4cf; }}
.filtre-sifirla {{
    background: rgba(26, 20, 17, 0.85);
    border: 1px solid rgba(214, 173, 124, 0.32);
    color: #d7ae7a;
    border-radius: 999px;
    padding: 6px 13px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 14.5px;
    font-style: italic;
    cursor: pointer;
}}
.muze-liste {{ display: flex; flex-direction: column; gap: 12px; }}
.muze-kart {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    background: rgba(26, 20, 17, 0.9);
    border: 1px solid rgba(214, 173, 124, 0.28);
    border-radius: 18px;
    padding: 12px 22px 12px 14px;
    cursor: pointer;
    content-visibility: auto;
    contain-intrinsic-size: 0 102px;
    will-change: transform;
    transition: border-color 0.16s ease, transform 0.16s ease;
}}
.muze-kart:hover {{ border-color: rgba(229, 192, 142, 0.65); transform: translateX(2px); }}
.muze-sol {{ display: flex; align-items: center; gap: 20px; min-width: 0; flex: 1; }}
.muze-rozet {{
    width: 92px;
    height: 76px;
    border-radius: 20px;
    border: 1px solid rgba(214, 173, 124, 0.35);
    background: linear-gradient(145deg, #382a23, #1b1518);
    color: #e6c59c;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32px;
    flex-shrink: 0;
    overflow: hidden;
}}
.muze-rozet img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.muze-bilgi {{ min-width: 0; flex: 1; }}
.muze-ad {{ font-size: 23px; font-weight: 600; color: #f5e6d0; line-height: 1.15; margin-bottom: 3px; }}
.muze-konum {{ font-size: 14.5px; color: #c8a77e; margin-bottom: 5px; }}
.muze-aciklama {{ font-size: 15px; color: #b79b79; line-height: 1.35; }}
.muze-ok-kutu {{ color: #d6b287; font-size: 22px; flex-shrink: 0; padding-left: 8px; }}
.geri-btn {{
    background: rgba(26, 20, 17, 0.9);
    border: 1px solid rgba(214, 173, 124, 0.42);
    color: #f3e2c8;
    border-radius: 999px;
    padding: 7px 18px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    margin-bottom: 16px;
}}
.muze-detay-baslik-kart {{
    background: rgba(26, 20, 17, 0.92);
    border: 1px solid rgba(214, 173, 124, 0.36);
    border-radius: 18px;
    padding: 22px 24px;
    margin-bottom: 20px;
}}
.muze-detay-ust {{
    display: flex;
    align-items: center;
    gap: 22px;
    flex-wrap: wrap;
}}
.muze-detay-kapak {{
    width: 240px;
    height: 165px;
    border-radius: 16px;
    overflow: hidden;
    border: 1px solid rgba(214, 173, 124, 0.4);
    flex-shrink: 0;
    background: #241b16;
}}
.muze-detay-kapak img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.muze-galeri-serit {{
    display: flex;
    gap: 10px;
    margin-top: 14px;
    overflow-x: auto;
    padding-bottom: 4px;
}}
.muze-galeri-thumb {{
    width: 128px;
    height: 86px;
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(214, 173, 124, 0.32);
    background: #1a1310;
    cursor: pointer;
    flex-shrink: 0;
    padding: 0;
    transition: border-color 0.16s ease, transform 0.16s ease;
}}
.muze-galeri-thumb img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}}
.muze-galeri-thumb.aktif,
.muze-galeri-thumb:hover {{
    border-color: #e6be8a;
    transform: translateY(-1px);
}}
.muze-detay-ad {{ font-size: 34px; font-weight: 700; color: #f5e6d0; line-height: 1.1; }}
.muze-detay-alt {{ font-size: 17px; color: #cfa97c; margin-top: 6px; }}
.muze-detay-paragraf {{
    font-size: 17.5px;
    line-height: 1.65;
    color: #ead5b7;
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid rgba(214, 173, 124, 0.18);
}}
.muze-detay-baslik-satir {{
    font-size: 14px;
    font-weight: 700;
    color: #dfb884;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    margin-bottom: 6px;
}}
.muze-bilgi-grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid rgba(214, 173, 124, 0.18);
}}
.muze-bilgi-kutu {{
    background: rgba(18, 13, 11, 0.65);
    border: 1px solid rgba(214, 173, 124, 0.2);
    border-radius: 12px;
    padding: 12px 14px;
}}
.muze-bilgi-etiket {{ font-size: 13px; color: #c49e72; text-transform: uppercase; letter-spacing: 0.4px; }}
.muze-bilgi-deger {{ font-size: 17px; color: #f4e5cf; margin-top: 4px; line-height: 1.35; }}
.eser-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}
.eser-kart {{
    background: rgba(24, 18, 15, 0.88);
    border: 1px solid rgba(214, 173, 124, 0.3);
    border-radius: 16px;
    overflow: hidden;
    cursor: pointer;
    content-visibility: auto;
    contain-intrinsic-size: 0 280px;
}}
.eser-kart:hover {{ border-color: rgba(229, 192, 142, 0.7); }}
.eser-gorsel {{ width: 100%; height: 205px; background: #231a15; overflow: hidden; }}
.eser-gorsel img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.eser-govde {{ padding: 12px 14px; }}
.eser-ad {{ font-size: 19px; font-weight: 700; color: #f5e6d0; }}
.eser-sanatci {{ font-style: italic; font-size: 15px; color: #c9a77e; margin-top: 3px; }}
.bos-uyari {{
    text-align: center;
    padding: 42px 20px;
    border: 1px dashed rgba(214, 173, 124, 0.35);
    border-radius: 16px;
    color: #d4b48c;
    font-size: 18px;
    background: rgba(22, 16, 13, 0.65);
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
            <div class="menu-item" onclick="sayfayaGit('sozluk')"><span class="menu-ikon">📖</span><span>Sanat Sözlüğü</span></div>
            <div class="menu-item aktif" onclick="sayfayaGit('muzeler')"><span class="menu-ikon">🏛️</span><span>Müzeler</span></div>
            <div class="menu-item" onclick="sayfayaGit('ayarlar')"><span class="menu-ikon">⚙️</span><span>Ayarlar</span></div>
        </div>
        <div class="menu-alt-not">
            Sanat, keşfetmekle başlar...<br><strong>Hoş geldin, {kullanici}</strong>
        </div>
    </aside>

    <main class="ana-icerik">
        <div class="ust-satir">
            <div class="baslik-grubu">
                <div class="buyuk-muze-ikon">🏛️</div>
                <div>
                    <div class="sayfa-baslik">Müzeler</div>
                    <div class="sayfa-alt-baslik">Sanatın izinde, dünyanın en özel müzelerini keşfet!</div>
                </div>
            </div>
            <div class="sag-aksiyonlar">
                <div class="arama-kutu">
                    <span>🔍</span>
                    <input id="muzeArama" type="text" placeholder="Müze, şehir veya eser ara..." oninput="aramaTetikle()">
                </div>
                <div class="profil-daire" title="{kullanici}" onclick="sayfayaGit('ayarlar')">👤</div>
            </div>
        </div>

        <div id="filtreSatir" class="filtre-satir">
            <div class="bolge-haplar" id="bolgeHaplar">
                <button class="bolge-btn aktif" data-bolge="Tümü" onclick="bolgeSec('Tümü', this)">⊞ Tümü</button>
                <button class="bolge-btn" data-bolge="Avrupa" onclick="bolgeSec('Avrupa', this)">🌐 Avrupa</button>
                <button class="bolge-btn" data-bolge="Asya" onclick="bolgeSec('Asya', this)">🌐 Asya</button>
                <button class="bolge-btn" data-bolge="Amerika" onclick="bolgeSec('Amerika', this)">🌐 Amerika</button>
                <button class="bolge-btn" data-bolge="Türkiye" onclick="bolgeSec('Türkiye', this)">📍 Türkiye</button>
            </div>
            <div class="filtrele-kapsayici">
                <select id="ulkeSecim" class="filtre-secim" onchange="ulkeDegisti()">
                    <option value="">Ülke Seç</option>
                </select>
                <select id="sehirSecim" class="filtre-secim" onchange="sehirDegisti()" style="display:none;">
                    <option value="">Şehir Seç</option>
                </select>
                <button class="filtre-sifirla" type="button" onclick="filtreleriSifirla()">Temizle</button>
            </div>
        </div>

        <div id="icerikAlani"></div>
    </main>

<script>
const MUZELER = {muzeler_js};
const ESERLER = {eserler_js};
const ULKELER = {ulkeler_js};
const SEHIR_HARITASI = {sehir_haritasi_js};
const ES_ANLAMLAR = {es_anlamlar_js};
const MUZE_REHBERLERI = {muze_rehberleri_js};
const MUZE_GALERILERI = {muze_galerileri_js};
const AKTIF_KULLANICI = {kullanici_js};

const SCROLL_ANAHTAR_LISTE = "sanat_pusulasi_muzeler_scroll_liste_" + AKTIF_KULLANICI;
const SCROLL_ANAHTAR_DETAY = "sanat_pusulasi_muzeler_scroll_detay_" + AKTIF_KULLANICI;
const ACIK_MUZE_ANAHTAR = "sanat_pusulasi_acik_muze_" + AKTIF_KULLANICI;
const HEDEF_MUZE_ADI_ANAHTAR = "sanat_pusulasi_hedef_muze_adi_" + AKTIF_KULLANICI;
const SON_SAYFA_ANAHTAR = "sanat_pusulasi_son_sayfa_" + AKTIF_KULLANICI;

let seciliBolge = "Tümü";
let seciliUlke = "";
let seciliSehir = "";
let acikMuzeId = "";
let aramaZamanlayici = null;
let SON_LISTELENEN_MUZE_ESERLERI = [];
let gorunenLimit = {VARSAYILAN_GORUNEN_LIMIT};

const MUZE_ESER_INDEKSI = new Map();
const MUZE_ARAMA_METNI_INDEKSI = new Map();

function muzeGorselAl(muze, buyuk = false) {{
    if (!muze) return "";
    return buyuk ? (muze.gorsel_buyuk || muze.gorsel || "") : (muze.gorsel || "");
}}

function muzeGaleriSec(btn) {{
    if (!btn) return;
    const url = btn.dataset.url || "";
    const yedekUrl = btn.dataset.fallback || "";
    const img = document.getElementById("muzeDetayKapakImg");
    if (img && url) {{
        img.dataset.fallback = yedekUrl;
        img.dataset.fallbackUsed = "";
        img.style.display = "block";
        img.src = url;
    }}
    const kapsayici = btn.parentElement;
    if (kapsayici) {{
        kapsayici.querySelectorAll(".muze-galeri-thumb").forEach(el => el.classList.remove("aktif"));
    }}
    btn.classList.add("aktif");
}}

function kapakYedekVeyaGizle(img) {{
    if (!img) return;
    const fb = img.dataset.fallback || "";
    if (fb && img.src !== fb && !img.dataset.fallbackUsed) {{
        img.dataset.fallbackUsed = "1";
        img.src = fb;
        return;
    }}
    img.style.display = "none";
}}

function dahaFazlaMuzeGoster() {{
    gorunenLimit += {VARSAYILAN_GORUNEN_LIMIT};
    sayfayiCiz();
}}

function aramaTetikle() {{
    if (!acikMuzeId) gorunenLimit = {VARSAYILAN_GORUNEN_LIMIT};
    if (aramaZamanlayici) clearTimeout(aramaZamanlayici);
    aramaZamanlayici = setTimeout(() => sayfayiCiz(), 120);
}}

function aramaCubugunuGuncelle(muzeIcindeMi) {{
    const aramaEl = document.getElementById("muzeArama");
    if (!aramaEl) return;
    aramaEl.placeholder = muzeIcindeMi ? "Eser ara..." : "Müze, şehir veya eser ara...";
}}

function depoYaz(anahtar, deger) {{
    const strDeger = String(deger);
    try {{
        if (window.parent && window.parent.localStorage) {{
            window.parent.localStorage.setItem(anahtar, strDeger);
        }}
    }} catch (e) {{}}
    try {{
        if (window.top && window.top.localStorage && window.top.localStorage !== window.parent.localStorage) {{
            window.top.localStorage.setItem(anahtar, strDeger);
        }}
    }} catch (e) {{}}
    try {{
        sessionStorage.setItem(anahtar, strDeger);
    }} catch (e) {{}}
}}

function depoOku(anahtar) {{
    try {{
        if (window.parent && window.parent.localStorage) {{
            const v = window.parent.localStorage.getItem(anahtar);
            if (v !== null && v !== undefined) return v;
        }}
    }} catch (e) {{}}
    try {{
        if (window.top && window.top.localStorage) {{
            const v = window.top.localStorage.getItem(anahtar);
            if (v !== null && v !== undefined) return v;
        }}
    }} catch (e) {{}}
    try {{
        return sessionStorage.getItem(anahtar);
    }} catch (e) {{
        return null;
    }}
}}

function depoSil(anahtar) {{
    try {{
        if (window.parent && window.parent.localStorage) {{
            window.parent.localStorage.removeItem(anahtar);
        }}
    }} catch (e) {{}}
    try {{
        if (window.top && window.top.localStorage) {{
            window.top.localStorage.removeItem(anahtar);
        }}
    }} catch (e) {{}}
    try {{
        sessionStorage.removeItem(anahtar);
    }} catch (e) {{}}
}}

function scrollKonumuAl() {{
    const winY = window.scrollY || window.pageYOffset || document.documentElement.scrollTop || document.body.scrollTop || 0;
    let parentY = 0;
    try {{
        parentY = window.parent.scrollY || window.parent.pageYOffset || window.parent.document.documentElement.scrollTop || 0;
    }} catch (e) {{}}
    return {{ winY, parentY }};
}}

function scrollKonumuKaydet(anahtar) {{
    const pos = scrollKonumuAl();
    depoYaz(anahtar, JSON.stringify(pos));
}}

function scrollKonumuOku(anahtar) {{
    const raw = depoOku(anahtar);
    if (!raw) return null;
    try {{ return JSON.parse(raw); }} catch (e) {{ return null; }}
}}

function scrollKonumuUygula(pos) {{
    if (!pos) return;
    const uygula = () => {{
        try {{ window.scrollTo(0, pos.winY || 0); }} catch (e) {{}}
        try {{ window.parent.scrollTo(0, pos.parentY || pos.winY || 0); }} catch (e) {{}}
    }};
    requestAnimationFrame(() => {{
        uygula();
        setTimeout(uygula, 60);
    }});
}}

function sayfayaGit(hedef) {{
    scrollKonumuKaydet(SCROLL_ANAHTAR_LISTE);
    if (hedef !== "muzeler") {{
        acikMuzeyiTemizle();
    }}
    depoYaz(SON_SAYFA_ANAHTAR, hedef);
    try {{
        const pDoc = window.parent.document;
        const btn = pDoc.querySelector(".st-key-gecis_" + hedef + " button");
        if (btn) {{ btn.click(); return; }}
        const u = new URL(window.parent.location.href);
        u.searchParams.set("sayfa", hedef);
        window.parent.location.href = u.toString();
    }} catch (e) {{
        try {{
            const u = new URL(window.top.location.href);
            u.searchParams.set("sayfa", hedef);
            window.top.location.href = u.toString();
        }} catch (err) {{}}
    }}
}}

function trNorm(str) {{
    return String(str || "")
        .replace(/İ/g, "i").replace(/I/g, "ı").toLowerCase()
        .replace(/ğ/g, "g").replace(/ü/g, "u").replace(/ş/g, "s")
        .replace(/ı/g, "i").replace(/ö/g, "o").replace(/ç/g, "c").trim();
}}

function kisaMuzeAd(str) {{
    return trNorm(
        String(str || "")
            .replace(/Sanat Müzesi/gi, "")
            .replace(/Müzesi/gi, "")
            .replace(/Galerisi/gi, "")
            .replace(/Musée/gi, "")
            .replace(/Museum/gi, "")
    );
}}

function dosyaKimligi(url) {{
    return String(url || "").split("?")[0].split("/").pop().toLowerCase();
}}

function esc(str) {{
    return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}}

function acikMuzeyiTemizle() {{
    acikMuzeId = "";
    depoSil(ACIK_MUZE_ANAHTAR);
    depoSil(HEDEF_MUZE_ADI_ANAHTAR);
}}

function indeksleriKur() {{
    MUZE_ESER_INDEKSI.clear();
    MUZE_ARAMA_METNI_INDEKSI.clear();
    for (let i = 0; i < MUZELER.length; i++) {{
        MUZE_ESER_INDEKSI.set(MUZELER[i].id, []);
    }}
    for (let i = 0; i < ESERLER.length; i++) {{
        const e = ESERLER[i];
        const eMuze = trNorm(e && e.muze);
        if (!eMuze) continue;
        const eKisa = kisaMuzeAd(e.muze);
        for (let j = 0; j < MUZELER.length; j++) {{
            const m = MUZELER[j];
            const anahtar = String(m.id || "").replace("yd_", "");
            const esAnlamlar = ES_ANLAMLAR[anahtar] || [];
            const mNorm = trNorm(m.ad);
            const mKisa = kisaMuzeAd(m.ad);
            if (
                esAnlamlar.some(ea => eMuze === ea || eMuze.includes(ea)) ||
                eMuze === mNorm ||
                (mKisa && eKisa && eKisa === mKisa)
            ) {{
                const liste = MUZE_ESER_INDEKSI.get(m.id);
                if (!liste.some(item => item.id === e.id)) {{
                    liste.push(e);
                }}
            }}
        }}
    }}
    for (let i = 0; i < MUZELER.length; i++) {{
        const m = MUZELER[i];
        const anahtar = String(m.id || "").replace("yd_", "");
        const esAnlamlar = (ES_ANLAMLAR[anahtar] || []).join(" ");
        const eserler = MUZE_ESER_INDEKSI.get(m.id) || [];
        const eserMetin = eserler.map(e => `${{e.ad}} ${{e.sanatci}} ${{e.yil}} ${{e.akim}}`).join(" ");
        MUZE_ARAMA_METNI_INDEKSI.set(
            m.id,
            trNorm(`${{m.ad}} ${{esAnlamlar}} ${{m.sehir}} ${{m.ulke}} ${{m.bolge}} ${{m.kurulus}} ${{m.detay_yazi}} ${{m.aciklama}} ${{eserMetin}}`)
        );
    }}
}}

function secenekleriHazirla() {{
    const ulkeEl = document.getElementById("ulkeSecim");
    const frag = document.createDocumentFragment();
    ULKELER.forEach(u => {{
        const opt = document.createElement("option");
        opt.value = u;
        opt.textContent = u;
        frag.appendChild(opt);
    }});
    ulkeEl.appendChild(frag);
}}

function sehirSeciminiGuncelle() {{
    const sehirEl = document.getElementById("sehirSecim");
    if (!seciliUlke) {{
        seciliSehir = "";
        sehirEl.innerHTML = `<option value="">Şehir Seç</option>`;
        sehirEl.style.display = "none";
        return;
    }}
    const sehirler = SEHIR_HARITASI[seciliUlke] || [];
    sehirEl.innerHTML = `<option value="">Şehir Seç (${{sehirler.length}})</option>` +
        sehirler.map(s => `<option value="${{esc(s)}}">${{esc(s)}}</option>`).join("");
    sehirEl.value = sehirler.includes(seciliSehir) ? seciliSehir : "";
    if (!sehirEl.value) seciliSehir = "";
    sehirEl.style.display = "inline-block";
}}

function bolgeHapiniSenkronla() {{
    document.querySelectorAll(".bolge-btn").forEach(b => {{
        b.classList.toggle("aktif", b.dataset.bolge === seciliBolge);
    }});
}}

function bolgeSec(bolge, el) {{
    acikMuzeyiTemizle();
    gorunenLimit = {VARSAYILAN_GORUNEN_LIMIT};
    seciliBolge = bolge;
    if (bolge === "Türkiye") {{
        seciliUlke = "Türkiye";
        document.getElementById("ulkeSecim").value = "Türkiye";
    }} else if (seciliUlke === "Türkiye") {{
        seciliUlke = "";
        seciliSehir = "";
        document.getElementById("ulkeSecim").value = "";
    }}
    sehirSeciminiGuncelle();
    bolgeHapiniSenkronla();
    if (el) el.classList.add("aktif");
    sayfayiCiz();
}}

function ulkeDegisti() {{
    acikMuzeyiTemizle();
    gorunenLimit = {VARSAYILAN_GORUNEN_LIMIT};
    seciliUlke = document.getElementById("ulkeSecim").value;
    seciliSehir = "";
    sehirSeciminiGuncelle();
    if (seciliUlke === "Türkiye") {{
        seciliBolge = "Türkiye";
    }} else if (seciliUlke) {{
        const eslesenMuze = MUZELER.find(m => m.ulke === seciliUlke && m.bolge);
        seciliBolge = eslesenMuze ? eslesenMuze.bolge : "Tümü";
    }} else {{
        seciliBolge = "Tümü";
    }}
    bolgeHapiniSenkronla();
    sayfayiCiz();
}}

function sehirDegisti() {{
    acikMuzeyiTemizle();
    gorunenLimit = {VARSAYILAN_GORUNEN_LIMIT};
    seciliSehir = document.getElementById("sehirSecim").value;
    sayfayiCiz();
}}

function filtreleriSifirla() {{
    acikMuzeyiTemizle();
    gorunenLimit = {VARSAYILAN_GORUNEN_LIMIT};
    seciliBolge = "Tümü";
    seciliUlke = "";
    seciliSehir = "";
    document.getElementById("muzeArama").value = "";
    document.getElementById("ulkeSecim").value = "";
    sehirSeciminiGuncelle();
    bolgeHapiniSenkronla();
    sayfayiCiz();
}}

function muzeAc(muzeId) {{
    const hedef = MUZELER.find(m => m.id === muzeId);
    if (!hedef) return;
    scrollKonumuKaydet(SCROLL_ANAHTAR_LISTE);
    depoYaz(SON_SAYFA_ANAHTAR, "muzeler");
    acikMuzeId = hedef.id;
    depoYaz(ACIK_MUZE_ANAHTAR, hedef.id);
    depoSil(HEDEF_MUZE_ADI_ANAHTAR);
    const aramaEl = document.getElementById("muzeArama");
    if (aramaEl) aramaEl.value = "";
    sayfayiCiz();
    scrollKonumuUygula({{ winY: 0, parentY: 0 }});
}}

function muzelereDon() {{
    scrollKonumuKaydet(SCROLL_ANAHTAR_DETAY);
    acikMuzeyiTemizle();
    depoYaz(SON_SAYFA_ANAHTAR, "muzeler");
    const aramaEl = document.getElementById("muzeArama");
    if (aramaEl) aramaEl.value = "";
    sayfayiCiz();
    scrollKonumuUygula(scrollKonumuOku(SCROLL_ANAHTAR_LISTE));
}}

function eserDetayAc(eser) {{
    if (!eser) return;
    scrollKonumuKaydet(SCROLL_ANAHTAR_DETAY);
    const geriAnahtar = "sanat_pusulasi_geri_sayfa_" + AKTIF_KULLANICI;
    const idAnahtar = "sanat_pusulasi_secili_eser_id_" + AKTIF_KULLANICI;
    const adAnahtar = "sanat_pusulasi_secili_eser_ad_" + AKTIF_KULLANICI;
    const eserIdStr = String(eser.id || 0);
    const eserAdStr = String(eser.ad || "");

    depoYaz(SON_SAYFA_ANAHTAR, "muzeler");
    depoYaz(geriAnahtar, "muzeler");
    depoYaz(idAnahtar, eserIdStr);
    depoYaz(adAnahtar, eserAdStr);

    try {{
        let mevcut = {{}};
        if (window.name && window.name.startsWith("{{")) {{
            try {{ mevcut = JSON.parse(window.name); }} catch (e) {{ mevcut = {{}}; }}
        }}
        window.name = JSON.stringify({{
            ...mevcut,
            [geriAnahtar]: "muzeler",
            [idAnahtar]: eserIdStr,
            [adAnahtar]: eserAdStr,
        }});
    }} catch (e) {{}}

    try {{
        const pDoc = window.parent.document;
        const btn =
            pDoc.querySelector(".st-key-gecis_eser_detay button") ||
            pDoc.querySelector('[data-testid="stBaseButton-secondary"][aria-label*="eser_detay"]') ||
            pDoc.querySelector('button[key="gecis_eser_detay"]');
        if (btn && !btn.disabled) {{
            btn.click();
            return;
        }}
    }} catch (e) {{}}

    try {{
        const hedefWin = window.top || window.parent;
        hedefWin.postMessage({{
            type: "SANAT_PUSULASI_ESER_DETAY",
            sayfa: "eser_detay",
            geri_sayfa: "muzeler",
            eser_id: eser.id || 0,
            eser_ad: eserAdStr,
        }}, "*");
    }} catch (e) {{}}

    try {{
        const hedefWin = window.top || window.parent;
        const u = new URL(hedefWin.location.href);
        u.searchParams.set("sayfa", "eser_detay");
        if (eser.id) u.searchParams.set("eser_id", eserIdStr);
        if (eserAdStr) u.searchParams.set("eser_ad", eserAdStr);
        hedefWin.location.href = u.toString();
    }} catch (e) {{}}
}}

function karttanEserAc(el) {{
    if (!el) return;
    const idx = Number(el.dataset.eserIdx);
    const eser = SON_LISTELENEN_MUZE_ESERLERI[idx];
    if (eser) eserDetayAc(eser);
}}

function muzeEserleriniBul(muze) {{
    return MUZE_ESER_INDEKSI.get(muze.id) || [];
}}

function muzeEserGridHtml(muze, aramaMetni) {{
    const tumEserler = muzeEserleriniBul(muze);
    const q = trNorm(aramaMetni || "");
    const filtrelenmis = q
        ? tumEserler.filter(e => trNorm(`${{e.ad}} ${{e.sanatci}} ${{e.yil}} ${{e.akim}}`).includes(q))
        : tumEserler;

    SON_LISTELENEN_MUZE_ESERLERI = filtrelenmis;

    if (!filtrelenmis.length) {{
        const uyari = q
            ? `"${{esc(aramaMetni.trim())}}" aramasına uygun eser bu müzede bulunamadı.`
            : "Bu müzeye ait kayıtlı eser bulunamadı.";
        return `<div class="bos-uyari" style="grid-column:1/-1;">${{uyari}}</div>`;
    }}

    return filtrelenmis.map((e, idx) => `
        <article class="eser-kart" data-eser-idx="${{idx}}" onclick="karttanEserAc(this)">
            <div class="eser-gorsel">
                ${{e.gorsel ? `<img loading="lazy" decoding="async" src="${{esc(e.gorsel)}}" alt="${{esc(e.ad)}}" onerror="this.style.display='none'">` : ""}}
            </div>
            <div class="eser-govde">
                <div class="eser-ad">${{esc(e.ad)}}</div>
                <div class="eser-sanatci">${{esc(e.sanatci)}}${{e.yil ? " • " + esc(e.yil) : ""}}</div>
            </div>
        </article>
    `).join("");
}}

function muzeDetayRehberiOlustur(muze) {{
    if (MUZE_REHBERLERI && MUZE_REHBERLERI[muze.id]) {{
        return MUZE_REHBERLERI[muze.id];
    }}
    const temel = String(muze.detay_yazi || "").trim();
    const konum = `${{muze.ulke || ""}}, ${{muze.sehir || ""}}`.replace(/^,\s*|,\s*$/g, "");
    const onem = `Sanat tarihi açısından ${{muze.ad}}${{konum ? " (" + konum + ")" : ""}}, insanlığın estetik arayışlarını, dönemsel üslup dönüşümlerini ve kültürel mirası bir arada değerlendirmeye imkân tanıyan önemli bir kültür kurumudur.`;
    return [temel, onem].filter(Boolean).join(" ");
}}

function muzeIceriginiCiz(muze) {{
    const aramaDegeri = (document.getElementById("muzeArama") && document.getElementById("muzeArama").value) || "";
    const kartlarHtml = muzeEserGridHtml(muze, aramaDegeri);

    const afisUrl = muzeGorselAl(muze, true) || muze.gorsel || "";
    const yedekAfis = muze.gorsel || "";
    const afisKimlik = dosyaKimligi(afisUrl);

    const galeriHam = Array.isArray(MUZE_GALERILERI[muze.id]) ? MUZE_GALERILERI[muze.id].filter(Boolean) : [];
    const galeriListesi = [];
    const gorulen = new Set();
    for (const url of galeriHam) {{
        const kim = dosyaKimligi(url);
        if (url === afisUrl || (afisKimlik && kim === afisKimlik) || gorulen.has(kim)) continue;
        gorulen.add(kim);
        galeriListesi.push(url);
    }}

    const gercekEserSayisi = muze.gercek_eser_sayisi || "Geniş Koleksiyon";
    const rehberMetni = muzeDetayRehberiOlustur(muze);

    const kapakHtml = afisUrl
        ? `<div class="muze-detay-kapak"><img id="muzeDetayKapakImg" loading="lazy" decoding="async" src="${{esc(afisUrl)}}" data-afis="${{esc(afisUrl)}}" data-fallback="${{esc(yedekAfis)}}" alt="${{esc(muze.ad)}}" onerror="kapakYedekVeyaGizle(this)"></div>`
        : "";

    const galeriHtml = galeriListesi.length
        ? `<div class="muze-galeri-serit">${{
            galeriListesi.map((url, i) => `
                <button type="button" class="muze-galeri-thumb" title="İç mekân görünümü ${{i + 1}}" data-url="${{esc(url)}}" data-fallback="${{esc(yedekAfis)}}" onclick="muzeGaleriSec(this)">
                    <img loading="lazy" decoding="async" src="${{esc(url)}}" alt="${{esc(muze.ad)}} iç görünüm ${{i + 1}}" onerror="this.parentElement.style.display='none'">
                </button>
            `).join("")
        }}</div>`
        : "";

    const konumMetni = `${{esc(muze.ulke)}}, ${{esc(muze.sehir)}}`;

    return `
        <button type="button" class="geri-btn" onclick="muzelereDon()">← Tüm Müzelere Dön</button>
        <div class="muze-detay-baslik-kart">
            <div class="muze-detay-ust">
                ${{kapakHtml}}
                <div>
                    <div class="muze-detay-ad">${{esc(muze.ad)}}</div>
                    <div class="muze-detay-alt">📍 ${{konumMetni}} • ${{esc(gercekEserSayisi)}}</div>
                </div>
            </div>
            ${{galeriHtml}}
            <div class="muze-bilgi-grid">
                <div class="muze-bilgi-kutu">
                    <div class="muze-bilgi-etiket">Kuruluş Yılı</div>
                    <div class="muze-bilgi-deger">${{esc(muze.kurulus || "Belirtilmemiş")}}</div>
                </div>
                <div class="muze-bilgi-kutu">
                    <div class="muze-bilgi-etiket">Yıllık Ziyaretçi</div>
                    <div class="muze-bilgi-deger">${{esc(muze.ziyaretci || "Belirtilmemiş")}}</div>
                </div>
                <div class="muze-bilgi-kutu">
                    <div class="muze-bilgi-etiket">Ülke ve Şehir</div>
                    <div class="muze-bilgi-deger">${{konumMetni}}</div>
                </div>
                <div class="muze-bilgi-kutu">
                    <div class="muze-bilgi-etiket">Müzedeki Eser Sayısı</div>
                    <div class="muze-bilgi-deger">${{esc(gercekEserSayisi)}}</div>
                </div>
            </div>
            <div class="muze-detay-paragraf">
                <div class="muze-detay-baslik-satir">Müze Hakkında ve Sanat Açısından Önemi</div>
                <div>${{esc(rehberMetni)}}</div>
            </div>
        </div>
        <div id="muzeEserGridAlani" class="eser-grid">${{kartlarHtml}}</div>
    `;
}}

function genelAramadaEslesenMuzeler(muze, q) {{
    const metin = MUZE_ARAMA_METNI_INDEKSI.get(muze.id) || "";
    return metin.includes(q);
}}

function sayfayiCiz() {{
    const filtreSatir = document.getElementById("filtreSatir");
    const icerikAlani = document.getElementById("icerikAlani");
    const aramaEl = document.getElementById("muzeArama");
    const hamArama = aramaEl ? (aramaEl.value || "") : "";

    if (acikMuzeId) {{
        const secilenMuze = MUZELER.find(m => m.id === acikMuzeId);
        if (secilenMuze) {{
            aramaCubugunuGuncelle(true);
            filtreSatir.style.display = "none";
            const gridAlani = document.getElementById("muzeEserGridAlani");
            if (gridAlani && icerikAlani.contains(gridAlani)) {{
                gridAlani.innerHTML = muzeEserGridHtml(secilenMuze, hamArama);
            }} else {{
                icerikAlani.innerHTML = muzeIceriginiCiz(secilenMuze);
            }}
            return;
        }}
        acikMuzeId = "";
    }}

    aramaCubugunuGuncelle(false);
    SON_LISTELENEN_MUZE_ESERLERI = [];
    filtreSatir.style.display = "flex";
    const q = trNorm(hamArama);

    const sonuclar = MUZELER.filter(m => {{
        if (seciliUlke && m.ulke !== seciliUlke) return false;
        if (seciliSehir && m.sehir !== seciliSehir) return false;
        if (!seciliUlke && seciliBolge !== "Tümü" && m.bolge !== seciliBolge) return false;
        if (q && !genelAramadaEslesenMuzeler(m, q)) return false;
        return true;
    }});

    if (!sonuclar.length) {{
        const mesaj = seciliSehir ? "Bu şehrin müzesi yoktur." : "Seçilen filtre veya arama kriterine uygun müze bulunamadı.";
        icerikAlani.innerHTML = `<div class="bos-uyari">${{esc(mesaj)}}</div>`;
        return;
    }}

    const gosterilecekler = sonuclar.slice(0, gorunenLimit);
    const htmlParcalari = [`<div class="muze-liste">`];
    for (let i = 0; i < gosterilecekler.length; i++) {{
        const m = gosterilecekler[i];
        const gorselUri = muzeGorselAl(m, false);
        const rozetIcerik = gorselUri
            ? `<img loading="lazy" decoding="async" src="${{esc(gorselUri)}}" alt="${{esc(m.ad)}}" onerror="this.style.display='none'">`
            : esc(m.ikon || "🏛️");
        htmlParcalari.push(`
            <article class="muze-kart" onclick="muzeAc('${{esc(m.id)}}')">
                <div class="muze-sol">
                    <div class="muze-rozet">${{rozetIcerik}}</div>
                    <div class="muze-bilgi">
                        <div class="muze-ad">${{esc(m.ad)}}</div>
                        <div class="muze-konum">📍 ${{esc(m.ulke)}}, ${{esc(m.sehir)}}</div>
                        <div class="muze-aciklama">${{esc(m.aciklama)}}</div>
                    </div>
                </div>
                <div class="muze-ok-kutu">›</div>
            </article>
        `);
    }}
    htmlParcalari.push(`</div>`);

    if (sonuclar.length > gorunenLimit) {{
        const kalan = sonuclar.length - gorunenLimit;
        htmlParcalari.push(`
            <button type="button" class="geri-btn" style="margin-top:14px;" onclick="dahaFazlaMuzeGoster()">
                Daha Fazla Müze Göster (${{kalan}} müze daha)
            </button>
        `);
    }}

    icerikAlani.innerHTML = htmlParcalari.join("");
}}

function hedefMuzeIdBul(hedefAd) {{
    const hNorm = trNorm(hedefAd);
    const hKisa = kisaMuzeAd(hedefAd);
    if (!hNorm) return "";
    for (const [anahtar, esListe] of Object.entries(ES_ANLAMLAR)) {{
        if (esListe.some(ea => ea === hNorm || hNorm.includes(ea) || ea.includes(hNorm))) {{
            const aday = MUZELER.find(m => m.id === "yd_" + anahtar);
            if (aday) return aday.id;
        }}
    }}
    const tamEslesen = MUZELER.find(m => {{
        const mNorm = trNorm(m.ad);
        const mKisa = kisaMuzeAd(m.ad);
        return mNorm === hNorm || mNorm.includes(hNorm) || hNorm.includes(mNorm) || (hKisa && mKisa && mKisa === hKisa);
    }});
    return tamEslesen ? tamEslesen.id : "";
}}

function oncekiDurumuYukle() {{
    const sonSayfa = depoOku(SON_SAYFA_ANAHTAR);
    if (sonSayfa && sonSayfa !== "muzeler") {{
        acikMuzeyiTemizle();
        depoYaz(SON_SAYFA_ANAHTAR, "muzeler");
        sayfayiCiz();
        scrollKonumuUygula(scrollKonumuOku(SCROLL_ANAHTAR_LISTE));
        return;
    }}
    depoYaz(SON_SAYFA_ANAHTAR, "muzeler");

    const hedefMuzeAdi = (depoOku(HEDEF_MUZE_ADI_ANAHTAR) || "").trim();
    if (hedefMuzeAdi) {{
        const bulunanId = hedefMuzeIdBul(hedefMuzeAdi);
        if (bulunanId) {{
            acikMuzeId = bulunanId;
            depoYaz(ACIK_MUZE_ANAHTAR, bulunanId);
            depoSil(HEDEF_MUZE_ADI_ANAHTAR);
            sayfayiCiz();
            scrollKonumuUygula({{ winY: 0, parentY: 0 }});
            return;
        }}
    }}

    const kayitliMuzeId = depoOku(ACIK_MUZE_ANAHTAR) || "";
    if (kayitliMuzeId && MUZELER.some(m => m.id === kayitliMuzeId)) {{
        acikMuzeId = kayitliMuzeId;
        sayfayiCiz();
        scrollKonumuUygula(scrollKonumuOku(SCROLL_ANAHTAR_DETAY));
        return;
    }}
    sayfayiCiz();
    scrollKonumuUygula(scrollKonumuOku(SCROLL_ANAHTAR_LISTE));
}}

indeksleriKur();
secenekleriHazirla();
oncekiDurumuYukle();
</script>
</body>
</html>
"""

    toplam_mb = (len(html_icerik.encode("utf-8")) + muzeler_bayt + eserler_bayt) / (1024 * 1024)
    print(
        f"Müzeler sayfası: {toplam_mb:.2f} MB, "
        f"müzeler {muzeler_bayt / 1024:.1f} KB, "
        f"eserler {eserler_bayt / 1024:.1f} KB"
    )
    components.html(html_icerik, height=940, scrolling=True)