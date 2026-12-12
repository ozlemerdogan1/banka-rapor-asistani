import glob
import re

import pandas as pd
import pdfplumber

satirlar = []
for dosya in sorted(glob.glob("data/QNB_*.pdf")):
    yil = int(re.search(r"QNB_(\d{4})", dosya).group(1))
    with pdfplumber.open(dosya) as pdf:
        for numara, sayfa in enumerate(pdf.pages, start=1):
            if sayfa.width > sayfa.height:
                # çift sayfa: ortadan ikiye böl
                orta = sayfa.width / 2
                parcalar = [
                    ("sol", sayfa.crop((0, 0, orta, sayfa.height))),
                    ("sag", sayfa.crop((orta, 0, sayfa.width, sayfa.height))),
                ]
            else:
                parcalar = [("tek", sayfa)]

            for taraf, parca in parcalar:
                metin = parca.extract_text() or ""
                if taraf == "tek":
                    basili = 1 if numara == 1 else 2 * len(pdf.pages) - 2
                else:
                    basili = 2 * numara - 2 + (1 if taraf == "sag" else 0)
                satirlar.append({
                    "rapor_yili": yil,
                    "pdf_sayfa": numara,
                    "taraf": taraf,
                    "basili_sayfa": basili,
                    "metin": metin,
                })
    print(dosya, "okundu")

df = pd.DataFrame(satirlar)
df.to_csv("data/sayfalar.csv", index=False)
print(df.shape)
print("Basılı sayfa numarası bulunamayan parça sayısı:", df["basili_sayfa"].isna().sum())
print(df.groupby(["rapor_yili", "taraf"]).size())