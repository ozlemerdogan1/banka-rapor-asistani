import glob
import re

import pdfplumber

for dosya in sorted(glob.glob("data/*.pdf")):
    with pdfplumber.open(dosya) as pdf:
        ilk = " ".join((p.extract_text() or "") for p in pdf.pages[:5])
        yillar = re.findall(r"20(?:2[0-9])", ilk)
        print(dosya)
        print("  Sayfa sayısı:", len(pdf.pages))
        print("  İlk 5 sayfada geçen yıllar:", {y: yillar.count(y) for y in sorted(set(yillar))})
        print("  Kapak metni:", ilk[:200].replace("\n", " "))