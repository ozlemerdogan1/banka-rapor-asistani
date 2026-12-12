import sys

import pandas as pd

kelime = " ".join(sys.argv[1:]).lower()
df = pd.read_csv("data/sayfalar.csv")
df["metin"] = df["metin"].fillna("")

bulunan = df[df["metin"].str.lower().str.contains(kelime, regex=False)]
print(len(bulunan), "sayfada bulundu")

for _, satir in bulunan.head(6).iterrows():
    metin = satir["metin"]
    i = metin.lower().find(kelime)
    print(f"\n--- {satir['rapor_yili']} raporu, basılı sayfa {satir['basili_sayfa']} ({satir['taraf']}) ---")
    print(metin[max(0, i - 150): i + 250].replace("\n", " "))