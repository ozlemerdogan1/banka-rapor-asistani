import sys

import pandas as pd

yil = int(sys.argv[1])
sayfa = int(sys.argv[2])
df = pd.read_csv("data/sayfalar.csv")
secim = df[(df["rapor_yili"] == yil) & (df["basili_sayfa"] == sayfa)]
for _, satir in secim.iterrows():
    print(satir["metin"])