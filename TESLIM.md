# Gıda İsrafı Radarı — Final Teslim Özeti

**Ders:** Bulut Bilişim ve Yapay Zekâ Teknolojileri (Güz 2026)  
**Öğrenci / ekip:** `[AD SOYAD — ÖĞRENCİ NO — VARSA EKİP ÜYELERİ]`  
**Belge sürümü:** 24 Aralık 2026  
**GitHub:** https://github.com/Zeynusa55/-SRAFDATA  
**Canlı uygulama:** https://gida-israfi-radari-zeynep.streamlit.app/  
**GitHub Actions:** https://github.com/Zeynusa55/-SRAFDATA/actions  
**Demo video (≤2 dk):** `[URL EKLENECEK]`  
**Sunum (3 dk):** `[DOSYA/LİNK EKLENECEK]`

## 1. Problem, hedef ve çözüm

Kullanıcı alışveriş listesini elle girebilir veya fiş fotoğrafını Gemini ile okutabilir. Sistem gıda/içecekleri ayırır, tanınmayan ürünler için **kullanıcı onayı** ister, yazılan STT/TETT tarihlerini görsel radar üzerinde takip eder, Gemini ve OpenRouter üzerinden tarif önerir ve ilgili Türkçe kaynak parçalarını RAG ile getirir. **Fiziksel bozulma ve güvenle tüketim kararı vermez.**

## 2. Zorunlu bileşenler: kanıt listesi

| Gereksinim | Kanıt dosyası / bağlantısı | Durum / sınır |
|---|---|---|
| Türkçe arayüz ve çalışan demo | `app.py` + canlı Streamlit URL | **Canlı kullanıldı**, gizli sekme kontrolü son teslim öncesi tekrar yapılmalı |
| Tipli, doğrulanmış çıktı | `engine.py` (`Product` Pydantic), `fis_ocr.py`, model tarif şemaları | Ad, adet, tarih türü ve model yanıtı kontrolleri |
| Fotoğraftan fiş OCR | `fis_ocr.py`, `app.py`, `tests/test_fis_ocr.py` | Gemini ile manuel denendi; belirsiz gıdada insan onayı |
| Türkçe derlemden RAG | `rag_retrieval.py`, `data/gida_kaynaklari.json`, `tests/test_rag.py` | Kaynak kimliği/URL ile **statik anahtar-sözcük getirme**; canlı web değil |
| En az iki model sağlayıcı | `gemini_tarif.py`, `openrouter_tarif.py` | Her iki sağlayıcının canlı tarif çıktısı görüntülendi |
| Değerlendirme seti | `evals_30.json`, `eval_runner_30.py`, `reports/eval_report_30.json` | **30/30 sentetik motor testi**, 23.12.2026, Gemini/OCR doğruluğu değil |
| Adversarial/red-team | `docs/degerlendirme_guvenlik.md`, `evals_30.json` | **8/8 sentetik giriş kontrolü**; geniş çaplı penetrasyon testi değil |
| Otomatik test ve CI | `.github/workflows/ci.yml`, Actions | **Son görüntülenen çalıştırma #27 yeşil**, 24.12.2026 |
| Maliyet hesabı | `app.py` → Etki bölümü + `README.md` bölüm 7 | Giriş/çıkış tokenları, **varsayımsal** birim fiyatlarla senaryo |
| İnsan denetimi ve güvenlik | `app.py`, `engine.py`, `docs/model_karti.md` | Fiş onayı, STT/TETT uyarısı; gerçek saklama güvenliği doğrulanmaz |
| Yapay zekâ kullanım beyanı | `README.md` bölüm 9 | ChatGPT, Gemini ve OpenRouter rolleri açıkça belirtildi |
| Çalıştırma yönergesi | `README.md`, `.env.example`, `requirements.txt` | Anahtarlar repo dışında tutulur |

## 3. Değerlendirme yöntemi ve doğrulanmış sonuçlar

- **Tarih:** 23.12.2026 17:35 UTC (deterministik 30-vaka raporu).
- **Küme:** 30 sentetik ürün analiz vakası, 8'i zorlayıcı (E23–E30).
- **Sonuç:** 30/30 (%100); zorlayıcı 8/8. **İlk sonuç 28/30 idi:** E29 gıda olmayan yer adını, E30 SQL benzeri ürün adını kabul ediyordu. Ürün doğrulama kontrolü iyileştirilerek aynı test kümesi tekrar çalıştırıldı.
- **Hakem:** Programatik beklenen değer karşılaştırması; insan etiketli gerçek/anonim veri ya da kalibre LLM hakem **yok**.
- **Ek canlı kanıt:** Gemini tarif çıktısı; OpenRouter (`particle-ai/particle-1:free`) tarif çıktısı; kaynak listesi; bilgisayar ve telefonda OCR/gıda onayı. Bu ekranlar **nicel doğruluk ölçümü değildir**.
- **İzlenebilirlik:** CI çıktıları ve `reports/` dosyaları; tam ve kalıcı model trace servisi **yok**.

## 4. Maliyet (örnek)

Gözlenen bir Gemini isteği: **207 giriş + 240 çıkış** token. Sadece hesap göstermek için varsayılan girdi/çıktı fiyatı sırasıyla **$0,30 ve $2,50 / 1 milyon token** alındı.

| Örnek kullanım | Hesaplanan tutar |
|---|---:|
| Bir istek | **$0.0006621** |
| 1.000 kullanıcı × ayda 4 istek | **$2.6484** |

Gerçek fatura veya sağlayıcı resmî fiyat iddiası değildir. OpenRouter ücretsiz yönlendirmesi kota/süreklilik garantisi vermez. Maliyet kaldıraçları: çevrimdışı yedek seçenek, kısa istem, çıktıyı sınırlama; önbellek uygulaması henüz doğrulanmadı.

## 5. Güvenlik, KVKK, EU AI Act ve sorumlu kullanım

Görüntüdeki kişisel bilgiler (kart, telefon vb.) gönderimden önce kapatılmalıdır. Gemini fiş fotoğrafını, Gemini/OpenRouter tarif için uygun malzeme adlarını dış sağlayıcıya işler. Kodda kalıcı görsel dosyası oluşturma adımı bulunmaması sağlayıcı tarafı saklama koşullarını ortadan kaldırmaz. Gerçek veriler için veri minimizasyonu, aydınlatma ve KVKK m.9 kapsamında yurt dışına aktarım değerlendirmesi gereklidir.

**EU AI Act ön sınıflaması (24.12.2026):** Ürün tüketim izni vermeyen, eğitim amaçlı genel tarif yardımcısı, mevcut kullanım amacıyla Ek III yüksek-risk kategorisi olarak tasarlanmamıştır; hukuki uyumluluk garantisi değildir. **AI Omnibus 27.07.2026'da yürürlüğe girdi; AB Komisyonu Ek III yüksek-risk kurallarını 02.12.2027 tarihinden itibaren uygulayacağını açıklıyor.** Kaynak: https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force. KVKK: https://www.kvkk.gov.tr/Icerik/2053/Yurtdisina-Aktarim.

## 6. Bilinen eksikler ve final öncesi kontrol

- [ ] 2 dakikayı aşmayan demo videosunu kaydet, bağlantısını `README.md` ve buraya koy.
- [ ] 3 dakikalık sunumu hazırla; problem → demo → değerlendirme → maliyet/risk akışını prova et.
- [ ] Gerçek/anonim fişler için **en az birkaç insan etiketli örnek** ile OCR gıda/gıda dışı ayırma doğruluğunu ayrıca ölç ve not et.
- [ ] Görselden ürün çıkarımına dair yanlış olumlu/olumsuz örnekleri kaydet; güvenlik/alerjen risklerini raporla.
- [ ] Yeni OCR/onay testlerinin CI iş akışında da çalıştığını doğrula (mevcut CI komutları `test_engine.py`, `tests/test_rag.py` ve 30 vakalık eval içeriyor).
- [ ] Canlı URL'yi gizli pencerede aç; çalışır durumda ekran görüntüsü kaydet.
- [ ] Video ve sunum linklerini, **öğrenci/ekip bilgilerini** ve katkı tablosunu tamamla.
- [ ] `.env.example` içinde gerçek anahtar bulunmadığını, depoda `.env`/Secrets sızıntısı olmadığını kontrol et.
- [ ] `TESLIM.md` belgesini **en fazla 6 sayfalık PDF** olarak LMS'e yükle; kesin gün ve saati sınıf kanalından kontrol et.

## 7. Ekip ve katkı tablosu

| Üye | Somut sorumluluk | Commit / kanıt |
|---|---|---|
| `[AD SOYAD, ÖĞRENCİ NO]` | `[Kod / ürün / test / sunum gibi gerçek katkılar]` | `[İlgili commit bağlantıları]` |
| `[VARSA ÜYE 2]` | `[Sorumluluk]` | `[Bağlantı]` |
| `[VARSA ÜYE 3]` | `[Sorumluluk]` | `[Bağlantı]` |

**Dürüstlük beyanı:** Otomatik 30/30 sonucu yalnızca ölçülen sentetik motor vakalarına aittir. Fiş okuma, model doğruluğu, gıda güvenliği ve veri koruma için gerçek saha değerlendirmesi tamamlanmadan %100 başarı iddia edilmemektedir.
