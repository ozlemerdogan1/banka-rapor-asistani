import math
import re
import sys
from collections import Counter

import anthropic
import pandas as pd
from dotenv import load_dotenv

MODEL = "claude-haiku-5-5"
SAYFA_SAYISI = 12

load_dotenv()
client = anthropic.Anthropic()


def kucult(s):
    # Türkçe harfler için: I -> ı, İ -> i, sonra normal küçültme
    return s.replace("I", "ı").replace("İ", "i").lower()


def kok_listesi(metin):
    # Her kelimenin ilk 5 harfi (Türkçe ekleri yok saymak için), sırası korunur
    kelimeler = re.findall(r"[a-zçğıöşüâîû]{4,}", kucult(metin))
    return [k[:5] for k in kelimeler]


df = pd.read_csv("data/sayfalar.csv")
df["metin"] = df["metin"].fillna("")
df["liste"] = df["metin"].apply(kok_listesi)
df["sayac"] = df["liste"].apply(Counter)  # hangi kök kaç kez geçiyor
df["ikili"] = df["liste"].apply(lambda l: set(zip(l, l[1:])))  # yan yana kelime çiftleri

N = len(df)
kac_sayfada = Counter()
for sayac in df["sayac"]:
    kac_sayfada.update(sayac.keys())


def aday_sayfalar(soru, ekstra=""):
    soru_listesi = kok_listesi(soru + " " + ekstra)
    soru_kokleri = set(soru_listesi)
    soru_ikilileri = set(zip(soru_listesi, soru_listesi[1:]))
    # Soruda tek bir rapor yılı geçiyorsa sadece o raporda ara
    yillar = {int(y) for y in re.findall(r"20\d\d", soru)} & {2024, 2025}
    havuz = df[df["rapor_yili"].isin(yillar)] if len(yillar) == 1 else df
    puanlar = []
    for sayac, ikili in zip(havuz["sayac"], havuz["ikili"]):
        puan = 0.0
        for k in soru_kokleri:
            if k in sayac:
                # nadir kelime daha değerli; çok geçmesi puanı artırır ama doyar
                puan += math.log(N / kac_sayfada[k]) * sayac[k] / (sayac[k] + 1.5)
        # sorudaki yan yana kelimeler sayfada da yan yanaysa bonus
        puan += 3.0 * len(soru_ikilileri & ikili)
        puanlar.append(puan)
    return havuz.assign(puan=puanlar).sort_values("puan", ascending=False).head(SAYFA_SAYISI)

SISTEM = """Sen QNB Bank'ın 2024 ve 2025 Entegre Faaliyet Raporlarına dayanarak soru yanıtlayan bir asistansın.
Kurallar:
1. Sadece sana verilen sayfalardaki bilgiyi kullan.
2. Cevabın sonuna kaynağı "(2025 raporu, s.444)" biçiminde yaz. Sayfa numarası, köşeli parantezdeki basılı sayfa numarası olsun.
3. Rakamları sayfada yazıldığı gibi ver ve birimi belirt (bin TL, % gibi).
4. Konsolide (Grup) ile konsolide olmayan (Banka, solo) rakamlar farklıdır. Hangisini verdiğini yaz. Soru belirtmediyse ikisini de ver.
5. Cevap verilen sayfalarda yoksa sadece "Bulamadım." de, tahmin etme, uydurma.
6. Kısa cevap ver."""


def baslik_ifadeleri(soru):
    # Claude'a sor: cevap raporda hangi tablo satırı veya başlıkta geçer? (arama için ek ifadeler)
    istek = (
        "Bir bankanın Entegre Faaliyet Raporu'nda şu soru soruluyor. "
        "Cevabın bulunacağı finansal tablo satırlarını veya bölüm başlıklarını, raporda geçtiği biçimde, "
        "en fazla 4 kısa ifade olarak yaz, her satıra bir ifade. "
        "Örnekler: 'I. MEVDUAT', 'XVI. ÖZKAYNAKLAR', 'III. NET FAİZ GELİRİ/GİDERİ', 'KAR VEYA ZARAR TABLOSU'. "
        "Başka açıklama yazma.\n\nSoru: " + soru
    )
    try:
        cevap = client.messages.create(model=MODEL, max_tokens=2000, messages=[{"role": "user", "content": istek}])
        return "".join(p.text for p in cevap.content if p.type == "text")
    except Exception:
        return ""


def sor(soru):
    ifadeler = baslik_ifadeleri(soru)
    adaylar = aday_sayfalar(soru, ifadeler)
    baglam = ""
    for _, r in adaylar.iterrows():
        baglam += f"\n\n[{r['rapor_yili']} raporu, basılı sayfa {r['basili_sayfa']}]\n{r['metin'][:6000]}"
    cevap = client.messages.create(
        model=MODEL,
        max_tokens=3000,
        system=SISTEM,
        messages=[{"role": "user", "content": f"Sayfalar:{baglam}\n\nSoru: {soru}"}],
    )
    metin = "".join(p.text for p in cevap.content if p.type == "text")
    return metin, adaylar, cevap.usage


if __name__ == "__main__":
    soru = " ".join(sys.argv[1:])
    metin, adaylar, kullanim = sor(soru)
    print(metin)
    print("\nBakılan sayfalar:", [(int(a), int(b)) for a, b in zip(adaylar["rapor_yili"], adaylar["basili_sayfa"])])
    print("Token:", kullanim.input_tokens, "giriş,", kullanim.output_tokens, "çıkış")