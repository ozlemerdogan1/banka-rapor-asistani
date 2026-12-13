import re

import pandas as pd

import asistan


def sayilar(metin):
    return [s.rstrip(".") for s in re.findall(r"\d[\d.]*(?:,\d+)?", metin)]


def isaret(x):
    return "-" if x is None else ("✓" if x else "✗")


testler = pd.read_csv("tests/test_seti.csv", dtype=str, keep_default_na=False)
kayitlar = []
toplam_giris = 0

for _, t in testler.iterrows():
    try:
        cevap, adaylar, kullanim = asistan.sor(t["soru"])
        toplam_giris += kullanim.input_tokens
    except Exception as e:
        cevap, adaylar = f"HATA: {e}", None

    if t["tur"] == "bulunamaz":
        dogru = cevap.strip().lower().startswith("bulamad")
        bulundu = None
        sayfa_ok = None
    else:
        if adaylar is not None:
            secilen = {(int(a), int(b)) for a, b in zip(adaylar["rapor_yili"], adaylar["basili_sayfa"])}
        else:
            secilen = set()
        bulundu = (int(t["rapor_yili"]), int(t["basili_sayfa"])) in secilen
        sayfa_ok = t["basili_sayfa"] in set(re.findall(r"s\.\s*(\d+)", cevap))
        if t["tur"] == "sayı":
            dogru = all(n in cevap for n in sayilar(t["beklenen_cevap"]))
        else:
            dogru = None  # karşılaştırma: elle bakılacak

    print(f"{t['id']:>3} {t['tur']:<14} sayfa seçildi:{isaret(bulundu)}  değer:{isaret(dogru)}  kaynak sayfa:{isaret(sayfa_ok)}")
    kayitlar.append({
        "id": t["id"], "tur": t["tur"], "soru": t["soru"], "beklenen": t["beklenen_cevap"],
        "cevap": cevap, "sayfa_secildi": bulundu, "deger_dogru": dogru, "kaynak_sayfa_dogru": sayfa_ok,
    })

sonuc = pd.DataFrame(kayitlar)
sonuc.to_csv("tests/sonuclar.csv", index=False)

sayi = sonuc[sonuc["tur"] == "sayı"]
yok = sonuc[sonuc["tur"] == "bulunamaz"]
aranan = sonuc[sonuc["tur"] != "bulunamaz"]
print("\n=== ÖZET ===")
print(f"Sayı soruları, değer doğru:     {int(sayi['deger_dogru'].sum())}/{len(sayi)}")
print(f"Doğru sayfa aday listesinde:    {int(aranan['sayfa_secildi'].sum())}/{len(aranan)}")
print(f"Doğru kaynak sayfa belirtildi:  {int(aranan['kaynak_sayfa_dogru'].sum())}/{len(aranan)}")
print(f"'Bulamadım' denmesi gerekenler: {int(yok['deger_dogru'].sum())}/{len(yok)}")
print(f"Toplam giriş token'ı: {toplam_giris}")

print("\n=== ELLE BAKILACAK (karşılaştırma) ===")
for _, r in sonuc[sonuc["tur"] == "karşılaştırma"].iterrows():
    print(f"\n[{r['id']}] Beklenen: {r['beklenen']}\nCevap: {r['cevap']}")