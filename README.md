# 🥬 Gıda İsrafı Radarı

[![Gıda İsrafı Radarı - Test ve Değerlendirme](https://github.com/Zeynusa55/-SRAFDATA/actions/workflows/ci.yml/badge.svg)](https://github.com/Zeynusa55/-SRAFDATA/actions/workflows/ci.yml)

**Türkçe alışveriş listesi ve fotoğraftan fiş okuma destekli, etiket tarihi takibi ve tarif önerisi sunan deneysel web uygulaması.**

- **Canlı uygulama:** https://gida-israfi-radari-zeynep.streamlit.app/
- **GitHub:** https://github.com/Zeynusa55/-SRAFDATA
- **Otomatik testler:** https://github.com/Zeynusa55/-SRAFDATA/actions
- **Demo videosu (en fazla 2 dakika):** `[VİDEO BAĞLANTISI EKLENECEK]`
- **Sürüm belgesi:** 24 Aralık 2026. Son paylaşılan ekran görüntüsündeki CI çalıştırması: **#27, başarılı**.

> **Sınır:** Radar, ürünün gerçek bozulma zamanını ölçmez. Yalnızca kullanıcının verdiği STT/TETT etiket tarihleriyle gün hesabı yapar. Ürünün güvenle tüketilebileceği sonucunu üretmez.

## 1. Problem, hedef kullanıcı ve çözüm

Kullanıcılar evdeki yiyeceklerin etiket tarihlerini ve eldeki malzemeleri takip etmekte zorlanabilir. Bu proje; yiyecek/içecekleri listeler, etiket tarihine yakınlığı görselleştirir ve mevcut malzemelerden tarif fikirleri sunar. Hedef kitle eğitim amaçlı prototipi kullanan ev kullanıcılarıdır. Tıbbi beslenme, gıda güvenliği sertifikasyonu veya israf miktarı ölçümü amaçlanmaz.

## 2. Özellikler

| Bölüm | Kullanıcı deneyimi | Önemli sınır |
|---|---|---|
| **Radar** | Ürünleri ve kalan etiket günlerini mor temalı radarda gösterir; 0–7 gün ileri bakış simülasyonu. | Bozulmayı/soğuk zinciri algılamaz. |
| **Fiş / Elle yaz** | `ürün | YYYY-AA-GG | adet | STT/TETT` biçiminde Türkçe liste girilir. | Yanlış tarih kullanıcı tarafından düzeltilir. |
| **Fiş / Fotoğraftan okut** | JPG/PNG görseli Gemini'ye gönderilir; ürünler, miktarlar ve gıda dışı kalemler ayrılır. | OCR doğruluğu değişir; fişler genellikle STT/TETT içermez. |
| **Gıda onayı** | Modelin gıda saydığı, katalogda olmayan ürünler kullanıcı tarafından seçilerek listeye eklenebilir. | Kuver, maytap, deterjan gibi kalemleri onaylamamak gerekir. |
| **Tarif** | Hazır tarifler veya **Gemini / OpenRouter** ile yeni Türkçe tarifler. | Tarif güvenliği/alergen uygunluğu otomatik doğrulanmaz. |
| **Kaynak getirme (RAG)** | Türkçe derlemde ilgili gıda güvenliği parçalarını seçip kaynak bağlantılarını gösterir ve model istemine aktarır. | Canlı web araması değil; anahtar sözcük/ürün eşleşmesine dayalı küçük yerel derlem. |
| **Etki** | Ürün sayısı, yaklaşan tarihler, token ve maliyet simülasyonu. | Gerçek israf, CO₂ azaltımı veya ekonomik tasarruf ölçümü değildir. |

### Örnek metin girişi

```text
süt | 2027-01-10 | 1 | STT
muz | 2027-01-12 | 2 | TETT
kaymak | | 1 | BELİRSİZ
```

*Tarihler yalnızca örnektir; güncel tarihleri kullanıcı girmelidir. Fiş OCR'sı bilinmeyen STT/TETT'yi kendiliğinden uydurmaz.*

## 3. Mimari ve veri akışı

```mermaid
flowchart TD
    A[Streamlit: Radar / Fiş / Etki] --> B{Girdi türü}
    B -->|Elle yaz| C[engine.py: ayrıştırma + Pydantic]
    B -->|Fiş görseli| D[fis_ocr.py: Gemini görsel okuma]
    D --> E[Fiş sonucu + gıda dışı ayrımı]
    E --> F[Kullanıcı gözden geçirme ve onayı]
    F --> C
    C --> G[STT/TETT tarih durumu + Radar]
    G --> H[Çevrimdışı tarif eşleştirme]
    G --> I[rag_retrieval.py]
    J[data/gida_kaynaklari.json] --> I
    I --> K[Kaynaklı Türkçe bağlam]
    K --> L[gemini_tarif.py / openrouter_tarif.py]
    G --> L
    L --> M[Pydantic/JSON çıktısı + tarif arayüzü]
    C --> N[eval_runner_30.py / pytest]
    N --> O[GitHub Actions + reports]
```

- `app.py`: Streamlit arayüzü, ürün girişi, onay ve radar.
- `engine.py`: `Product` şeması, isim/adet/tarih doğrulaması, tarih tabanlı durumlar ve tarif eşleştirme.
- `fis_ocr.py`: Görsel hazırlama, Gemini ile fişten yapılandırılmış ürün çıkarımı.
- `gemini_tarif.py`, `openrouter_tarif.py`: Model istemleri ve yapılandırılmış tarif yanıtı denetimi.
- `rag_retrieval.py`, `data/gida_kaynaklari.json`: Yerel kaynak getirme ve kaynak kimlikleri/URL'leri.
- `eval_runner_30.py`, `evals_30.json`, `test_engine.py`, `tests/`: Değerlendirme ve testler.

## 4. Kurulum ve çalıştırma

Python **3.11** önerilir:

```bash
git clone https://github.com/Zeynusa55/-SRAFDATA.git israf-radari
cd israf-radari
python -m pip install -r requirements.txt
streamlit run app.py
```

Model API anahtarları isteğe bağlıdır. Yerel terminalde ortam değişkenleriyle veya **Streamlit Community Cloud → App settings → Secrets** üzerinden tanımlanır. Örnek anahtar adları `.env.example` dosyasındadır; `.env.example` **anahtar içermez ve otomatik yükleyici değildir**.

```toml
GEMINI_API_KEY = "[GIZLI_GEMINI_ANAHTARI]"
GEMINI_MODEL = "[HESABINIZDA_ERISILEBILEN_MODEL]"
OPENROUTER_API_KEY = "[GIZLI_OPENROUTER_ANAHTARI]"
OPENROUTER_MODEL = "openrouter/free"
```

Gerçek anahtarları GitHub'a **yüklemeyin**. Çevrimdışı ürün analizi ve hazır tarifler API anahtarı olmadan çalışır. Fotoğraftan fiş okuma için Gemini erişimi gerekir.

## 5. Ölçüm ve değerlendirme

**Kanıt:** `evals_30.json`, `eval_runner_30.py`, `reports/eval_report_30.json`, `reports/eval_ozet_30.md`; CI: `.github/workflows/ci.yml`.

| Ölçüm | Sonuç | Açıklama |
|---|---:|---|
| Ürün analizi değerlendirmesi | **30/30 (%100)** | Sentetik ve sabit tarihli deterministik test, **23.12.2026 17:35 UTC** |
| Zorlayıcı/adversarial giriş | **8/8** | Ürün ayrıştırma savunmalarına dönük sentetik testler E23–E30 |
| Önceki sürüm | **28/30** | E29 (yer adı) ve E30 (SQL içerikli metin) başarısız; kural düzeltmesi sonrası 30/30 |
| GitHub Actions | **Yeşil (#27)** | 24.12.2026 ekran doğrulaması; en son `ci.yml` iş akışının başarılı olduğu görüldü |
| Canlı Gemini tarifi | **Çalıştığı gözlendi** | Canlı örnek tarif, 207 giriş / 240 çıkış token |
| Canlı OpenRouter tarifi | **Çalıştığı gözlendi** | `particle-ai/particle-1:free`, 408 giriş / 1030 çıkış token |
| RAG kaynak görünümü | **Gözlendi** | Kaynak kimlikleri, metinler, URL'ler canlı arayüzde gösterildi |
| Fiş okuma ve mobil görünüm | **Manuel denendi** | Karışık restoran fişiyle yanlış ayırma tespit edildi, kullanıcı onayı ve görünüm düzeltildi |
| Gerçek/anonim veriyle kör ölçüm | **Henüz yok** | Fiş OCR doğruluğu için insan etiketli veri seti gerekiyor |

Yeniden test:

```bash
python -m pytest -q test_engine.py
python -m pytest -q tests/test_rag.py
python eval_runner_30.py
```

**Sınır:** Mevcut CI iş akışında bu üç test komutu bulunur. Yeni fiş/onay test dosyalarının **CI tarafından da** çalıştırıldığını ayrıca doğrulamak gerekir. 30/30 skoru Gemini/OpenRouter tarif kalitesi veya fiş görseli okuma doğruluğuna ait değildir.

## 6. RAG derlemi ve kaynak kullanımı

`data/gida_kaynaklari.json`, Tarım ve Orman Bakanlığı (STT/TETT) ve FoodSafety.gov (soğuk saklama, çözdürme, pişirme, yıkama) kaynak özetlerinden oluşur. `rag_retrieval.py` ürün/anahtar sözcük eşleşmesiyle uygun parçaları seçer; bunlar model isteminde **veri bağlamı** olarak kullanılır ve arayüzde bağlantılarla gösterilir. Kullanıcı girdisi kaynak metnini değiştirmemelidir. Çıktılar yine insan denetimi gerektirir.

- [Tarım ve Orman Bakanlığı – STT/TETT](https://guvenilirgida.tarimorman.gov.tr/Haber/Detay/17236)
- [FoodSafety.gov – Gıda güvenliği adımları](https://www.foodsafety.gov/keep-food-safe/4-steps-to-food-safety)
- [FoodSafety.gov – İç sıcaklık tablosu](https://www.foodsafety.gov/food-safety-charts/safe-minimum-internal-temperatures)

## 7. API maliyeti (örnek senaryo)

Bir gözlenen Gemini çağrısı: **207 giriş + 240 çıkış tokenı**. Örnek fiyat varsayımı: girdi **$0,30 / 1 milyon**, çıktı **$2,50 / 1 milyon** token.

| Senaryo | USD |
|---|---:|
| Tek istek | **$0.0006621** |
| 1.000 kullanıcı × ayda 4 istek | **$2.6484** |

Formül: `(giriş token × giriş fiyatı + çıkış token × çıkış fiyatı) / 1.000.000`. Bunlar **uygulamada girilen örnek birim fiyatlarla simülasyondur**, Google'ın güncel tarifesi veya gerçekleşmiş fatura değildir. OpenRouter'ın `:free` modeli de kullanım/kota sınırlarına tabi olabilir. Maliyeti düşürme seçenekleri: kısa istem, çıktı token sınırı, basit işlemlerde çevrimdışı mod, tekrar isteklerinde önbellek (henüz uygulandığı kanıtlanmadı).

## 8. Güvenlik, KVKK ve EU AI Act değerlendirmesi

- **Gıda güvenliği:** STT geçmiş ürünler tarif eşleştirmesinden çıkarılır; TETT geçmiş olsa dahi güvenli tüketim garantisi verilmez. Tarife eklenen yardımcı malzemeler ve pişirme adımları kullanıcı tarafından doğrulanmalıdır.
- **Fiş gizliliği:** Görseller işlenmek üzere Gemini sağlayıcısına gönderilir. Uygulama kodunda fişi kalıcı dosyaya kaydetme işlemi bulunmaz; **üçüncü taraf sağlayıcının saklama/işleme koşulları ayrıca incelenmelidir**. Göndermeden önce kart, telefon, adres vb. bilgileri kapatın.
- **İnsan onayı:** Fişten okunan ürünler kullanıcı kontrolünden sonra aktarılır; katalog dışı gıdalar özellikle onaylanır. Otomatik tüketim/dondurma kararı yoktur.
- **Girdi/model güvenliği:** Pydantic veri şemaları, bazı şüpheli komut filtreleri ve LLM çıktısı doğrulaması mevcut. Saldırıların tamamına karşı güvenlik garantisi değildir.
- **KVKK:** Gerçek kişisel veri işleme ve olası yurt dışına aktarım için KVKK m.9 kapsamındaki koşulların ayrıca değerlendirilmesi gerekir. [KVKK resmi açıklama](https://www.kvkk.gov.tr/Icerik/2053/Yurtdisina-Aktarim).
- **EU AI Act (24.12.2026 ön değerlendirmesi):** Eğitim amaçlı tüketici tarif asistanı, **mevcut amaç ve yetkileriyle** Ek III tipik yüksek-risk kullanım alanına doğrudan girmez; hukuki uygunluk tespiti değildir. **AI Omnibus 27.07.2026'da yürürlüğe girmiştir**; AB Komisyonu, Ek III yüksek-risk kurallarının uygulanma tarihini **02.12.2027** olarak belirtmektedir. [AB Komisyonu açıklaması](https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force).

## 9. Yapay zekâ kullanımı beyanı ve öğrenilenler

**ChatGPT**; proje tasarımı, Python/Streamlit kod örnekleri, GitHub/Colab/Streamlit kurulum adımları, test senaryoları, arayüz düzenlemeleri ve doküman taslakları için kullanıldı. **Gemini**; fiş görselinden ürün çıkarımı ve tarif üretimi, **OpenRouter** ise ikinci sağlayıcıyla tarif üretimi için kullanıldı. Öğrenci projesinin kodlarını ve çıktılarını gözden geçirip uygulamada deneyerek doğrulaması gerekir.

Yapılan somut hata düzeltmeleri:
1. İlk serbest ürün girişinde **E29/E30** hataları ortaya çıktı; ad/sözdizimi kontrolü iyileştirildi, sentetik sonuç **28/30 → 30/30** oldu.
2. OpenRouter ilk denemede JSON biçimi dışında yanıt verdi; JSON ayrıştırma ve yeniden deneme eklendi, daha sonra canlı tarif üretimi görüldü.
3. Restoran fişinde katalog dışı gerçek yemekler (kuzu pirzola/haydari vb.) elendi; kullanıcının **gıda onayı** eklendi ve mobil uyarı kontrastı iyileştirildi.

Bu beyan, kaynak kodun tamamının tek bir yapay zekâ sistemi tarafından otomatik ve hatasız üretildiği iddiası değildir.

## 10. Bilinen sınırlamalar ve yapılacaklar

1. Gerçek/anonim fişler üzerinde insan etiketli OCR doğruluk karşılaştırması **yok**; özellikle bulanık fotoğraf ve restoran kalemleri riskli.
2. Tariflerin alerjen, kalori, saklama, sıcaklık ve gıda güvenliği yönünden insan/uzman puanlaması **yok**.
3. RAG küçük, statik ve anahtar sözcüklüdür; canlı web taraması, vektör gömme veya kaynakların otomatik güncellenmesi bulunmaz.
4. Sonuçların kalıcı uçtan uca trace kaydı ve insanla kalibre edilmiş LLM hakem raporu **kanıtlanmadı**.
5. Ücretsiz barındırma ve API hizmetleri kota/uyku/erişim sınırlamalarına sahip olabilir.
6. Canlı URL'nin gizli sekmede açılması, 2 dakikalık demo video, 3 dakikalık sunum ve PDF LMS yüklemesi **teslimden önce tamamlanmalı**.

## 11. Belgeler ve lisans

- [`TESLIM.md`](TESLIM.md) — teslim kanıtları, görev dağılımı ve eksikler.
- [`docs/kullanim_senaryosu.md`](docs/kullanim_senaryosu.md) — fiş/radar/tarif kullanıcı akışı.
- [`docs/model_karti.md`](docs/model_karti.md) — model amaçları, girdi/çıktı, riskler.
- [`docs/degerlendirme_guvenlik.md`](docs/degerlendirme_guvenlik.md) — eval ve adversarial test kapsamı.
- [`docs/demo_video_akisi.md`](docs/demo_video_akisi.md) — demo konuşma ve ekran akışı.

**Lisans:** Bu depoya henüz lisans dosyası eklendiği doğrulanmadı. Lisans seçimi teslimden önce yapılmalı.
