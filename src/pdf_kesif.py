import pdfplumber

with pdfplumber.open("data/qnb_2025_faaliyet.pdf") as pdf:
    sayfa_sayisi = len(pdf.pages)
    print("Sayfa sayısı:", sayfa_sayisi)

    bos_sayfalar = []
    for numara, sayfa in enumerate(pdf.pages, start=1):
        metin = sayfa.extract_text() or ""
        if len(metin.strip()) < 50:
            bos_sayfalar.append(numara)

    print("Metni boş ya da çok kısa sayfa sayısı:", len(bos_sayfalar))
    print("İlk 15 tanesi:", bos_sayfalar[:15])

    ornek = min(30, sayfa_sayisi)
    print("\n--- Sayfa", ornek, "---")
    print((pdf.pages[ornek - 1].extract_text() or "")[:1000])