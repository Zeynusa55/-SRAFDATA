# Model Kartı — Gıda İsrafı Radarı (24.12.2026)

## 1. Sistem bileşenleri ve amaç

- **Gemini (Google):** Görsel fişten ürün/gıda dışı çıkarımı; tarif üretimi. Model, `GEMINI_MODEL` ile yapılandırılır.
- **OpenRouter (çoklu model yönlendiricisi):** İkinci sağlayıcıda tarif üretimi; `OPENROUTER_MODEL` ile yapılandırılır. Başarılı gözlenen örnek: `particle-ai/particle-1:free`.
- **Yerel ürün motoru:** `engine.py`, Pydantic `Product`, tarih sınıflandırması, katalog ve onaylı ürünler.
- **Kaynak getirme:** `rag_retrieval.py`, yerel Türkçe derlem `data/gida_kaynaklari.json`; anahtar sözcükle seçim.

Model yeniden eğitilmedi; sağlayıcı API'leri kullanıldı. Sistem, **gıda güvenliği uzmanı** veya **sıcaklık/bozulma algılayıcısı** değildir.

## 2. Girdi ve çıktı

| Aşama | Girdi | Çıktı |
|---|---|---|
| Ürün motoru | Türkçe ad, adet, STT/TETT | Tipli ürün, uyarı, gün hesabı |
| OCR | Kullanıcının seçtiği JPG/PNG fiş | JSON gıda ürünleri, adet, `excluded_nonfood` |
| Tarif modeli | Tarih kontrolünden geçmiş uygun malzemeler ve RAG bağlamı | JSON yapıda tarif adı, malzemeler ve adımlar |
| RAG | Mevcut ürünler, ilgili kaynak anahtar sözcükleri | Kaynak ID, başlık, URL ve kısa bilgi |

Pydantic/JSON doğrulama kullanılır. Temel mutfak yardımcı malzemeleri tarifte eklenebilir; her ürün için kullanıcı doğrulaması gerekir.

## 3. Kanıtlanan kullanım ve performans

- **30/30** sabit sentetik ürün işleme değerlendirmesi, **8/8** zorlayıcı girdi; 23.12.2026.
- Gemini ile iki Türkçe tarif örneği görüldü (**207 giriş / 240 çıkış token**).
- OpenRouter ile iki tarif örneği görüldü (**408 giriş / 1030 çıkış token**).
- Kaynak kartları, mobil/masaüstü fiş okuma ve son CI #27 yeşil görüntülendi.
- **Henüz yok:** 30 insan etiketli OCR örneği, kontrol grubu, gerçek fiş hassasiyet/duyarlılık metriği, alerjen/termometre bazlı kalite puanı, kalibre edilmiş LLM hakem.

Dolayısıyla **30/30 bir genel yapay zekâ doğruluk puanı değildir**.

## 4. Bilinen riskler ve sınırlar

1. Fişlerde yazan ürün adları kısaltmalı/flu olabilir; yanlış sınıflandırma yaşanabilir.
2. Katalog dışı yiyecek kullanıcı onayına ihtiyaç duyar; gıda dışı ürünler model tarafından yanlış sınıflandırılabilir.
3. Model uygunsuz tarif, yanlış pişirme veya alerjen riski içeren öneriler üretebilir.
4. STT/TETT ve fiili saklama koşulları farklıdır; `date.today()` ile yapılan gün hesabı güvenlik kararı değildir.
5. RAG küçük, **statik ve anahtar sözcük odaklı** derlemdir; çekilen kaynakların cümle-cümle doğruluğu garantilenmez.
6. Model çıktıları sağlayıcıya, kotalara, sürüme ve istek anındaki servis durumuna bağlıdır.
7. OCR görüntüsü Gemini'ye, tarif için malzeme/veri özeti seçilen sağlayıcıya gider; gizlilik/bölgesel aktarım riski bulunur.

## 5. Önlemler ve insan denetimi

- Fişteki kişisel alanlar kullanıcı tarafından kapatılır; seçme/onay işleminden sonra ürünler listeye aktarılır.
- Yapılandırılmış sonuçlar şema filtresinden geçirilir; belirsiz ürünler kullanıcıya açıkça gösterilir.
- Şüpheli metin, yasak karakter ve tarih/adet doğrulama kontrolleri uygulanır.
- **Nihai tüketim, saklama, dondurma ve alerjen kararı kullanıcıya aittir.**
- Fişin uygulama dosyasına kalıcı yazılmaması, model sağlayıcısının ayrı veri politikalarının bulunmadığı anlamına gelmez.

## 6. Yönetişim ve mevzuat ön notu

Bu, tüketiciye liste/tarif önerisi sunan eğitim prototipidir; mevcut tanımıyla EU AI Act Ek III'ün yüksek riskli karar sistemlerinden biri olarak tasarlanmamıştır. Uyum kararı değildir. AI Omnibus 27 Temmuz 2026'da yürürlüğe girmiştir; AB Komisyonu Ek III yüksek risk kuralları için 2 Aralık 2027 tarihini açıklamaktadır: https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force.

KVKK için veri minimizasyonu, kullanıcı bilgilendirmesi, sağlayıcıya aktarım ve madde 9 koşulları ayrıca incelenmelidir: https://www.kvkk.gov.tr/Icerik/2053/Yurtdisina-Aktarim.

## 7. Gelecek test planı

Gerçek/anonim fiş etiketleme; gıda/gıda dışı için precision–recall; iki sağlayıcıda aynı malzemelerde insan puanlaması; güvenlik/alerjen senaryoları; gecikme, token ve veri aktarım izleri; yeni model sürümlerinde tekrar test.
