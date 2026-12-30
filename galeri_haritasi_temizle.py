import json
import os

KLASOR = os.path.dirname(os.path.abspath(__file__))
HARITA_YOLU = os.path.join(KLASOR, "muze_galeri_haritasi.json")
EKSIK_YOLU = os.path.join(KLASOR, "eksik_muzeler.json")

# Yurtdışı müzelerde hangi anahtar biçimini esas alacaksan ona göre ayarla:
# True -> "yd_louvre" kalsın, "louvre" silinsin
# False -> "louvre" kalsın, "yd_louvre" silinsin
YD_ONEK_ONCELIKLI = True


def dosya_var_mi(rel_yol: str) -> bool:
    temiz = str(rel_yol or "").strip().lstrip("/").replace("\\", "/")
    if temiz.startswith("app/"):
        temiz = temiz[4:]
    return bool(temiz) and os.path.isfile(os.path.join(KLASOR, temiz))


def main():
    with open(HARITA_YOLU, "r", encoding="utf-8") as f:
        ham = json.load(f)

    # 1. Disk doğrulaması ve temizlik
    temiz_harita = {}
    for anahtar, liste in ham.items():
        if not isinstance(liste, list):
            temiz_harita[anahtar] = []
            continue
        gecerli = []
        for yol in liste:
            if isinstance(yol, str) and (yol.startswith(("http://", "https://")) or dosya_var_mi(yol)):
                if yol not in gecerli:
                    gecerli.append(yol)
        temiz_harita[anahtar] = gecerli

    # 2. Çift anahtarları (x ve yd_x) tekilleştir
    anahtar_seti = set(temiz_harita.keys())
    cikarilacaklar = set()

    for k in list(anahtar_seti):
        if k.startswith("yd_"):
            baz = k[3:]
            if baz in anahtar_seti:
                if YD_ONEK_ONCELIKLI:
                    if not temiz_harita[k] and temiz_harita[baz]:
                        temiz_harita[k] = temiz_harita[baz]
                    cikarilacaklar.add(baz)
                else:
                    if not temiz_harita[baz] and temiz_harita[k]:
                        temiz_harita[baz] = temiz_harita[k]
                    cikarilacaklar.add(k)

    for k in cikarilacaklar:
        temiz_harita.pop(k, None)

    # 3. Eksik (boş) anahtarları çıkar
    eksik_anahtarlar = sorted([k for k, v in temiz_harita.items() if not v])

    with open(HARITA_YOLU, "w", encoding="utf-8") as f:
        json.dump(temiz_harita, f, ensure_ascii=False, indent=2)

    with open(EKSIK_YOLU, "w", encoding="utf-8") as f:
        json.dump(eksik_anahtarlar, f, ensure_ascii=False, indent=2)

    print(f"Temizlenen anahtar sayısı: {len(cikarilacaklar)}")
    print(f"Toplam müze kaydı: {len(temiz_harita)}")
    print(f"Görseli eksik müze sayısı: {len(eksik_anahtarlar)}")
    print(f"Eksik liste kaydedildi: {EKSIK_YOLU}")


if __name__ == "__main__":
    main()