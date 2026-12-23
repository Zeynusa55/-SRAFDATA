# Gıda İsrafı Radarı - Teslim Özeti

**Ders:** Bulut Bilişim ve Yapay Zekâ Teknolojileri, Güz 2026  
**Öğrenci / takım:** [AD SOYAD / ÖĞRENCİ NO / TAKIM ÜYELERİ EKLENECEK]  
**Belge tarihi:** 23.12.2026  
**GitHub deposu:** https://github.com/Zeynusa55/-SRAFDATA  
**Canlı demo:** https://gida-israfi-radari-zeynep.streamlit.app/ (giriş gerektirmeden gizli pencerede ayrıca doğrulanmalı)  
**Demo video:** [YÜKLENECEK, ≤ 2 dakika]  
**Sunum:** [HAZIRLANACAK, 3 dakika]

## 1. Problem ve çözüm

Gıdaların STT/TETT tarihini takip etmeyi kolaylaştıran Türkçe bir web uygulaması geliştirildi. Kullanıcı ürün, miktar ve tarihi metin olarak girer; uygulama kalan günleri hesaplayıp radar üzerinde gösterir. Hazır tarifler ve Google Gemini ile üretilen tarifler sunulur. **Gerçek bozulma veya gıda güvenliği ölçümü yapılmaz.**

## 2. Çalışan ürünün kanıtları

| Başlık | Durum ve kanıt |
|---|---|
| Herkese açık demo | Streamlit Cloud ekranında Radar / Fiş / Etki ve Gemini tarifleri açılmıştır; URL yukarıda |
| Yapılandırılmış çıktı | `engine.py` içinde Pydantic ürün/tarih/adet doğrulama; `gemini_tarif.py` içinde tarif JSON doğrulama |
| Türkçe veri işleme | `engine.py` metin ayrıştırma ve sınırlı Türkçe ürün kataloğu |
| RAG / MCP veya araç | Kaynak bağlantıları var; **tam RAG/MCP/araç koşulu henüz kanıtlanmış değildir** |
| Sağlayıcıdan bağımsızlık | `engine.py` içinde Gemini/OpenRouter yardımcı istemcisi var; **ikinci sağlayıcı canlı doğrulanmadı** |
| İzleme | Son Gemini isteğinin tokenları gösteriliyor; kalıcı trace/izleme servisi henüz kanıtlanmadı |
| Değerlendirme | `reports/eval_report_30.json`: 30/30 deterministik motor testi; 8/8 sentetik adversarial girdi |
| CI | `.github/workflows/ci.yml`; yeşil GitHub Actions, 23.12.2026, 43 sn; rapor eseri mevcut |
| Maliyet | `app.py` maliyet hesaplama; 207/240 tokenlı örnek ve elle girilen varsayımsal tarife |
| Güvenlik/yönetişim | `README.md`, `docs/model_karti.md`, `docs/kullanim_senaryosu.md` ve `docs/degerlendirme_guvenlik.md` |
| AI kullanım beyanı | `README.md` bölüm 8 |

## 3. Ölçüm ve yöntem

- **Rapor zamanı:** 2026-12-23T17:35:27+00:00.
- **Referans tarihi:** 2026-12-23 (deterministik tarih testleri için sabit).
- **Veri kaynağı:** Sentetik örnekler; gerçek/anonim kullanıcı fişi değil.
- **Test kümesi:** 30 vaka, 8'i adversarial; tümü geçti (%100).
- **Kontrol edilenler:** Ürün adları, tarih durumları, uyarılar, beklenen/yasak tarif ID'leri.
- **Hakem:** Kurallı otomatik kontrol; insan ile kalibre edilmiş LLM hakemi yok.
- **Gemini tarifi:** Otomatik 30-vaka skoruna dahil değil. Canlı arayüzde birkaç örnek tarif üretildiği görüldü.
- **İlk başarısızlık:** 28/30; E29 yanlış yer adı, E30 SQL ifadeli ürün adı. Kontrollü katalog/tam isim eşleşmesinden sonra 30/30.
- **CI raporu:** GitHub Actions artefaktı `degerlendirme-raporlari`.

## 4. Örnek maliyet

Örnek gözlenen token: **207 giriş + 240 çıkış**. **Varsayımsal** fiyat: giriş 0,30 USD/1M token, çıkış 2,50 USD/1M token.

- İstek maliyeti: **0,0006621 USD**.
- 1.000 kullanıcı x ayda 4 istek: **2,6484 USD**.
- Bu fiyatlar modelin resmi tarifesi olarak doğrulanmamıştır; ücret veya fatura beyanı değildir. Önbellek, model kademesi ve gerçek trafik etkisi ayrıca ölçülmelidir.

## 5. Güvenlik, insan denetimi, mevzuat

STT geçmiş ürünler öneri listesinden çıkarılır; TETT farklı değerlendirilir. Şüpheli ve tanınmayan girdiler için sınırlandırmalar vardır. Kullanıcıya gıda güvenliği garantisi verilmez; **nihai karar insanda** kalır. Veri seti sentetiktir; gerçek fişlerde kişisel verileri toplama/işleme konusu KVKK yönünden ayrıca değerlendirilmelidir. EU AI Act risk düzeyi açısından eğitim amaçlı tüketici kullanım senaryosu için ön değerlendirme yapılmış, hukuki uygunluk doğrulaması yapılmamıştır.

## 6. Eksikler ve tamamlanacak işler

- [ ] Gerçek/anonim kullanıcı verisiyle değerlendirme ve insan etiketleri, LLM hakem kalibrasyonu.
- [ ] Gemini çıktı kalitesi, gıda güvenliği ve halüsinasyonları için ayrı testler.
- [ ] RAG veya loglanan araç çağrısı/MCP ile kaynaklı yanıt kanıtı.
- [ ] İkinci sağlayıcıda uçtan uca çalışma kanıtı ve uygun `.env.example`.
- [ ] Gerçek iz/trace, daha kapsamlı red-team raporu, güncel EU AI Act / KVKK incelemesi.
- [ ] Demo videosu, lisans, somut ekip rol dağılımı, tarihli sunum.
- [ ] Gizli sekmeden canlı URL testi ve uyku/soğuk başlangıç ölçümü.
- [ ] Ders `week11/proje_teslim_sablonu.md` ile son başlık uyumu ve `week10/portfolyo_kontrol.py` ≥ 8/10 koşulunun doğrulanması.

## 7. İş bölümü ve katkı tablosu

| Sorumlu | Yapılan iş | Kanıt / commit |
|---|---|---|
| [KİŞİ 1] | [ÜRÜN, MODEL VEYA TEST] | [COMMIT LİNKİ] |
| [KİŞİ 2, VARSA] | [İŞ] | [COMMIT LİNKİ] |
| [KİŞİ 3, VARSA] | [İŞ] | [COMMIT LİNKİ] |

**Teslimden önce:** Bu köşeli alanları gerçek bilgilerle doldur; henüz yapılmamış işler tamamlanmış gibi gösterilmemelidir. PDF çıktısı LMS'e **en çok 6 sayfa** olarak yüklenir.
