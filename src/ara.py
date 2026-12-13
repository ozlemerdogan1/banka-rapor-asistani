import sys

import pandas as pd

def kucult(s):
    # Türkçe harfler için: I -> ı, İ -> i, sonra normal küçültme
    return s.replace("I", "ı").replace("İ", "i").lower()

argumanlar = sys.argv[1:]
yil = None
if argumanlar and argumanlar[0].isdigit() and len(argumanlar[0]) == 4:
    yil = int(argumanlar[0])
    argumanlar = argumanlar[1:]

kelime = kucult(" ".join(argumanlar))
df = pd.read_csv("data/sayfalar.csv")
df["metin"] = df["metin"].fillna("")
if yil:
    df = df[df["rapor_yili"] == yil]
df["kucuk"] = df["metin"].apply(kucult)

bulunan = df[df["kucuk"].str.contains(kelime, regex=False)]
print(len(bulunan), "sayfada bulundu")

for _, satir in bulunan.head(12).iterrows():
    i = satir["kucuk"].find(kelime)
    print(f"\n--- {satir['rapor_yili']} raporu, basılı sayfa {satir['basili_sayfa']} ({satir['taraf']}) ---")
    print(satir["metin"][max(0, i - 100): i + 200].replace("\n", " "))