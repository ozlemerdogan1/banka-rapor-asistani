import re
import sys

import pandas as pd

import asistan

dosya = sys.argv[1] if len(sys.argv) > 1 else "tests/test_seti.csv"
cikti = dosya.replace(".csv", "_sonuclar.csv")


def sayilar(metin):
    return [s.rstrip(".") for s in re.findall(r"\d[\d.]*(?:,\d+)?", metin)]


def isaret(x):
    return "-" if x is None else ("✓" if x else "✗")


def atifta_var(cevap, degerler):
    # Atıf yapılan sayfalardan en az birinde beklenen rakamlar gerçekten var mı?
    atiflar = {int(p) for p in re.findall(r"s\.\s*(\d+)", cevap)}
    sayfalar = asistan.df[asistan.df["basili_sayfa"].isin(atiflar)]
    return any(all(n in m for n in degerler) for m in sayfalar["metin"])


testler = pd.read_csv(dosya, dtype=str, keep_default_na=False)
kayitlar = []
toplam_giris = 0

for _, t in testler.iterrows():
    try:
        cevap, adaylar, kullanim = asistan.sor(t["soru"])
        toplam_giris += kullanim.input_tokens
    except Exception as e:
        cevap, adaylar = f"HATA: {e}", None

    atif_ok = None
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
            degerler = sayilar(t["beklenen_cevap"])
            dogru = all(n in cevap for n in degerler)
            atif_ok = atifta_var(cevap, degerler)
        else:
            dogru = None  # karşılaştırma ve nüans: elle bakılacak

    print(f"{t['id']:>3} {t['tur']:<14} aday:{isaret(bulundu)}  değer:{isaret(dogru)}  ana sayfa:{isaret(sayfa_ok)}  atıfta değer:{isaret(atif_ok)}")
    kayitlar.append({
        "id": t["id"], "tur": t["tur"], "soru": t["soru"], "beklenen": t["beklenen_cevap"],
        "cevap": cevap, "sayfa_secildi": bulundu, "deger_dogru": dogru,
        "kaynak_sayfa_dogru": sayfa_ok, "atifta_deger_var": atif_ok,
    })

sonuc = pd.DataFrame(kayitlar)
sonuc.to_csv(cikti, index=False)

sayi = sonuc[sonuc["tur"] == "sayı"]
yok = sonuc[sonuc["tur"] == "bulunamaz"]
aranan = sonuc[sonuc["tur"] != "bulunamaz"]
print(f"\n=== ÖZET ({dosya}) ===")
print(f"Sayı soruları, değer doğru:            {int(sayi['deger_dogru'].sum())}/{len(sayi)}")
print(f"Atıf yapılan sayfada değer var:        {int(sayi['atifta_deger_var'].sum())}/{len(sayi)}")
print(f"Doğru sayfa aday listesinde:           {int(aranan['sayfa_secildi'].sum())}/{len(aranan)}")
print(f"Ana kaynak sayfa belirtildi:           {int(aranan['kaynak_sayfa_dogru'].sum())}/{len(aranan)}")
print(f"'Bulamadım' denmesi gerekenler:        {int(yok['deger_dogru'].sum())}/{len(yok)}")
print(f"Toplam giriş token'ı: {toplam_giris}")

print("\n=== ELLE BAKILACAK ===")
for _, r in sonuc[~sonuc["tur"].isin(["sayı", "bulunamaz"])].iterrows():
    print(f"\n[{r['id']}] ({r['tur']}) Beklenen: {r['beklenen']}\nCevap: {r['cevap']}")
