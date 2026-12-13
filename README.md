# banka-rapor-asistani

QNB'nin 2024 ve 2025 Entegre Faaliyet Raporları üzerinde çalışan bir soru-cevap asistanı. Cevaplar **basılı sayfa numarasıyla** gelir, rapordan bulunamayan soruya uydurma cevap yerine **"Bulamadım"** denir. Doğruluk, elle doğrulanmış sorularla **ölçülür**.

Bu proje bir ürün değil, bir öğrenme ve ölçüm çalışmasıdır. Amacı, bir yapay zeka asistanının bankacılık verisinde nerede doğru, nerede yanlış çalıştığını dürüstçe göstermektir.

## Neden bu proje?

Bankacılıkta yanlış bir rakam, cevap vermemekten daha kötüdür. Bu yüzden üç şeye odaklandım:

1. Her cevap kaynak sayfayı göstermeli (kontrol edilebilirlik).
2. Rapor cevabı vermiyorsa asistan bunu söylemeli (uydurmama).
3. Başarı, elle doğrulanmış bir test setiyle sayılmalı.

## Nasıl çalışıyor?

1. **PDF'ten metin çıkarma** (src/pdf_metin_cikar.py): Raporlar çift sayfa dizilimli, bir PDF sayfasında iki basılı sayfa var. Basılı sayfa numaralarını hesaplayıp her sayfayı ayrı kaydediyorum. Tüm çıktılar raporda basılı numarayla verilir.
2. **Sayfa seçimi** (src/asistan.py): Soruyla en çok eşleşen 12 sayfayı bulur.
   - Kelimeler, Türkçe ekleri atlamak için ilk 5 harfe indirilir.
   - Nadir kelimeler daha çok puan alır, kelime tekrarı sınırlı katkı yapar.
   - Sorudaki yan yana kelime çiftleri sayfada da yan yanaysa ek puan verilir.
   - Soruda tek bir yıl geçiyorsa yalnızca o yılın raporunda aranır.
   - Küçük bir Claude Haiku çağrısı, cevabın hangi tablo satırında veya başlıkta olabileceğini tahmin eder. Böylece az kelimeli tablo sayfaları da bulunur.
3. **Cevaplama**: Seçilen 12 sayfa Claude Haiku'ya verilir. Kurallar: sadece verilen sayfaları kullan, sayıları birimiyle yaz, solo (Banka) ile konsolide (Grup) farkını belirt, bulamazsan "Bulamadım" de, kaynağı "(2025 raporu, s.444)" biçiminde yaz.

## Test setleri ve sonuçlar

İki ayrı set var ve anlamları farklı.

- **Geliştirme seti** (tests/test_seti.csv, 22 soru): Sayfa seçimini ayarlarken kullandım. Sonucu iyimserdir.
- **Sınav seti** (tests/sinav_seti.csv, 13 soru): Başta ayarlamada kullanmadım. Ama ilk sonuçlardaki hatalara bakarak sayfa seçimini iyileştirdim, bu yüzden artık tamamen "hiç görülmemiş" sayılmaz.

Tüm beklenen değerler raporun kendisinden elle doğrulandı.

**Sayfa seçimi iyileştirmesinin etkisi:**

| | Önce | Sonra |
|---|---|---|
| Sınav seti: doğru sayfa aday listesinde | 6/11 | 9/11 |
| Geliştirme seti: doğru sayfa aday listesinde | 17/20 | 20/20 |

**Sonuçlar (iyileştirme sonrası, Claude Haiku):**

| | Geliştirme (22) | Sınav (13) |
|---|---|---|
| Sayı soruları doğru | 17/17 | 9/10 |
| Kaynak sayfada beklenen değer var | 17/17 | 9/10 |
| Beklenen sayfa aday listesinde | 20/20 | 9/11 |
| Beklenen sayfa cevapta atıf yapılmış | 19/20 | 8/11 |
| Olmayan bilgiye "Bulamadım" | 2/2 | 2/2 |

Karşılaştırma sorularını (3 adet) elle kontrol ettim, hepsi doğruydu. Sınav setindeki "nüans" sorusu (temettü henüz karara bağlanmamış) doğru yanıtlandı.

Örneklem küçüktür. Bu sayılar genel bir doğruluk iddiası değil, bu sorular üzerindeki ölçümdür.

## Hata analizi

- **Konsolide mevduat sorusu (gerçek hata):** Doğru değer 1.000.533.515 bin TL (s.445, ayrıca s.83'te "1.000,5 milyar TL"). İyileştirmeden sonra asistan bakiye tablosunu bulamadı ve "mevduata ödenen faiz" tablosundaki 240.072.654 bin TL'yi gündeme getirdi. Beklenen sayfa aday listesine girmedi. İlk çalıştırmada bu soru doğruydu, yani iyileştirme bir soruyu bozdu.
- **Net faiz geliri sorusu:** Önce yalnızca konsolide rakam (113.295.031) verilip solo rakam "yok" deniyordu. İyileştirmeyle ikisi de doğru geliyor (solo 101.102.549, s.280).
- **Doğru cevap, farklı sayfa:** Özkaynak ve çalışan sayısı sorularında değer doğru ama atıf, beklediğim sayfadan değil, aynı bilginin geçtiği başka sayfadan.
- **Otomatik kontrolün sınırı:** Değer kontrolü metin eşleştirmesidir. "1.000,5 milyar TL" gibi yuvarlanmış doğru cevapları kaçırır. Bu yüzden sınırdaki satırları elle gözden geçirdim.

## Sınırlamalar

- Raporun tabloları PDF'ten düz metne çevrilirken sütunlar karışabilir. Doğru sayfa bulunsa bile yanlış hücre okunabilir.
- Asistan aynı soruya her çalıştırmada biraz farklı cevap veya atıf verebilir.
- Raporun kendi içinde tutarsız yerleri var. Örneğin 2024 hisse başına kâr s.280 ve s.312'de 0,9815, s.453'te 1,0798 görünüyor. Net faiz geliri için de farklı tanımlar var (solo 101.102.549, swap maliyeti sonrası 54.579 milyon TL).
- Solo (Banka) ve konsolide (Grup) rakamlar farklıdır. Soru hangisini istediğini belirtmezse asistan ikisini de vermeye çalışır.
- Sadece iki rapor ve sınırlı sayıda soru var. Genel bir bankacılık asistanı kanıtı değildir.

## Kurulum ve çalıştırma

Raporların PDF'leri telif nedeniyle bu depoda yoktur. QNB'nin yatırımcı ilişkileri sayfasından indirip data/ klasörüne koymanız gerekir. Anthropic API anahtarı gerekir.

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    echo "ANTHROPIC_API_KEY=anahtariniz" > .env

    python src/asistan.py "2025 sonu konsolide sermaye yeterlilik oranı nedir?"
    python src/degerlendir.py tests/sinav_seti.csv

.env ve data/ Git'e eklenmez. Kullanılan model claude-haiku-5-5. 13 soruluk bir değerlendirme yaklaşık 0,04 dolar tutar.

## Sonraki adımlar

- Üçüncü, tamamen yeni bir soru seti ile gerçek genellemeyi ölçmek.
- Aday sayfa sayısını artırmanın ve daha büyük bir modelin etkisini karşılaştırmak.
- Otomatik kontrolü yuvarlanmış ve birimi çevrilmiş değerlere dayanıklı yapmak.

## Lisans

MIT
