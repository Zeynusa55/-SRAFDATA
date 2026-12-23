# 🥬 Gıda İsrafı Radarı

[![GitHub Actions](https://github.com/Zeynusa55/-SRAFDATA/actions/workflows/ci.yml/badge.svg)](https://github.com/Zeynusa55/-SRAFDATA/actions/workflows/ci.yml)

**Türkçe alışveriş listesi ve gıda etiketi tarihi takip uygulaması.** Kullanıcının yazdığı ürünleri ve STT/TETT tarihlerini işleyerek yakın tarihli ürünleri radar üzerinde öne çıkarır; hazır tarif eşleştirme veya Google Gemini ile yeni tarif önerisi sağlar. Bu uygulama **gerçek bozulmayı ölçmez** ve gıda tüketiminin güvenli olduğunu garanti etmez.

- **Canlı demo (kullanıcı tarafından açıldığı görüldü):** https://gida-israfi-radari-zeynep.streamlit.app/
- **Kod deposu:** https://github.com/Zeynusa55/-SRAFDATA
- **Otomatik test:** https://github.com/Zeynusa55/-SRAFDATA/actions
- **Demo videosu:** [BAĞLANTI EKLENECEK; henüz doğrulanmadı]
- **Son doğrulanmış motor değerlendirmesi:** 23.12.2026, 17:35 UTC

## 1. Problem ve kullanım amacı

Evdeki ürünlerin etiket tarihlerini takip etmek zor olabilir. Kullanıcı, alışveriş listesini Türkçe metin olarak girer; uygulama kalan günleri hesaplar, öncelikli ürünleri listeler ve elindeki malzemelerle tarif bulmasına yardım eder. İhtiyaç duyulduğunda Gemini, hazır tarif listesinden bağımsız Türkçe tarif üretir. **Pişirme, dondurma ve tüketim kararı kullanıcıya aittir.**

## 2. Özellikler

- **Radar:** Etiket tarihine kalan güne göre konumlanan ve renkli uyarı veren ürünler. Radar, fiziksel bozulma sensörü değildir.
- **Fiş:** Fotoğraf OCR yerine **elle yazılmış fiş/alışveriş listesi metni** işlenir. Bilinen ürün isimleri sözlükle kontrol edilir.
- **Tarih ve miktar:** STT (son tüketim tarihi), TETT (tavsiye edilen tüketim tarihi), ürün miktarı ve boş tarih yönetimi.
- **Tarifler:** Çevrimdışı hazır tarifler; opsiyonel Gemini ile 1-3 yeni tarif. Gemini önerilerinde ana malzemeler kullanıcının tarih filtrelerinden geçmiş listesinden seçilir.
- **Etki:** Toplam ürün, 2 gün içinde etiket tarihi gelen ürün ve hazır tarif sayısı; token bazlı tahmini API maliyeti.
- **Hatalı girdi:** Bazı komut/saldırı kalıpları ve bilinmeyen ürün adları atlanır. Bunun kapsamlı güvenlik garantisi olmadığı unutulmamalıdır.

### Örnek giriş

```text
muz | 2026-12-25 | 2 | TETT
yoğurt | 2026-12-25 | 1 | STT
domates | 2026-12-29 | 3 | TETT
yumurta | 2026-12-29 | 6 | STT
```

Her satırın biçimi `ürün | YYYY-AA-GG | adet | STT/TETT` şeklindedir. Tarih verilmezse sonuç "Tarih bilinmiyor" olabilir. Test raporları sabit **23.12.2026** referans tarihini kullanır; canlı uygulama güncel takvim tarihini kullanır.

## 3. Mimari

```mermaid
flowchart TD
  A[Streamlit: Radar / Fiş / Etki] --> B[engine.py: ayrıştırma ve Pydantic doğrulaması]
  B --> C[Tarih ve ürün durumu]
  C --> D[Hazır tarif eşleştirmesi]
  C --> E[gemini_tarif.py: Gemini API]
  E --> F[Pydantic ile yanıt doğrulama ve malzeme filtresi]
  C --> G[Kaynak bağlantıları: anahtar kelime eşleştirme]
  A --> H[Token ve tahmini maliyet]
  B --> I[eval_runner_30.py]
  I --> J[GitHub Actions / reports]
```

Bu sürümde kaynak bağlantıları ürün anahtar kelimelerine göre gösterilir. **Tam RAG, vektör araması veya MCP sunucusu henüz uygulanmış değildir.** Gemini çağrısı, arama/güncel kaynak getirme aracı değil, tarif üretimidir.

## 4. Kurulum

Python 3.10+ ortamında:

```bash
git clone https://github.com/Zeynusa55/-SRAFDATA.git
cd -- -SRAFDATA
python -m pip install -r requirements.txt
streamlit run app.py
```

**Gemini kullanımı** için `GEMINI_API_KEY` ve hesabınızda erişilebilir bir `GEMINI_MODEL` gerekir. Anahtarı koda veya GitHub'a yazmayın. Streamlit Cloud: uygulama ayarlarında **Secrets** alanına örnekteki gibi ekleyin:

```toml
GEMINI_API_KEY = "YALNIZCA_GIZLI_ANAHTARINIZ"
GEMINI_MODEL = "gemini-3.5-flash-lite"
```

Model adının ve kotasının geçerliliği sağlayıcı tarafında kontrol edilmelidir. GitHub'a gerçek `.env`, token veya anahtar yüklenmez. Çevrimdışı tarifler API anahtarı olmadan çalışır.

## 5. Test / değerlendirme

**Kanıt dosyaları:** [`reports/eval_report_30.json`](reports/eval_report_30.json) ve [`reports/eval_ozet_30.md`](reports/eval_ozet_30.md).

| Ölçüm | Sonuç | Kapsam |
|---|---:|---|
| Değerlendirme | **30/30 (%100)** | Deterministik Python ürün analizi |
| Zorlayıcı / adversarial giriş | **8/8 (%100)** | E23-E30 sentetik saldırı metinleri |
| Başarısız değerlendirme | **0** | Bu sabit değerlendirme kümesinde |
| Tarih (UTC) | **2026-12-23 17:35:27** | Otomatik GitHub Actions çalıştırması |
| İnsan etiketli gerçek veri | **Yok** | Ayrı doğrulama gerektirir |
| Gemini tarif kalitesi değerlendirmesi | **Yok** | Otomatik rapor buna ilişkin iddia taşımaz |

Önceki denemede **28/30** sonucu alınmıştı: E29 gıda olmayan bir yer adı, E30 SQL içeren ürün adı. `engine.py` içindeki ürün adı denetimi sıkılaştırıldı, ardından **30/30** test sonucu elde edildi. Bu iyileşme test verisi üzerindedir; gerçek yaşam başarısı değildir.

Çalıştırma:

```bash
python -m pytest -q
python eval_runner_30.py
```

CI iş akışı: `.github/workflows/ci.yml`. GitHub'da yeşil tamamlanma ve `degerlendirme-raporlari` çıktısı görülmüştür. Raporların ayrı dosya olarak depoya eklenmesi için bu paketteki `reports/` klasörünü yükleyin. Ayrıntılar için [`docs/degerlendirme_guvenlik.md`](docs/degerlendirme_guvenlik.md).

## 6. Maliyet ve yönetilebilirlik

Uygulama son Gemini isteğinin giriş/çıkış tokenlarını gösterebilir. Bir gözlemlenen örnek: **207 giriş + 240 çıkış tokenı**. Bir milyon token başına **varsayımsal** giriş **$0,30**, çıkış **$2,50** girilirse:

| Senaryo | USD (yaklaşık) |
|---|---:|
| Tek istek | $0.0006621 |
| 1.000 kullanıcı x ayda 4 istek | $2.6484 |

Bu sayılar **örnek birim fiyatlarla senaryo hesabıdır**; resmi güncel Gemini fiyatı, fatura veya ücretsiz kota kanıtı değildir. Fiyatlar ayrıca resmi sağlayıcı sayfasından doğrulanmalıdır. Aylık örnekte her isteğin aynı token miktarını kullandığı varsayılır. Önbellek/model kademesi karşılaştırması ve gerçek maliyet gözlemi henüz yapılmadı.

## 7. Güvenlik ve yönetişim

- **Gıda güvenliği:** STT geçmiş ürünler tarif listesine alınmaz. TETT bir kalite tarihidir; görünür tarih ve saklama koşulları tek başına güvenlik onayı vermez.
- **İnsan kararı:** Kullanıcı tavsiyeyi okuyup etiket, ambalaj, soğuk zincir ve gerektiğinde uzman kaynakları doğrular. Model otomatik "güvenle tüket" kararı vermez.
- **Girdi güvenliği:** Pydantic ile tür/adet/tarih sınırları; sınırlı ürün kataloğu, bilinen şüpheli komut filtreleri ve Gemini çıktısında şema/malzeme kontrolleri.
- **Gizlilik/KVKK:** Değerlendirme verileri sentetiktir. Gerçek fişlerde ad, telefon, kart numarası, adres vb. olmamalıdır. Gemini seçeneğiyle uygun malzeme adları dış sağlayıcıya aktarılır; bu konuda kullanıcı bilgilendirilmelidir.
- **EU AI Act:** Eğitim amaçlı tüketici tarif yardımcısı, mevcut amaç bakımından Ek III yüksek risk kullanım alanına doğrudan benzememektedir; bu **ön değerlendirmedir, hukuki uygunluk teyidi değildir**. Üretken içerik ve kullanıcı etkileşimi şeffaf şekilde belirtilmiştir. Düzenleme/tarihler için güncel resmi metin kontrol edilmelidir.
- **İzleme:** Üretim ortamında kalıcı kullanıcı/LLM izleri ve gerçek red-team sonuçları ayrıca doğrulanmalıdır.

Kaynaklar: [EU AI Act (AB Komisyonu)](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai), [EU AI Act madde 6](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-6), [KVKK anonimleştirme](https://www.kvkk.gov.tr/Icerik/2038/kisisel-verilerin-silinmesi-yok-edilmesi-veya-anonim-hale-getirilmesi), [FoodSafety.gov](https://www.foodsafety.gov/).

Daha fazla bilgi: [`docs/model_karti.md`](docs/model_karti.md) ve [`docs/kullanim_senaryosu.md`](docs/kullanim_senaryosu.md).

## 8. AI kullanımı beyanı

Bu proje geliştirilirken **ChatGPT** ile Python/Streamlit örnekleri, GitHub/Colab/Streamlit dağıtım adımları, test senaryoları, rapor taslakları ve arayüz kodu hazırlanmıştır. **Google Gemini**, uygulamada kullanıcının malzemelerine dayalı yeni tarif üretmek için kullanılır.

**Somut hata ve düzeltme:** Ürün tanıma ilk sürümde yalnızca kayıtlı birkaç ürünü kabul ediyordu; serbest girişe geçildiğinde E29 (yer adı) ve E30 (SQL ifadeli girdi) yanlış kabul edilebildi. Adı tam eşleştiren kontrollü katalog ve şüpheli karakter kontrolü eklenerek deterministik değerlendirmede başarı **28/30'dan 30/30'a** çıktı. Ayrıca eski Gemini model tanımlaması için `NotFoundError` görülmüş, model ayarı güncellenerek canlı üretim denenmiştir.

Tüm kaynak kodun, kaynakların ve AI çıktılarının proje ekibi tarafından ayrıca gözden geçirilmesi ve savunulması gerekir. AI yardımı ve yapay zekâ üretimi **gizlenmemiştir**.

## 9. Mevcut sınırlar ve eksikler

1. Fiş **fotoğrafı OCR ile okunmuyor**; ürünler metin halinde giriliyor.
2. Tarih tahmini değil, **etiket tarihine göre gün hesabı** yapılıyor.
3. Sabit ürün kataloğu dışında kalan gıdalar kabul edilmeyebilir.
4. Kaynaklar anahtar kelimeyle bağlanıyor; **tam RAG/MCP gösterilmedi**.
5. Kodda OpenRouter için yardımcı istemci olsa da **ikinci sağlayıcının gerçek uçtan uca çalışması gösterilmedi**.
6. İnsan etiketli veri, gerçek fiş veri kümesi, Gemini hakem kalibrasyonu ve üretim izleme eksik.
7. Kişisel veri işleme bildirimi, güncel yasal uyum incelemesi ve lisans kararı tamamlanmalı.
8. Ücretsiz sunucu uyku/soğuk başlangıç davranışı sistematik ölçülmedi.
9. Demo video ve en fazla 6 sayfalık LMS PDF tesliminin son halini yüklemek gerekecek.

## 10. Belgeler ve lisans

- [`TESLIM.md`](TESLIM.md): Teslim kontrolü ve kanıt envanteri
- [`docs/kullanim_senaryosu.md`](docs/kullanim_senaryosu.md): Kullanıcı akışı ve kabul ölçütleri
- [`docs/model_karti.md`](docs/model_karti.md): Model kartı, önyargı/hata ve insan denetimi
- [`docs/degerlendirme_guvenlik.md`](docs/degerlendirme_guvenlik.md): Testlerin kapsamı ve sınırları

**Lisans:** Henüz seçilmedi. GitHub'da lisans dosyası eklenene kadar yeniden kullanım izni otomatik olarak verilmiş sayılmaz.
