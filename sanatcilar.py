import base64
import html
import json
import os
import re
import sqlite3
import urllib.parse
import urllib.request
import streamlit as st
import streamlit.components.v1 as components
from veritabani import KLASOR, VERITABANI_YOLU, veritabanini_olustur

ARKA_PLAN_DOSYASI = "galeri.png"
SAYFA_BASI_SANATCI = 6
SADECE_PORTRELI = False
PORTRE_KLASORU = os.path.join(KLASOR, "assets", "portreler")
ESER_KLASORU = os.path.join(KLASOR, "assets", "eserler_yerel")

KALDIRILACAK_SANATCI_ADLARI = {
    "jean auguste dominique ingres",
    "jean-auguste-dominique ingres",
}

ESERSIZ_LISTEDE_KALACAKLAR = {
    "frida kahlo",
    "salvador dalí",
    "salvador dali",
}

TUM_AKIMLAR_SIRASI = [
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

BILinen_ULKELER = {
    "leonardo da vinci": "İtalya",
    "vincent van gogh": "Hollanda",
    "claude monet": "Fransa",
    "pablo picasso": "İspanya",
    "frida kahlo": "Meksika",
    "salvador dalí": "İspanya",
    "salvador dali": "İspanya",
    "michelangelo": "İtalya",
    "rembrandt": "Hollanda",
    "johannes vermeer": "Hollanda",
    "johannes vermeer van delft": "Hollanda",
    "raffaello": "İtalya",
    "raffaello sanzio": "İtalya",
    "raphael": "İtalya",
    "sandro botticelli": "İtalya",
    "caravaggio": "İtalya",
    "andrea mantegna": "İtalya",
    "rené magritte": "Belçika",
    "rene magritte": "Belçika",
    "georges seurat": "Fransa",
    "georges-pierre seurat": "Fransa",
    "giovanni bellini": "İtalya",
    "peter paul rubens": "Flaman / Belçika",
    "rubens": "Flaman / Belçika",
    "diego velázquez": "İspanya",
    "diego velazquez": "İspanya",
    "velázquez": "İspanya",
    "velazquez": "İspanya",
    "tintoretto": "İtalya",
    "jacopo tintoretto": "İtalya",
    "pieter bruegel": "Flaman / Belçika",
    "pieter brueghel": "Flaman / Belçika",
    "giotto": "İtalya",
    "giotto di bondone": "İtalya",
    "parmigianino": "İtalya",
    "caspar david friedrich": "Almanya",
    "gustav klimt": "Avusturya",
    "j. m. w. turner": "Birleşik Krallık",
    "william turner": "Birleşik Krallık",
    "henri matisse": "Fransa",
    "edvard munch": "Norveç",
    "paul cézanne": "Fransa",
    "paul cezanne": "Fransa",
    "paul gauguin": "Fransa",
    "gustave courbet": "Fransa",
    "eugène delacroix": "Fransa",
    "eugene delacroix": "Fransa",
    "jacques-louis david": "Fransa",
    "francisco goya": "İspanya",
    "el greco": "İspanya / Yunanistan",
    "ilya repin": "Rusya",
    "i̇lya repin": "Rusya",
    "kazimir malevich": "Rusya / Ukrayna",
    "kazimir maleviç": "Rusya / Ukrayna",
    "auguste renoir": "Fransa",
    "pierre-auguste renoir": "Fransa",
    "john everett millais": "Birleşik Krallık",
    "paolo veronese": "İtalya",
    "frederic leighton": "Birleşik Krallık",
    "hans holbein": "Almanya",
    "annibale carracci": "İtalya",
    "william holman hunt": "Birleşik Krallık",
    "william blake": "Birleşik Krallık",
    "thomas gainsborough": "Birleşik Krallık",
    "alfred sisley": "Birleşik Krallık / Fransa",
    "john william waterhouse": "Birleşik Krallık",
    "henri rousseau": "Fransa",
    "giuseppe pellizza da volpedo": "İtalya",
    "titian": "İtalya",
    "tiziano": "İtalya",
    "wassily kandinsky": "Rusya",
    "piet mondrian": "Hollanda",
    "andy warhol": "ABD",
    "marcel duchamp": "Fransa",
    "alphonse mucha": "Çekya",
    "egon schiele": "Avusturya",
    "jean-françois millet": "Fransa",
    "jean-francois millet": "Fransa",
    "edgar degas": "Fransa",
    "donatello": "İtalya",
    "jan van eyck": "Flaman / Belçika",
    "hieronymus bosch": "Hollanda",
    "albrecht dürer": "Almanya",
    "albrecht durer": "Almanya",
    "william-adolphe bouguereau": "Fransa",
    "osman hamdi bey": "Osmanlı İmparatorluğu / Türkiye",
    "édouard manet": "Fransa",
    "edouard manet": "Fransa",
    "camille pissarro": "Fransa",
    "frans hals": "Hollanda",
    "antony van dyck": "Flaman / Belçika",
    "anthony van dyck": "Flaman / Belçika",
    "jean-honoré fragonard": "Fransa",
    "jean-honore fragonard": "Fransa",
    "antoine watteau": "Fransa",
    "théodore géricault": "Fransa",
    "theodore gericault": "Fransa",
    "john constable": "Birleşik Krallık",
    "marc chagall": "Belarus / Fransa",
    "joan miró": "İspanya",
    "joan miro": "İspanya",
    "jackson pollock": "ABD",
    "mark rothko": "ABD",
    "roy lichtenstein": "ABD",
    "paul klee": "İsviçre",
    "amedeo modigliani": "İtalya",
    "georgia o'keeffe": "ABD",
    "edward hopper": "ABD",
    "arnold böcklin": "İsviçre",
    "arnold boecklin": "İsviçre",
    "domenico ghirlandaio": "İtalya",
    "katsushika hokusai": "Japonya",
    "simon kozhin": "Rusya",
    "semyon kozhin": "Rusya",
}

BILinen_YASAM_YILLARI = {
    "leonardo da vinci": ("1452", "1519"),
    "vincent van gogh": ("1853", "1890"),
    "claude monet": ("1840", "1926"),
    "pablo picasso": ("1881", "1973"),
    "frida kahlo": ("1907", "1954"),
    "salvador dalí": ("1904", "1989"),
    "salvador dali": ("1904", "1989"),
    "michelangelo": ("1475", "1564"),
    "rembrandt": ("1606", "1669"),
    "johannes vermeer": ("1632", "1675"),
    "johannes vermeer van delft": ("1632", "1675"),
    "raffaello": ("1483", "1520"),
    "raffaello sanzio": ("1483", "1520"),
    "raphael": ("1483", "1520"),
    "sandro botticelli": ("1445", "1510"),
    "caravaggio": ("1571", "1610"),
    "andrea mantegna": ("1431", "1506"),
    "rené magritte": ("1898", "1967"),
    "rene magritte": ("1898", "1967"),
    "georges seurat": ("1859", "1891"),
    "georges-pierre seurat": ("1859", "1891"),
    "giovanni bellini": ("1430", "1516"),
    "peter paul rubens": ("1577", "1640"),
    "rubens": ("1577", "1640"),
    "diego velázquez": ("1599", "1660"),
    "diego velazquez": ("1599", "1660"),
    "velázquez": "İspanya",
    "velazquez": ("1599", "1660"),
    "tintoretto": ("1518", "1594"),
    "jacopo tintoretto": ("1518", "1594"),
    "pieter bruegel": ("1525", "1569"),
    "pieter brueghel": ("1525", "1569"),
    "giotto": ("1267", "1337"),
    "giotto di bondone": ("1267", "1337"),
    "parmigianino": ("1503", "1540"),
    "caspar david friedrich": ("1774", "1840"),
    "gustav klimt": ("1862", "1918"),
    "j. m. w. turner": ("1775", "1851"),
    "william turner": ("1775", "1851"),
    "henri matisse": ("1869", "1954"),
    "edvard munch": ("1863", "1944"),
    "paul cézanne": ("1839", "1906"),
    "paul cezanne": ("1839", "1906"),
    "paul gauguin": ("1848", "1903"),
    "gustave courbet": ("1819", "1877"),
    "eugène delacroix": ("1798", "1863"),
    "eugene delacroix": ("1798", "1863"),
    "jacques-louis david": ("1748", "1825"),
    "francisco goya": ("1746", "1828"),
    "el greco": ("1541", "1614"),
    "ilya repin": ("1844", "1930"),
    "i̇lya repin": ("1844", "1930"),
    "kazimir malevich": ("1879", "1935"),
    "kazimir maleviç": ("1879", "1935"),
    "auguste renoir": ("1841", "1919"),
    "pierre-auguste renoir": ("1841", "1919"),
    "john everett millais": ("1829", "1896"),
    "paolo veronese": ("1528", "1588"),
    "frederic leighton": ("1830", "1896"),
    "hans holbein": ("1497", "1543"),
    "annibale carracci": ("1560", "1609"),
    "william holman hunt": ("1827", "1910"),
    "william blake": ("1757", "1827"),
    "thomas gainsborough": ("1727", "1788"),
    "alfred sisley": ("1839", "1899"),
    "john william waterhouse": ("1849", "1917"),
    "henri rousseau": ("1844", "1910"),
    "giuseppe pellizza da volpedo": ("1868", "1907"),
    "titian": ("1488", "1576"),
    "tiziano": ("1488", "1576"),
    "wassily kandinsky": ("1866", "1944"),
    "piet mondrian": ("1872", "1944"),
    "andy warhol": ("1928", "1987"),
    "marcel duchamp": ("1887", "1968"),
    "alphonse mucha": ("1860", "1939"),
    "egon schiele": ("1890", "1918"),
    "jean-françois millet": ("1814", "1875"),
    "jean-francois millet": ("1814", "1875"),
    "edgar degas": ("1834", "1917"),
    "donatello": ("1386", "1466"),
    "jan van eyck": ("1390", "1441"),
    "hieronymus bosch": ("1450", "1516"),
    "albrecht dürer": ("1471", "1528"),
    "albrecht durer": ("1471", "1528"),
    "william-adolphe bouguereau": ("1825", "1905"),
    "osman hamdi bey": ("1842", "1910"),
    "édouard manet": ("1832", "1883"),
    "edouard manet": ("1832", "1883"),
    "camille pissarro": ("1830", "1903"),
    "frans hals": ("1582", "1666"),
    "antony van dyck": ("1599", "1641"),
    "anthony van dyck": ("1599", "1641"),
    "jean-honoré fragonard": ("1732", "1806"),
    "jean-honore fragonard": ("1732", "1806"),
    "antoine watteau": ("1684", "1721"),
    "théodore géricault": ("1791", "1824"),
    "theodore gericault": ("1791", "1824"),
    "john constable": ("1776", "1837"),
    "marc chagall": ("1887", "1985"),
    "joan miró": ("1893", "1983"),
    "joan miro": ("1893", "1983"),
    "jackson pollock": ("1912", "1956"),
    "mark rothko": ("1903", "1970"),
    "roy lichtenstein": ("1923", "1997"),
    "paul klee": ("1879", "1940"),
    "amedeo modigliani": ("1884", "1920"),
    "georgia o'keeffe": ("1887", "1986"),
    "edward hopper": ("1882", "1967"),
    "arnold böcklin": ("1827", "1901"),
    "arnold boecklin": ("1827", "1901"),
    "domenico ghirlandaio": ("1449", "1494"),
    "katsushika hokusai": ("1760", "1849"),
    "simon kozhin": ("1979", ""),
    "semyon kozhin": ("1979", ""),
}

YEREL_PORTRE_DOSYA_ESLESMELERI = {
    "katsushika hokusai": ["KatsushikaHokusai.jpg"],
    "giuseppe pellizza da volpedo": ["GiuseppePellizzadaVolpedo.jpg"],
    "caravaggio": ["Caravaggio.jpg"],
    "william holman hunt": ["WilliamHolmanHunt.jpg"],
    "annibale carracci": ["AnnibaleCarracci.jpg"],
    "jan van eyck": ["JanvanEyck.jpg"],
    "hans holbein": ["HansHolbein.jpg"],
    "frederic leighton": ["FredericLeighton.webp"],
    "paolo veronese": ["PaoloVeronese.jpg"],
    "john everett millais": ["JohnEverettMillais.jpg"],
    "auguste renoir": ["AugusteRenoir.webp"],
    "pierre-auguste renoir": ["AugusteRenoir.webp"],
    "kazimir malevich": ["KazimirMaleviç.jpg", "KazimirMalevic.jpg"],
    "kazimir maleviç": ["KazimirMaleviç.jpg", "KazimirMalevic.jpg"],
    "ilya repin": ["İlyaRepin.jpg", "IlyaRepin.jpg"],
    "i̇lya repin": ["İlyaRepin.jpg", "IlyaRepin.jpg"],
    "el greco": ["ElGreco.jpg"],
    "william blake": ["WilliamBlake.jpg"],
    "francisco goya": ["FranciscoGoya.jpg"],
    "théodore géricault": ["ThéodoreGéricault.jpg", "TheodoreGericault.jpg"],
    "theodore gericault": ["ThéodoreGéricault.jpg", "TheodoreGericault.jpg"],
    "eugène delacroix": ["EugèneDelacroix.jpg", "EugeneDelacroix.jpg"],
    "eugene delacroix": ["EugèneDelacroix.jpg", "EugeneDelacroix.jpg"],
    "piet mondrian": ["PietMondrian.webp"],
    "caspar david friedrich": ["CasparDavidFriedrich.jpg"],
    "parmigianino": ["Parmigianino.jpg"],
    "giotto": ["Giotto.jpg"],
    "giotto di bondone": ["Giotto.jpg"],
    "pieter bruegel": ["PieterBrueghel.jpg", "PieterBruegel.jpg"],
    "pieter brueghel": ["PieterBrueghel.jpg", "PieterBruegel.jpg"],
}

ONEMLI_PORTRE_KAYNAKLARI = {
    "leonardo da vinci": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Francesco_Melzi_-_Portrait_of_Leonardo.png?width=500"
    ),
    "vincent van gogh": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Vincent_van_Gogh_-_Self-Portrait_-_Google_Art_Project_(454045).jpg?width=500"
    ),
    "claude monet": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Claude_Monet_1899_Nadar_crop.jpg?width=500"
    ),
    "pablo picasso": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Pablo_picasso_1.jpg?width=500"
    ),
    "frida kahlo": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Frida_Kahlo,_by_Guillermo_Kahlo.jpg?width=500"
    ),
    "salvador dalí": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Salvador_Dal%C3%AD_1939.jpg?width=500"
    ),
    "salvador dali": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Salvador_Dal%C3%AD_1939.jpg?width=500"
    ),
    "michelangelo": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Miguel_%C3%81ngel_Buonarroti.jpg?width=500"
    ),
    "rembrandt": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Rembrandt_van_Rijn_-_Self-Portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "johannes vermeer": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Cropped_version_of_Jan_Vermeer_van_Delft_002.jpg?width=500"
    ),
    "raffaello": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Raffaello_Sanzio.jpg?width=500"
    ),
    "raffaello sanzio": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Raffaello_Sanzio.jpg?width=500"
    ),
    "raphael": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Raffaello_Sanzio.jpg?width=500"
    ),
    "sandro botticelli": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Sandro_Botticelli_083.jpg?width=500"
    ),
    "caravaggio": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Caravaggio_selfportrait.jpg?width=500"
    ),
    "andrea mantegna": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Andrea_Mantegna_-_Portrait_of_a_Man_-_WGA13962.jpg?width=500"
    ),
    "rené magritte": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Ren%C3%A9_Magritte_in_1961.jpg?width=500"
    ),
    "rene magritte": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Ren%C3%A9_Magritte_in_1961.jpg?width=500"
    ),
    "georges seurat": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Georges_Seurat_1888.jpg?width=500"
    ),
    "georges-pierre seurat": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Georges_Seurat_1888.jpg?width=500"
    ),
    "giovanni bellini": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Giovanni_Bellini_Portrait_of_a_Young_Man.jpg?width=500"
    ),
    "peter paul rubens": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Peter_Paul_Rubens_-_Self-Portrait_-_WGA20380.jpg?width=500"
    ),
    "rubens": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Peter_Paul_Rubens_-_Self-Portrait_-_WGA20380.jpg?width=500"
    ),
    "diego velázquez": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Self-portrait_by_Diego_Vel%C3%A1zquez.jpg?width=500"
    ),
    "diego velazquez": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Self-portrait_by_Diego_Vel%C3%A1zquez.jpg?width=500"
    ),
    "velázquez": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Self-portrait_by_Diego_Vel%C3%A1zquez.jpg?width=500"
    ),
    "velazquez": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Self-portrait_by_Diego_Vel%C3%A1zquez.jpg?width=500"
    ),
    "tintoretto": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Tintorettoselfportrait.jpg?width=500"
    ),
    "jacopo tintoretto": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Tintorettoselfportrait.jpg?width=500"
    ),
    "pieter bruegel": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Pieter_Bruegel_the_Elder.jpg?width=500"
    ),
    "pieter brueghel": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Pieter_Bruegel_the_Elder.jpg?width=500"
    ),
    "giotto": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Giotto_di_Bondone_001.jpg?width=500"
    ),
    "giotto di bondone": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Giotto_di_Bondone_001.jpg?width=500"
    ),
    "parmigianino": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Parmigianino_-_Self-portrait_in_a_Convex_Mirror_-_WGA17023.jpg?width=500"
    ),
    "caspar david friedrich": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Caspar_David_Friedrich_1810_Gerhard_von_K%C3%BCgelgen.jpg?width=500"
    ),
    "gustav klimt": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Gustav_Klimt_1912.jpg?width=500"
    ),
    "j. m. w. turner": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/J_M_W_Turner_self_portrait.jpg?width=500"
    ),
    "william turner": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/J_M_W_Turner_self_portrait.jpg?width=500"
    ),
    "henri matisse": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Henri_Matisse_1933.jpg?width=500"
    ),
    "edvard munch": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Edvard_Munch_1921.jpg?width=500"
    ),
    "paul cézanne": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Paul_C%C3%A9zanne_self_portrait.jpg?width=500"
    ),
    "paul cezanne": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Paul_C%C3%A9zanne_self_portrait.jpg?width=500"
    ),
    "paul gauguin": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Paul_Gauguin_1891_self_portrait.jpg?width=500"
    ),
    "gustave courbet": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Gustave_Courbet_-_Self-Portrait_-_WGA05539.jpg?width=500"
    ),
    "eugène delacroix": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Eug%C3%A8ne_Delacroix_-_Self-portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "eugene delacroix": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Eug%C3%A8ne_Delacroix_-_Self-portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "jacques-louis david": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Jacques-Louis_David_-_Self-Portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "francisco goya": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Francisco_de_Goya_y_Lucientes_-_Self-Portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "el greco": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/El_Greco_-_Self-portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "ilya repin": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Ilya_Repin_self-portrait.jpg?width=500"
    ),
    "i̇lya repin": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Ilya_Repin_self-portrait.jpg?width=500"
    ),
    "kazimir malevich": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Kazimir_Malevich_1915.jpg?width=500"
    ),
    "kazimir maleviç": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Kazimir_Malevich_1915.jpg?width=500"
    ),
    "auguste renoir": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Pierre-Auguste_Renoir_-_Self-Portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "john everett millais": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/John_Everett_Millais_-_Self-portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "paolo veronese": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Paolo_Veronese_self-portrait.jpg?width=500"
    ),
    "frederic leighton": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Frederic_Leighton_-_Self-Portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "hans holbein": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Hans_Holbein_d._J._-_Selbstbildnis_-_Google_Art_Project.jpg?width=500"
    ),
    "annibale carracci": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Annibale_Carracci_-_Self-Portrait_-_WGA04274.jpg?width=500"
    ),
    "william holman hunt": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/William_Holman_Hunt_-_Self-portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "william blake": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/William_Blake_by_Thomas_Phillips.jpg?width=500"
    ),
    "thomas gainsborough": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Thomas_Gainsborough_-_Self-Portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "alfred sisley": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Alfred_Sisley_1870.jpg?width=500"
    ),
    "john william waterhouse": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/John_William_Waterhouse_self_portrait.jpg?width=500"
    ),
    "henri rousseau": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Henri_Rousseau_1890.jpg?width=500"
    ),
    "giuseppe pellizza da volpedo": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Giuseppe_Pellizza_da_Volpedo_-_Autoritratto.jpg?width=500"
    ),
    "titian": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Titian_self_portrait.jpg?width=500"
    ),
    "tiziano": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Titian_self_portrait.jpg?width=500"
    ),
    "wassily kandinsky": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Wassily_Kandinsky_1913.jpg?width=500"
    ),
    "piet mondrian": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Pieter_Cornelis_Mondriaan_1942.jpg?width=500"
    ),
    "andy warhol": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Andy_Warhol_by_Jack_Mitchell.jpg?width=500"
    ),
    "marcel duchamp": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Marcel_Duchamp_1968.jpg?width=500"
    ),
    "alphonse mucha": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Alphonse_Mucha_1901.jpg?width=500"
    ),
    "egon schiele": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Egon_Schiele_044.jpg?width=500"
    ),
    "jean-françois millet": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Jean-Fran%C3%A7ois_Millet_-_Self-Portrait_-_WGA15403.jpg?width=500"
    ),
    "jean-francois millet": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Jean-Fran%C3%A7ois_Millet_-_Self-Portrait_-_WGA15403.jpg?width=500"
    ),
    "pierre-auguste renoir": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Pierre-Auguste_Renoir_-_Self-Portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "edgar degas": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Edgar_Degas_-_Self-Portrait_-_Google_Art_Project.jpg?width=500"
    ),
    "donatello": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Donatello_Bronze_David_Florence.jpg?width=500"
    ),
    "jan van eyck": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Jan_van_Eyck_-_Man_in_a_Turban_-_Google_Art_Project.jpg?width=500"
    ),
    "hieronymus bosch": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Hieronymus_Bosch_001.jpg?width=500"
    ),
    "albrecht dürer": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Albrecht_D%C3%BCrer_-_1500_self-portrait_(Alte_Pinakothek).jpg?width=500"
    ),
    "albrecht durer": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Albrecht_D%C3%BCrer_-_1500_self-portrait_(Alte_Pinakothek).jpg?width=500"
    ),
    "william-adolphe bouguereau": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Self_portrait,_by_William_Bouguereau.jpg?width=500"
    ),
    "osman hamdi bey": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Osman_Hamdi_Bey.jpg?width=500"
    ),
    "édouard manet": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/%C3%89douard_Manet,_en_buste,_de_face_-_Nadar.jpg?width=500"
    ),
    "edouard manet": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/%C3%89douard_Manet,_en_buste,_de_face_-_Nadar.jpg?width=500"
    ),
    "camille pissarro": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Camille_Pissarro_-_Self-portrait,_c._1898.jpg?width=500"
    ),
    "johannes vermeer van delft": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Cropped_version_of_Jan_Vermeer_van_Delft_002.jpg?width=500"
    ),
    "frans hals": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Frans_Hals_-_Self-Portrait.jpg?width=500"
    ),
    "antony van dyck": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Anthony_van_Dyck_self-portrait.jpg?width=500"
    ),
    "anthony van dyck": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Anthony_van_Dyck_self-portrait.jpg?width=500"
    ),
    "jean-honoré fragonard": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Jean-Honor%C3%A9_Fragonard_by_Ad%C3%A9la%C3%AFde_Labille-Guiard.jpg?width=500"
    ),
    "jean-honore fragonard": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Jean-Honor%C3%A9_Fragonard_by_Ad%C3%A9la%C3%AFde_Labille-Guiard.jpg?width=500"
    ),
    "antoine watteau": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Antoine_Watteau_-_Self-portrait.jpg?width=500"
    ),
    "théodore géricault": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Th%C3%A9odore_G%C3%A9ricault_-_Portrait_of_the_Artist.jpg?width=500"
    ),
    "theodore gericault": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Th%C3%A9odore_G%C3%A9ricault_-_Portrait_of_the_Artist.jpg?width=500"
    ),
    "john constable": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/John_Constable_1830.jpg?width=500"
    ),
    "marc chagall": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Marc_Chagall_1941.jpg?width=500"
    ),
    "joan miró": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Joan_Mir%C3%B3,_1935.jpg?width=500"
    ),
    "joan miro": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Joan_Mir%C3%B3,_1935.jpg?width=500"
    ),
    "jackson pollock": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Jackson_Pollock.jpg?width=500"
    ),
    "mark rothko": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Mark_Rothko_1964.jpg?width=500"
    ),
    "roy lichtenstein": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Roy_Lichtenstein_1967.jpg?width=500"
    ),
    "paul klee": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Paul_Klee_1911.jpg?width=500"
    ),
    "amedeo modigliani": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Amedeo_Modigliani_self-portrait_1919.jpg?width=500"
    ),
    "georgia o'keeffe": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Georgia_O%27Keeffe_by_Alfred_Stieglitz,_1918.jpg?width=500"
    ),
    "edward hopper": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Edward_Hopper_1925-1930.jpg?width=500"
    ),
    "arnold böcklin": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Arnold_B%C3%B6cklin_1880.jpg?width=500"
    ),
    "arnold boecklin": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Arnold_B%C3%B6cklin_1880.jpg?width=500"
    ),
    "domenico ghirlandaio": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Domenico_Ghirlandaio_-_Portrait_of_an_Old_Man_and_a_Young_Boy_-_Google_Art_Project.jpg?width=500"
    ),
    "katsushika hokusai": (
        "https://commons.wikimedia.org/wiki/Special:FilePath/Katsushika_Hokusai_by_Eisen.jpg?width=500"
    ),
}


def _tr_kucuk(metin):
    return (metin or "").replace("İ", "i").replace("I", "ı").lower().strip()


def _kaldirilacak_sanatci_mi(k_isim):
    sade = re.sub(r"[^a-z0-9çğıöşü]+", " ", (k_isim or "")).strip()
    if sade in KALDIRILACAK_SANATCI_ADLARI:
        return True
    return "ingres" in sade.split()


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


def _kisa_cumle_kirp(cumle, max_uzunluk=58):
    s = re.sub(r"\s+", " ", (cumle or "")).strip()
    if not s:
        return ""
    s = re.sub(r"[.!?]+$", "", s).strip()
    s = re.sub(
        r"\s+(olan|eden|yapan|veren|alan|kılan|için|ile|ve|veya|ama|fakat|ancak|arasında|üzerinde|boyunca|göre|kadar|bir|bu|şu|o)$",
        "",
        s,
        flags=re.IGNORECASE,
    ).strip()
    if len(s) > max_uzunluk:
        kisa = s[:max_uzunluk].rsplit(" ", 1)[0].strip()
        kisa = re.sub(
            r"\s+(olan|eden|yapan|veren|alan|kılan|için|ile|ve|veya|ama|fakat|ancak|arasında|üzerinde|boyunca|göre|kadar|bir|bu|şu|o)$",
            "",
            kisa,
            flags=re.IGNORECASE,
        ).strip()
        s = kisa if kisa else s[:max_uzunluk].strip()
    s = re.sub(r"[,;:]+$", "", s).strip()
    return f"{s}." if s else ""


def _iki_cumleye_indirge(metin, isim="", donem="", ulke="", eser_adlari=None):
    temiz = re.sub(r"\s+", " ", (metin or "")).strip()
    parcalar = (
        [c.strip() for c in re.split(r"(?<=[.!?])\s+", temiz) if c.strip()]
        if temiz
        else []
    )

    ad = (isim or "Sanatçı").strip()
    c1 = _kisa_cumle_kirp(parcalar[0], 58) if len(parcalar) >= 1 else ""
    c2 = _kisa_cumle_kirp(parcalar[1], 58) if len(parcalar) >= 2 else ""

    if not c1:
        if donem:
            c1 = _kisa_cumle_kirp(f"{ad}, {donem} döneminde eserler verdi", 58)
        elif ulke:
            c1 = _kisa_cumle_kirp(f"{ulke} kökenli {ad}, tanınmış sanatçıdır", 58)
        else:
            c1 = _kisa_cumle_kirp(f"{ad}, sanat tarihinde yer alır", 58)

    if not c2:
        if eser_adlari:
            c2 = _kisa_cumle_kirp(f"Öne çıkan eseri {eser_adlari[0]} yapıtıdır", 58)
        elif donem:
            c2 = _kisa_cumle_kirp(f"{donem} çizgisinde özgün eserler üretti", 58)
        else:
            c2 = _kisa_cumle_kirp("Biçim ve renk dengesini öne çıkarır", 58)

    return f"{c1} {c2}".strip()


def _dosya_data_uri_olustur(dosya_yolu):
    if not os.path.isfile(dosya_yolu) or os.path.getsize(dosya_yolu) <= 500:
        return ""
    uz = os.path.splitext(dosya_yolu)[1].lower()
    mime = (
        "image/png"
        if uz == ".png"
        else ("image/webp" if uz == ".webp" else "image/jpeg")
    )
    with open(dosya_yolu, "rb") as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode()}"


def _portreyi_klasore_indir(isim, kaynak_url):
    url = (kaynak_url or "").strip()
    if not url or not url.startswith(("http://", "https://")):
        return ""
    try:
        os.makedirs(PORTRE_KLASORU, exist_ok=True)
        dosya_adi = f"{_sade_dosya_adi(isim)}.jpg"
        hedef_yol = os.path.join(PORTRE_KLASORU, dosya_adi)
        if os.path.isfile(hedef_yol) and os.path.getsize(hedef_yol) > 500:
            return hedef_yol
        req = urllib.request.Request(
            url, headers={"User-Agent": "SanatPusulasıBot/1.0"}
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            veri = resp.read()
        if len(veri) > 500:
            with open(hedef_yol, "wb") as f:
                f.write(veri)
            return hedef_yol
    except Exception:
        pass
    return ""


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
    return _dosya_data_uri_olustur(yol) if yol else ""


def _commons_filepath_url(dosya_adi):
    temiz_ad = urllib.parse.unquote(str(dosya_adi or "")).replace(" ", "_").strip()
    if not temiz_ad:
        return ""
    return (
        "https://commons.wikimedia.org/wiki/Special:FilePath/"
        + urllib.parse.quote(temiz_ad)
        + "?width=500"
    )


def _portre_kaynagi_coz(isim, ham_url):
    yerel_uri = _yerel_portre_data_uri(isim)
    if yerel_uri:
        return yerel_uri

    k_isim = _tr_kucuk(isim)
    aday_url = ""
    if k_isim in ONEMLI_PORTRE_KAYNAKLARI:
        aday_url = ONEMLI_PORTRE_KAYNAKLARI[k_isim]
    else:
        temiz = (ham_url or "").strip()
        if temiz:
            yerel_eslesme = _yerel_dosya_bul(temiz)
            if yerel_eslesme:
                uri = _dosya_data_uri_olustur(yerel_eslesme)
                if uri:
                    return uri
            if "Special:FilePath/" in temiz:
                ham_dosya = temiz.split("Special:FilePath/", 1)[-1].split("?", 1)[0]
                aday_url = _commons_filepath_url(ham_dosya)
            elif "upload.wikimedia.org" in temiz and "/thumb/" in temiz:
                sonra = temiz.split("/thumb/", 1)[1]
                parcalar = [p for p in sonra.split("/") if p]
                if len(parcalar) >= 3:
                    aday_url = _commons_filepath_url(parcalar[2])
            else:
                aday_url = temiz.replace("width=600", "width=500")

    if aday_url:
        indirilen_yol = _portreyi_klasore_indir(isim, aday_url)
        if indirilen_yol:
            uri = _dosya_data_uri_olustur(indirilen_yol)
            if uri:
                return uri
        return aday_url

    return ""


def _eser_yedek_kaynagi_coz(eser_listesi, sanatci_adi):
    for e in eser_listesi or []:
        ham = (e.get("gorsel") or "").strip()
        if ham:
            yerel_yol = _yerel_dosya_bul(ham)
            if yerel_yol:
                uri = _dosya_data_uri_olustur(yerel_yol)
                if uri:
                    return uri
            if ham.startswith(("http://", "https://")):
                return ham

    if os.path.isdir(ESER_KLASORU):
        parcalar = [p for p in _sade_dosya_adi(sanatci_adi).split("_") if len(p) >= 3]
        if parcalar:
            try:
                for dosya in sorted(os.listdir(ESER_KLASORU)):
                    if not dosya.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                        continue
                    kok = os.path.splitext(dosya)[0].lower()
                    if any(p in kok for p in parcalar):
                        uri = _dosya_data_uri_olustur(os.path.join(ESER_KLASORU, dosya))
                        if uri:
                            return uri
            except OSError:
                pass
    return ""


def _yerel_dosya_bul(dosya_adi):
    if not dosya_adi:
        return ""
    temiz = str(dosya_adi).strip().replace("\\", "/")
    adaylar = [
        os.path.join(KLASOR, temiz),
        os.path.join(KLASOR, "assets", temiz),
        os.path.join(PORTRE_KLASORU, temiz),
        os.path.join(ESER_KLASORU, temiz),
        os.path.join(KLASOR, "assets", os.path.basename(temiz)),
        os.path.join(PORTRE_KLASORU, os.path.basename(temiz)),
        os.path.join(ESER_KLASORU, os.path.basename(temiz)),
    ]
    for yol in adaylar:
        if os.path.isfile(yol):
            return yol
    return ""


def resim_b64(dosya_adi):
    yol = _yerel_dosya_bul(dosya_adi)
    if yol:
        with open(yol, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""


def _en_cok_akim_bul(akim_listesi, yedek_donem):
    if not akim_listesi:
        return (yedek_donem or "").strip()
    sayac = {}
    for ak in akim_listesi:
        t = (ak or "").strip()
        if t:
            sayac[t] = sayac.get(t, 0) + 1
    if not sayac:
        return (yedek_donem or "").strip()
    return max(
        sayac.items(),
        key=lambda item: (
            item[1],
            -TUM_AKIMLAR_SIRASI.index(item[0])
            if item[0] in TUM_AKIMLAR_SIRASI
            else 999,
        ),
    )[0]


def _ulke_coz(ham_ulke, k_isim):
    temiz = (ham_ulke or "").strip()
    if temiz and temiz != "-":
        return temiz
    return BILinen_ULKELER.get(k_isim, "")


def _yasam_yillari_coz(ham_dogum, ham_olum, k_isim):
    d = str(ham_dogum or "").strip()
    o = str(ham_olum or "").strip()
    if d in {"-", "—", "–", "?"}:
        d = ""
    if o in {"-", "—", "–", "?"}:
        o = ""

    yedek_d, yedek_o = BILinen_YASAM_YILLARI.get(k_isim, ("", ""))
    if not d and yedek_d:
        d = yedek_d
    if not o and yedek_o:
        o = yedek_o

    if d and o:
        yasam = f"{d} – {o}"
    elif d:
        yasam = f"{d} –"
    elif o:
        yasam = f"– {o}"
    else:
        yasam = ""
    return d, o, yasam


def _ingres_kayitlarini_veritabanindan_sil(baglanti):
    cursor = baglanti.cursor()
    try:
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='sanatcilar'"
        )
        if not cursor.fetchone():
            return
        cursor.execute(
            "SELECT id FROM sanatcilar WHERE LOWER(COALESCE(isim, '')) LIKE '%ingres%'"
        )
        idler = [int(r[0]) for r in cursor.fetchall() if r[0] is not None]
        if idler:
            yer_tutucular = ",".join("?" for _ in idler)
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='tablolar'"
            )
            if cursor.fetchone():
                cursor.execute(
                    f"DELETE FROM tablolar WHERE sanatci_id IN ({yer_tutucular})",
                    idler,
                )
            cursor.execute(
                f"DELETE FROM sanatcilar WHERE id IN ({yer_tutucular})",
                idler,
            )
        cursor.execute(
            "DELETE FROM sanatcilar WHERE LOWER(COALESCE(isim, '')) LIKE '%ingres%'"
        )
        baglanti.commit()
    except sqlite3.Error:
        pass


def veritabanindan_sanatcilari_getir():
    veritabanini_olustur()
    baglanti = sqlite3.connect(VERITABANI_YOLU)
    cursor = baglanti.cursor()

    try:
        _ingres_kayitlarini_veritabanindan_sil(baglanti)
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
        col_oncelik = "COALESCE(s.oncelik, 100)" if "oncelik" in s_sutun else "100"

        cursor.execute(f"""
            SELECT
                s.id,
                COALESCE(s.isim, 'Bilinmeyen Sanatçı') AS isim,
                {col_dogum} AS dogum_yili,
                {col_olum} AS olum_yili,
                {col_ulke} AS ulke,
                {col_donem} AS donem,
                {col_biyo} AS biyografi,
                {col_portre} AS portre_url,
                {col_oncelik} AS oncelik
            FROM sanatcilar s
            ORDER BY {col_oncelik} ASC, s.id ASC
        """)
        sanatci_satirlari = cursor.fetchall()

        cursor.execute("PRAGMA table_info(tablolar)")
        t_sutun = {r[1] for r in cursor.fetchall()}
        if "gorsel_url" in t_sutun and "dosya_adi" in t_sutun:
            col_eser_gorsel = (
                "CASE WHEN TRIM(COALESCE(gorsel_url, '')) != '' THEN gorsel_url"
                " ELSE COALESCE(dosya_adi, '') END"
            )
        elif "gorsel_url" in t_sutun:
            col_eser_gorsel = "COALESCE(gorsel_url, '')"
        elif "dosya_adi" in t_sutun:
            col_eser_gorsel = "COALESCE(dosya_adi, '')"
        else:
            col_eser_gorsel = "''"

        cursor.execute(f"""
            SELECT
                sanatci_id,
                COALESCE(eser_adi, 'İsimsiz Eser') AS eser_adi,
                COALESCE(akim, '') AS akim,
                {col_eser_gorsel} AS gorsel
            FROM tablolar
            WHERE sanatci_id IS NOT NULL
            ORDER BY id ASC
        """)
        eser_satirlari = cursor.fetchall()
    finally:
        baglanti.close()

    sanatci_eserleri = {}
    for s_id, eser_adi, akim, gorsel in eser_satirlari:
        if s_id is None:
            continue
        sanatci_eserleri.setdefault(int(s_id), []).append({
            "ad": (eser_adi or "İsimsiz Eser").strip(),
            "akim": (akim or "").strip(),
            "gorsel": (gorsel or "").strip(),
        })

    sanatcilar = []
    for satir in sanatci_satirlari:
        (
            s_id,
            isim,
            dogum,
            olum,
            ulke,
            donem,
            biyo,
            portre_url,
            oncelik,
        ) = satir
        s_id = int(s_id)
        isim_temiz = (isim or "Bilinmeyen Sanatçı").strip()
        k_isim = _tr_kucuk(isim_temiz)

        if _kaldirilacak_sanatci_mi(k_isim):
            continue

        eser_listesi = sanatci_eserleri.get(s_id, [])
        if len(eser_listesi) == 0 and k_isim not in ESERSIZ_LISTEDE_KALACAKLAR:
            continue

        dogum_temiz, olum_temiz, yasam_yili = _yasam_yillari_coz(dogum, olum, k_isim)
        ulke_temiz = _ulke_coz(ulke, k_isim)
        donem_temiz = (donem or "").strip()
        biyo_temiz = (biyo or "").strip()

        yerel_portre_yol = _yerel_portre_dosya_yolu(isim_temiz)
        yerel_portre_rel = (
            os.path.relpath(yerel_portre_yol, KLASOR).replace("\\", "/")
            if yerel_portre_yol
            else ""
        )
        portre_kaynagi = _portre_kaynagi_coz(isim_temiz, portre_url)
        yedek_eser_gorseli = _eser_yedek_kaynagi_coz(eser_listesi, isim_temiz)

        if SADECE_PORTRELI and not (portre_kaynagi or yedek_eser_gorseli):
            continue

        eser_adlari = [e["ad"] for e in eser_listesi if e["ad"]]

        ak_listesi = []
        if donem_temiz and donem_temiz not in ak_listesi:
            ak_listesi.append(donem_temiz)
        for e in eser_listesi:
            if e["akim"] and e["akim"] not in ak_listesi:
                ak_listesi.append(e["akim"])

        gorunen_donem = _en_cok_akim_bul(ak_listesi, donem_temiz)

        gosterilecek_biyo = _iki_cumleye_indirge(
            metin=biyo_temiz,
            isim=isim_temiz,
            donem=gorunen_donem,
            ulke=ulke_temiz,
            eser_adlari=eser_adlari,
        )

        etkin_gorsel = portre_kaynagi or yedek_eser_gorseli

        sanatcilar.append({
            "id": s_id,
            "isim": isim_temiz,
            "dogum_yili": dogum_temiz,
            "olum_yili": olum_temiz,
            "yasam_yili": yasam_yili,
            "ulke": ulke_temiz,
            "donem": gorunen_donem,
            "akimlar": ak_listesi,
            "biyografi": gosterilecek_biyo,
            "ana_gorsel": portre_kaynagi,
            "yedek_gorsel": yedek_eser_gorseli,
            "portre_gorseli": etkin_gorsel,
            "gorsel_url": etkin_gorsel,
            "yerel_portre_dosyasi": yerel_portre_rel,
            "ilk_eser_adi": eser_adlari[0] if eser_adlari else "",
        })

    return sanatcilar


def render_sanatcilar():
    kullanici_ham = str(st.session_state.get("kullanici", "Elif"))
    kullanici = html.escape(kullanici_ham)
    kullanici_js = json.dumps(kullanici_ham, ensure_ascii=False)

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

    sanatcilar = veritabanindan_sanatcilari_getir()
    sanatcilar_js = json.dumps(sanatcilar, ensure_ascii=False)

    mevcut_akim_seti = set()
    for s in sanatcilar:
        for ak in s.get("akimlar") or []:
            if (ak or "").strip():
                mevcut_akim_seti.add(ak.strip())

    secilebilir_akimlar = [
        ak for ak in TUM_AKIMLAR_SIRASI if ak in mevcut_akim_seti
    ]
    for ak in sorted(mevcut_akim_seti):
        if ak not in secilebilir_akimlar:
            secilebilir_akimlar.append(ak)

    sabit_butonlar = [
        "Tümü",
        "Rönesans",
        "Empresyonizm",
        "Barok",
        "Sürrealizm",
        "Modern Sanat",
    ]
    filtre_butonlari_html = ""
    for idx, ak in enumerate(sabit_butonlar):
        aktif_sinif = " aktif" if idx == 0 else ""
        ak_esc = html.escape(ak)
        ak_js = html.escape(json.dumps(ak, ensure_ascii=False), quote=True)
        filtre_butonlari_html += (
            f'<button type="button" class="filtre-btn{aktif_sinif}"'
            f' data-akim="{ak_esc}" onclick="akimSec({ak_js}, this)">{ak_esc}</button>'
        )

    tum_secenekler_html = '<option value="Tümü">Tüm Akımlar</option>'
    for ak in secilebilir_akimlar:
        ak_esc = html.escape(ak)
        tum_secenekler_html += f'<option value="{ak_esc}">{ak_esc}</option>'

    arka_b64 = resim_b64(ARKA_PLAN_DOSYASI)
    if arka_b64:
        uzanti = os.path.splitext(ARKA_PLAN_DOSYASI)[1].lower()
        mime = "image/png" if uzanti == ".png" else "image/jpeg"
        arka_plan_css = (
            "linear-gradient(155deg, rgba(53, 42, 38, 0.42) 0%, rgba(32, 27, 31,"
            " 0.50) 52%, rgba(21, 18, 24, 0.58) 100%),"
            f' url("data:{mime};base64,{arka_b64}") center center / cover no-repeat'
            " fixed"
        )
    else:
        arka_plan_css = (
            "radial-gradient(ellipse at 22% 18%, rgba(214,160,110,.26) 0%,"
            " transparent 45%), radial-gradient(ellipse at 72% 22%,"
            " rgba(196,144,92,.14) 0%, transparent 50%), linear-gradient(155deg,"
            " #352a26 0%, #201b1f 52%, #151218 100%)"
        )

    html_icerik = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400;1,500&display=swap" rel="stylesheet">
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    background: {arka_plan_css};
    font-family: 'Cormorant Garamond', Georgia, serif;
    color: #f0dfc8;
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
    padding: 18px 26px 20px 26px;
    width: calc(100% - 260px);
    min-height: 100vh;
}}

.ust-satir {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 18px;
    margin-bottom: 12px;
}}
.sayfa-baslik {{
    font-size: 44px;
    color: #f3e2cc;
    font-weight: 600;
    line-height: 1.02;
    display: flex;
    align-items: center;
    gap: 10px;
}}
.sayfa-alt {{
    font-style: italic;
    font-size: 17.5px;
    color: #dfc09b;
    margin-top: 3px;
}}
.ust-sag {{
    display: flex;
    align-items: center;
    gap: 14px;
    margin-top: 4px;
}}
.arama-kutu {{
    width: 390px;
    max-width: 100%;
    display: flex;
    align-items: center;
    background: rgba(17, 13, 16, 0.84);
    border: 1px solid rgba(232, 201, 163, 0.28);
    border-radius: 999px;
    padding: 7px 16px;
}}
.arama-kutu input {{
    background: transparent;
    border: none;
    color: #f0dfc8;
    font-size: 15.5px;
    width: 100%;
    outline: none;
    font-family: 'Cormorant Garamond', Georgia, serif;
    margin-left: 9px;
}}
.arama-kutu input::placeholder {{ color: #8c765d; }}
.profil-rozet {{
    width: 34px;
    height: 34px;
    border-radius: 50%;
    border: 1px solid rgba(232, 201, 163, 0.45);
    background: rgba(24, 19, 22, 0.85);
    color: #ecd0ab;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 15px;
    flex-shrink: 0;
    cursor: pointer;
    transition: all 0.2s ease;
}}
.profil-rozet:hover {{
    background: linear-gradient(180deg, #e2be8d 0%, #c4975e 100%);
    color: #1a1315;
    border-color: #f0d5b0;
}}

.filtre-satir {{
    display: flex;
    flex-wrap: wrap;
    gap: 9px;
    margin-bottom: 15px;
}}
.filtre-btn {{
    background: rgba(22, 17, 20, 0.85);
    border: 1px solid rgba(232, 201, 163, 0.24);
    color: #dfc2a0;
    padding: 6px 17px;
    border-radius: 999px;
    font-size: 15.5px;
    font-family: 'Cormorant Garamond', Georgia, serif;
    cursor: pointer;
    transition: all 0.22s ease;
}}
.filtre-btn:hover, .filtre-btn.aktif {{
    background: linear-gradient(180deg, #e2be8d 0%, #c4975e 100%);
    color: #1a1315;
    border-color: #f0d5b0;
    font-weight: 600;
}}
select.filtre-btn option {{
    background: #1a1418;
    color: #f0dfc8;
}}

.sanatci-duzen {{
    display: grid;
    grid-template-columns: minmax(0, 1.55fr) minmax(0, 0.95fr);
    gap: 20px;
    align-items: start;
}}

.sanatci-grid {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    grid-auto-rows: 224px;
    gap: 15px;
}}
.sanatci-kart {{
    height: 224px;
    background: rgba(23, 18, 20, 0.68);
    border: 1px solid rgba(232, 201, 163, 0.22);
    border-radius: 14px;
    padding: 0;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    cursor: pointer;
    transition: transform 0.22s ease, border-color 0.22s ease;
    box-shadow: 0 10px 24px rgba(0,0,0,0.45);
    min-width: 0;
    width: 100%;
}}
.sanatci-kart:hover, .sanatci-kart.secili {{
    transform: translateY(-2px);
    border-color: rgba(232, 201, 163, 0.52);
}}
.altin-cerceve {{
    border: none;
    outline: none;
    border-radius: 0;
    overflow: hidden;
    box-shadow: none;
    height: 172px;
    flex: 0 0 172px;
    width: 100%;
    background: #251f21;
    position: relative;
}}
.sanatci-kart-alt {{
    height: 52px;
    flex: 0 0 52px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    padding: 6px 10px;
    background: rgba(25, 20, 22, 0.72);
    backdrop-filter: blur(4px);
}}
.sanatci-kart-metin {{
    min-width: 0;
    flex: 1;
}}
.sanatci-ad {{
    font-size: 16px;
    font-weight: 600;
    color: #f3e2cc;
    line-height: 1.15;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.sanatci-yil {{
    font-style: italic;
    font-size: 13.5px;
    color: #bfa07e;
    margin-top: 2px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.kart-ok {{
    width: 24px;
    height: 24px;
    border-radius: 50%;
    border: 1px solid rgba(232, 201, 163, 0.35);
    background: rgba(26, 20, 24, 0.85);
    color: #e6cfae;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    flex-shrink: 0;
}}

.sayfalama {{
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 12px;
    margin-top: 13px;
    color: #e6cfae;
    font-size: 15px;
}}
.sayfa-ok {{
    width: 28px;
    height: 28px;
    border-radius: 50%;
    border: 1px solid rgba(232, 201, 163, 0.35);
    background: rgba(20, 16, 19, 0.88);
    color: #ecd0ab;
    cursor: pointer;
    font-size: 15px;
}}

.detay-panel {{
    height: 516px;
    background: rgba(17, 13, 16, 0.92);
    border: 1px solid rgba(217, 176, 136, 0.38);
    border-radius: 16px;
    padding: 14px 18px 14px 18px;
    box-shadow: 0 16px 36px rgba(0,0,0,0.55);
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    overflow: hidden;
    min-width: 0;
}}
.detay-cerceve {{
    border: 3px solid #b88746;
    outline: 1px solid rgba(240, 206, 152, 0.55);
    border-radius: 10px;
    overflow: hidden;
    height: 274px;
    flex: 0 0 274px;
    width: 100%;
    background: #251f21;
    position: relative;
}}
#detayGorsel {{
    width: 100%;
    height: 100%;
}}
.favori-ikon {{
    position: absolute;
    top: 10px;
    right: 10px;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: rgba(18, 14, 17, 0.78);
    border: 1px solid rgba(232, 201, 163, 0.45);
    color: #f3e2cc;
    font-size: 16px;
    cursor: pointer;
    z-index: 2;
}}
.detay-isim {{
    text-align: center;
    font-size: 25px;
    color: #f3e2cc;
    font-weight: 600;
    margin-top: 8px;
    margin-bottom: 8px;
    line-height: 1.15;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.detay-satir {{
    font-size: 14.2px;
    color: #e6d2b8;
    margin-bottom: 3px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.detay-etiket {{
    color: #c7a57c;
}}
.detay-biyo {{
    font-size: 13.8px;
    line-height: 1.32;
    color: #e8d6be;
    margin: 4px 0 8px 0;
    border-top: 1px solid rgba(232, 201, 163, 0.14);
    padding-top: 5px;
    max-height: 46px;
    overflow: hidden;
}}
.favori-btn {{
    margin-top: auto;
    width: 100%;
    height: 38px;
    flex: 0 0 38px;
    padding: 0 14px;
    border-radius: 9px;
    border: 1px solid rgba(232, 201, 163, 0.45);
    background: linear-gradient(90deg, #b6844b 0%, #d5ae7c 50%, #b6844b 100%);
    color: #1c1517;
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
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
            <div class="menu-item aktif" onclick="sayfayaGit('sanatcilar')"><span class="menu-ikon">👥</span><span>Sanatçılar</span></div>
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
        <div class="ust-satir">
            <div>
                <div class="sayfa-baslik">
                    <svg width="32" height="32" viewBox="0 0 100 100">
                        <polygon points="50,2 56,44 98,50 56,56 50,98 44,56 2,50 44,44" fill="#ecd0ab"/>
                        <circle cx="50" cy="50" r="4" fill="#241f22"/>
                    </svg>
                    Sanatçılar
                </div>
                <div class="sayfa-alt" id="altBaslik">Sanat tarihinin en önemli isimlerini keşfet!</div>
            </div>
            <div class="ust-sag">
                <div class="arama-kutu">
                    <span style="color:#d9b088; font-size:14px;">🔍</span>
                    <input id="sanatciArama" type="text" placeholder="Sanatçı ara..." oninput="filtrele()">
                </div>
                <button type="button" class="profil-rozet" title="Ayarlar ({kullanici})" onclick="sayfayaGit('ayarlar')">👤</button>
            </div>
        </div>

        <div class="filtre-satir">
            {filtre_butonlari_html}
            <select id="tumAkimlarSec" class="filtre-btn" style="background:rgba(22,17,20,0.92); color:#f0dfc8;" onchange="akimSec(this.value, null)">
                {tum_secenekler_html}
            </select>
        </div>

        <div class="sanatci-duzen">
            <div>
                <div class="sanatci-grid" id="sanatciGrid"></div>
                <div class="sayfalama">
                    <button type="button" class="sayfa-ok" onclick="sayfaDegistir(-1)">‹</button>
                    <span id="sayfaGostergesi">1 / 1</span>
                    <button type="button" class="sayfa-ok" onclick="sayfaDegistir(1)">›</button>
                </div>
            </div>

            <div class="detay-panel">
                <div class="detay-cerceve">
                    <div id="detayGorsel"></div>
                    <button type="button" class="favori-ikon" id="kalpBtn" onclick="favoriDegistir()" title="Favorilere Ekle">♡</button>
                </div>
                <div class="detay-isim" id="detayAd">-</div>
                <div class="detay-satir"><span class="detay-etiket">🗓️ Doğum – Ölüm:</span> <span id="detayYasam">-</span></div>
                <div class="detay-satir"><span class="detay-etiket">🌍 Ülke:</span> <span id="detayUlke">-</span></div>
                <div class="detay-satir"><span class="detay-etiket">🎨 Dönem:</span> <span id="detayDonem">-</span></div>
                <div style="text-align:center; color:#d9b088; font-size:12px; margin-top:2px;">✦</div>
                <div class="detay-biyo" id="detayBiyo"></div>
                <button type="button" class="favori-btn" id="gitButon" onclick="sanatciEserlerineGit()">Git →</button>
            </div>
        </div>
    </div>

<script>
const sanatciVerileri = {sanatcilar_js};
const AKTIF_KULLANICI = {kullanici_js};
const DEPO_ANAHTARI = "sanat_pusulasi_favoriler_v1_" + AKTIF_KULLANICI;
const DURUM_ANAHTARI = "sanat_pusulasi_sanatci_durum_" + AKTIF_KULLANICI;
const GERI_DON_ANAHTARI = "sanat_pusulasi_sanatci_geri_don_" + AKTIF_KULLANICI;
const SAYFA_BASI = {SAYFA_BASI_SANATCI};

let aktifAkim = "Tümü";
let aktifSayfa = 1;
let aktifSanatciId = sanatciVerileri.length > 0 ? sanatciVerileri[0].id : 0;

function kayitliFavorileriAl() {{
    try {{
        const ham = window.parent.localStorage.getItem(DEPO_ANAHTARI);
        const dizi = ham ? JSON.parse(ham) : [];
        return Array.isArray(dizi) ? dizi : [];
    }} catch (e) {{
        return [];
    }}
}}

function kayitliFavorileriYaz(dizi) {{
    try {{
        window.parent.localStorage.setItem(DEPO_ANAHTARI, JSON.stringify(dizi));
    }} catch (e) {{}}
}}

function mevcutSayfaHesapla(listeUzunlugu) {{
    const toplamSayfa = Math.max(1, Math.ceil(listeUzunlugu / SAYFA_BASI));
    if (aktifSayfa > toplamSayfa) aktifSayfa = toplamSayfa;
    if (aktifSayfa < 1) aktifSayfa = 1;
    return {{ toplamSayfa, baslangic: (aktifSayfa - 1) * SAYFA_BASI }};
}}

function mevcutDurumuKaydet() {{
    try {{
        const aramaEl = document.getElementById("sanatciArama");
        const aramaMetni = aramaEl ? String(aramaEl.value || "") : "";
        const kayit = {{
            aktifAkim: aktifAkim || "Tümü",
            aktifSayfa: Number(aktifSayfa) || 1,
            aktifSanatciId: aktifSanatciId,
            arama: aramaMetni
        }};
        window.parent.localStorage.setItem(DURUM_ANAHTARI, JSON.stringify(kayit));
        try {{
            window.sessionStorage.setItem(DURUM_ANAHTARI, JSON.stringify(kayit));
        }} catch (e2) {{}}
    }} catch (e) {{}}
}}

function sanatciDurumunuTemizle() {{
    try {{
        window.parent.localStorage.removeItem(GERI_DON_ANAHTARI);
        window.parent.localStorage.removeItem(DURUM_ANAHTARI);
        window.parent.localStorage.removeItem("sanat_pusulasi_sanatci_mod_" + AKTIF_KULLANICI);
        try {{
            window.sessionStorage.removeItem(DURUM_ANAHTARI);
        }} catch (e2) {{}}
    }} catch (e) {{}}
}}

function geriDonBayraginiAyarla(aktif) {{
    try {{
        if (aktif) {{
            window.parent.localStorage.setItem(GERI_DON_ANAHTARI, "1");
        }} else {{
            window.parent.localStorage.removeItem(GERI_DON_ANAHTARI);
        }}
    }} catch (e) {{}}
}}

function kayitliDurumuOku() {{
    try {{
        const ham = window.parent.localStorage.getItem(DURUM_ANAHTARI);
        if (!ham) return null;
        const parsed = JSON.parse(ham);
        return parsed && typeof parsed === "object" ? parsed : null;
    }} catch (e) {{
        return null;
    }}
}}

function geriDonBayragiVarMi() {{
    try {{
        if (window.parent.localStorage.getItem(GERI_DON_ANAHTARI) === "1") {{
            return true;
        }}
        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        if (u.searchParams.get("sanatci_geri_don") === "1") {{
            return true;
        }}
    }} catch (e) {{}}
    return false;
}}

let favoriler = new Set(
    kayitliFavorileriAl()
        .filter(x => typeof x.anahtar === "string" && x.anahtar.startsWith("sanatci_"))
        .map(x => Number(x.anahtar.replace("sanatci_", "")))
);

function urlParametreleriniGuvenliTemizle(u) {{
    ["detay", "eser_id", "eser_ad", "sanatci", "sanatci_id", "sanatci_mod", "sanatci_geri_don", "geri", "donus_eser_id", "onceki_eser_id", "gorsel"].forEach(k => u.searchParams.delete(k));
    const mevcutGorsel = u.searchParams.get("gorsel") || "";
    if (mevcutGorsel.startsWith("data:") || mevcutGorsel.length > 300) {{
        u.searchParams.delete("gorsel");
    }}
}}

function sayfayaGit(hedef) {{
    sanatciDurumunuTemizle();
    try {{
        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        urlParametreleriniGuvenliTemizle(u);
        window.parent.history.replaceState({{}}, "", u.toString());
    }} catch (e) {{}}
    const btn = window.parent.document.querySelector(".st-key-gecis_" + hedef + " button");
    if (btn) btn.click();
}}

function sanatciEserlerineGit() {{
    const s = sanatciVerileri.find(x => String(x.id) === String(aktifSanatciId)) || sanatciVerileri[0];
    if (!s) return;

    aktifSanatciId = s.id;
    mevcutDurumuKaydet();
    geriDonBayraginiAyarla(true);

    const seciliGorsel = String(s.ana_gorsel || s.yedek_gorsel || s.portre_gorseli || "").trim();
    const guncelSanatci = Object.assign({{}}, s, {{
        ana_gorsel: seciliGorsel,
        portre_gorseli: seciliGorsel,
        gorsel_url: seciliGorsel,
        dosya: seciliGorsel
    }});

    // Adres çubuğuna asla base64 (data:) veya uzun string yazma
    const yerelGorsel = String(s.yerel_portre_dosyasi || "").trim();
    const urlGorsel = (!seciliGorsel.startsWith("data:") && seciliGorsel.length <= 300)
        ? seciliGorsel
        : yerelGorsel;

    try {{
        window.parent.localStorage.setItem("sanat_pusulasi_sanatci_mod_" + AKTIF_KULLANICI, "1");
        window.parent.localStorage.setItem("sanat_pusulasi_secili_sanatci_" + AKTIF_KULLANICI, JSON.stringify(guncelSanatci));
        window.parent.localStorage.setItem("sanat_pusulasi_secili_sanatci_adi_" + AKTIF_KULLANICI, String(s.isim || ""));
        window.parent.localStorage.setItem("sanat_pusulasi_secili_sanatci_gorsel_" + AKTIF_KULLANICI, seciliGorsel);
        window.parent.localStorage.removeItem("sanat_pusulasi_secili_eser_id_" + AKTIF_KULLANICI);
        const baseHref = window.parent.location.href || window.top.location.href || window.location.href;
        const u = new URL(baseHref);
        u.searchParams.set("detay", "1");
        u.searchParams.set("sanatci_mod", "1");
        u.searchParams.set("sanatci_geri_don", "1");
        u.searchParams.set("sanatci_id", String(s.id || 0));
        u.searchParams.set("sanatci", String(s.isim || ""));
        if (urlGorsel && !urlGorsel.startsWith("data:") && urlGorsel.length <= 300) {{
            u.searchParams.set("gorsel", urlGorsel);
        }} else {{
            u.searchParams.delete("gorsel");
        }}
        u.searchParams.delete("eser_id");
        u.searchParams.delete("eser_ad");
        window.parent.history.replaceState({{}}, "", u.toString());
    }} catch (e) {{}}

    const btnDetay = window.parent.document.querySelector(".st-key-gecis_eser_detay button");
    const btnGaleri = window.parent.document.querySelector(".st-key-gecis_galeri button");
    if (btnDetay) {{
        btnDetay.click();
    }} else if (btnGaleri) {{
        btnGaleri.click();
    }}
}}

function metinEsc(str) {{
    return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}}

function kisaCumleKirp(cumle, maxUzunluk = 58) {{
    let s = String(cumle || "").replace(/\s+/g, " ").trim();
    if (!s) return "";
    s = s.replace(/[.!?]+$/g, "").trim();
    const ekler = /\s+(olan|eden|yapan|veren|alan|kılan|için|ile|ve|veya|ama|fakat|ancak|arasında|üzerinde|boyunca|göre|kadar|bir|bu|şu|o)$/i;
    s = s.replace(ekler, "").trim();
    if (s.length > maxUzunluk) {{
        const kisa = s.slice(0, maxUzunluk).replace(/\s+\S*$/, "").replace(ekler, "").trim();
        s = kisa || s.slice(0, maxUzunluk).trim();
    }}
    s = s.replace(/[,;:]+$/g, "").trim();
    return s ? s + "." : "";
}}

function ikiCumleYap(metin, sObj) {{
    const temiz = String(metin || "").replace(/\s+/g, " ").trim();
    const parcalar = temiz
        ? temiz.split(/(?<=[.!?])\s+/).map(x => x.trim()).filter(Boolean)
        : [];
    const ad = (sObj && sObj.isim) || "Sanatçı";
    const donem = (sObj && sObj.donem) || "";
    const ulke = (sObj && sObj.ulke) || "";
    const eser = (sObj && sObj.ilk_eser_adi) || "";

    let c1 = parcalar[0] ? kisaCumleKirp(parcalar[0], 58) : "";
    let c2 = parcalar[1] ? kisaCumleKirp(parcalar[1], 58) : "";

    if (!c1) {{
        c1 = donem
            ? kisaCumleKirp(`${{ad}}, ${{donem}} döneminde eserler verdi`, 58)
            : kisaCumleKirp(`${{ad}}, sanat tarihinde yer alır`, 58);
    }}
    if (!c2) {{
        c2 = eser
            ? kisaCumleKirp(`Öne çıkan eseri ${{eser}} yapıtıdır`, 58)
            : (ulke
                ? kisaCumleKirp(`${{ulke}} kökenli sanatçı, özgün eserler verdi`, 58)
                : kisaCumleKirp("Biçim ve renk dengesini öne çıkarır", 58));
    }}
    return `${{c1}} ${{c2}}`.trim();
}}

function tekGorselHtml(kaynak, yedekKaynak, baslik) {{
    const birincil = String(kaynak || "").trim();
    const ikincil = String(yedekKaynak || "").trim();
    const alt = metinEsc(baslik || "Sanatçı");
    const ilkSrc = birincil || ikincil;

    if (!ilkSrc) {{
        return `<div style="width:100%; height:100%; display:flex; align-items:center; justify-content:center; font-size:36px; color:#d9b088; background:#251f21;">👤</div>`;
    }}

    const yedekVeri = (birincil && ikincil && birincil !== ikincil) ? ikincil : "";

    return `<div style="width:100%; height:100%; position:relative; overflow:hidden; background:#251f21;">
        <img src="${{metinEsc(ilkSrc)}}" data-yedek="${{metinEsc(yedekVeri)}}" alt="${{alt}}" loading="eager" decoding="async" referrerpolicy="no-referrer"
             style="width:100%; height:100%; object-fit:cover; object-position:center top; background:#251f21; display:block;"
             onerror="if (this.dataset.yedek && !this.dataset.yedekDenendi) {{ this.dataset.yedekDenendi = '1'; this.src = this.dataset.yedek; }} else {{ this.style.display='none'; if (this.nextElementSibling) this.nextElementSibling.style.display='flex'; }}">
        <div style="display:none; width:100%; height:100%; align-items:center; justify-content:center; font-size:36px; color:#d9b088; background:#251f21;">👤</div>
    </div>`;
}}

function filtrelenmisSanatcilar() {{
    const q = (document.getElementById("sanatciArama").value || "").toLocaleLowerCase("tr").trim();
    const seciliAkim = (aktifAkim || "Tümü").toLocaleLowerCase("tr").trim();

    return sanatciVerileri.filter(s => {{
        const sAkimlar = (s.akimlar || []).map(a => String(a || "").toLocaleLowerCase("tr").trim());
        const akimUygun = (seciliAkim === "tümü") || sAkimlar.includes(seciliAkim);
        const aramaUygun = !q ||
            String(s.isim || "").toLocaleLowerCase("tr").includes(q) ||
            String(s.ulke || "").toLocaleLowerCase("tr").includes(q) ||
            String(s.donem || "").toLocaleLowerCase("tr").includes(q) ||
            sAkimlar.some(a => a.includes(q));
        return akimUygun && aramaUygun;
    }});
}}

function sayfaCiz() {{
    const liste = filtrelenmisSanatcilar();
    document.getElementById("altBaslik").textContent = `Sanat tarihinin en önemli isimlerini keşfet! (${{liste.length}} Sanatçı)`;

    const {{ toplamSayfa, baslangic }} = mevcutSayfaHesapla(liste.length);
    const gosterilecek = liste.slice(baslangic, baslangic + SAYFA_BASI);

    const grid = document.getElementById("sanatciGrid");
    if (gosterilecek.length === 0) {{
        grid.innerHTML = `<div style="grid-column: 1 / -1; text-align:center; padding:32px; color:#dfc09b; font-size:18px;">Filtre veya arama kriterine uygun sanatçı bulunamadı.</div>`;
    }} else {{
        grid.innerHTML = gosterilecek.map(s => {{
            const seciliSinif = s.id === aktifSanatciId ? " secili" : "";
            const gorselHtml = tekGorselHtml(s.ana_gorsel, s.yedek_gorsel, s.isim);
            return `
                <div class="sanatci-kart${{seciliSinif}}" onclick="sanatciSec(${{s.id}})">
                    <div class="altin-cerceve">
                        ${{gorselHtml}}
                    </div>
                    <div class="sanatci-kart-alt">
                        <div class="sanatci-kart-metin">
                            <div class="sanatci-ad" title="${{metinEsc(s.isim)}}">${{metinEsc(s.isim)}}</div>
                            <div class="sanatci-yil">${{metinEsc(s.yasam_yili || "")}}</div>
                        </div>
                        <div class="kart-ok">→</div>
                    </div>
                </div>
            `;
        }}).join("");
    }}

    document.getElementById("sayfaGostergesi").textContent = `${{aktifSayfa}} / ${{toplamSayfa}}`;
    mevcutDurumuKaydet();
}}

function sayfaDegistir(yon) {{
    aktifSayfa += yon;
    sayfaCiz();
    const liste = filtrelenmisSanatcilar();
    const {{ baslangic }} = mevcutSayfaHesapla(liste.length);
    const sayfadakiler = liste.slice(baslangic, baslangic + SAYFA_BASI);
    if (sayfadakiler.length > 0 && !sayfadakiler.some(x => x.id === aktifSanatciId)) {{
        sanatciSec(sayfadakiler[0].id);
    }}
}}

function sanatciSec(id) {{
    const s = sanatciVerileri.find(x => x.id === id);
    if (!s) return;
    aktifSanatciId = id;

    document.getElementById("detayGorsel").innerHTML = tekGorselHtml(s.ana_gorsel, s.yedek_gorsel, s.isim);
    document.getElementById("detayAd").textContent = s.isim;
    document.getElementById("detayYasam").textContent = s.yasam_yili || "-";
    document.getElementById("detayUlke").textContent = s.ulke || "-";
    document.getElementById("detayDonem").textContent = s.donem || "-";
    document.getElementById("detayBiyo").textContent = ikiCumleYap(s.biyografi, s);

    favoriDurumGuncelle();
    sayfaCiz();
}}

function favoriDegistir() {{
    const s = sanatciVerileri.find(x => x.id === aktifSanatciId);
    if (!s) return;
    const anahtar = "sanatci_" + s.id;
    let liste = kayitliFavorileriAl();

    if (favoriler.has(aktifSanatciId)) {{
        favoriler.delete(aktifSanatciId);
        liste = liste.filter(x => x.anahtar !== anahtar);
    }} else {{
        favoriler.add(aktifSanatciId);
        if (!liste.some(x => x.anahtar === anahtar)) {{
            liste.push({{
                anahtar: anahtar,
                tur: "Sanatçı",
                ad: s.isim,
                alt_bilgi: s.donem || s.ulke || "Sanatçı",
                yil: s.yasam_yili || "",
                dosya: s.ana_gorsel || s.yedek_gorsel || "",
                ikon: "👤",
                aciklama: ikiCumleYap(s.biyografi, s)
            }});
        }}
    }}
    kayitliFavorileriYaz(liste);
    favoriDurumGuncelle();
}}

function favoriDurumGuncelle() {{
    const eklendi = favoriler.has(aktifSanatciId);
    document.getElementById("kalpBtn").textContent = eklendi ? "♥" : "♡";
}}

function akimSec(akim, btn) {{
    aktifAkim = akim;
    aktifSayfa = 1;
    const butonlar = Array.from(document.querySelectorAll("button.filtre-btn"));
    butonlar.forEach(b => b.classList.remove("aktif"));
    if (btn) {{
        btn.classList.add("aktif");
    }} else {{
        const eslesen = butonlar.find(b => b.getAttribute("data-akim") === akim);
        if (eslesen) eslesen.classList.add("aktif");
    }}
    const secKutusu = document.getElementById("tumAkimlarSec");
    if (secKutusu) {{
        const varMi = Array.from(secKutusu.options).some(o => o.value === akim);
        secKutusu.value = varMi ? akim : "Tümü";
    }}
    sayfaCiz();
}}

function filtrele() {{
    aktifSayfa = 1;
    sayfaCiz();
}}

function baslangicDurumunuYukle() {{
    if (!geriDonBayragiVarMi()) {{
        sanatciDurumunuTemizle();
        aktifAkim = "Tümü";
        aktifSayfa = 1;
        aktifSanatciId = sanatciVerileri.length > 0 ? sanatciVerileri[0].id : 0;
        const aramaEl = document.getElementById("sanatciArama");
        if (aramaEl) aramaEl.value = "";
        sayfaCiz();
        if (sanatciVerileri.length > 0) {{
            sanatciSec(sanatciVerileri[0].id);
        }}
        favoriDurumGuncelle();
        return;
    }}

    geriDonBayraginiAyarla(false);
    const kayit = kayitliDurumuOku();

    if (kayit) {{
        if (typeof kayit.arama === "string") {{
            const aramaEl = document.getElementById("sanatciArama");
            if (aramaEl) aramaEl.value = kayit.arama;
        }}
        if (typeof kayit.aktifAkim === "string" && kayit.aktifAkim) {{
            aktifAkim = kayit.aktifAkim;
            const butonlar = Array.from(document.querySelectorAll("button.filtre-btn"));
            butonlar.forEach(b => b.classList.remove("aktif"));
            const eslesen = butonlar.find(b => b.getAttribute("data-akim") === aktifAkim);
            if (eslesen) eslesen.classList.add("aktif");
            const secKutusu = document.getElementById("tumAkimlarSec");
            if (secKutusu) {{
                const varMi = Array.from(secKutusu.options).some(o => o.value === aktifAkim);
                secKutusu.value = varMi ? aktifAkim : "Tümü";
            }}
        }}
        if (Number(kayit.aktifSayfa) >= 1) {{
            aktifSayfa = Number(kayit.aktifSayfa);
        }}
        if (kayit.aktifSanatciId !== undefined && kayit.aktifSanatciId !== null) {{
            const hedefId = Number(kayit.aktifSanatciId);
            if (sanatciVerileri.some(x => Number(x.id) === hedefId)) {{
                aktifSanatciId = hedefId;
            }}
        }}
    }}

    const liste = filtrelenmisSanatcilar();
    if (liste.length > 0) {{
        const indeks = liste.findIndex(x => Number(x.id) === Number(aktifSanatciId));
        if (indeks >= 0 && (!kayit || !kayit.aktifSayfa)) {{
            aktifSayfa = Math.floor(indeks / SAYFA_BASI) + 1;
        }}
        const {{ baslangic }} = mevcutSayfaHesapla(liste.length);
        const sayfadakiler = liste.slice(baslangic, baslangic + SAYFA_BASI);
        const secili = sayfadakiler.find(x => Number(x.id) === Number(aktifSanatciId)) || sayfadakiler[0] || liste[0];
        if (secili) {{
            aktifSanatciId = secili.id;
            sayfaCiz();
            sanatciSec(secili.id);
            favoriDurumGuncelle();
            return;
        }}
    }}

    sayfaCiz();
    if (sanatciVerileri.length > 0) {{
        sanatciSec(sanatciVerileri[0].id);
    }}
    favoriDurumGuncelle();
}}

baslangicDurumunuYukle();
</script>
</body>
</html>
"""

    components.html(html_icerik, height=940, scrolling=True)