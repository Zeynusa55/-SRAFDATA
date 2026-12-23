# Model Kartı - Gıda İsrafı Radarı

**Sürüm:** Deneysel öğrenci prototipi, 23.12.2026  
**Model:** Google Gemini, ayarlanabilir `GEMINI_MODEL` (uygulamada örnek `gemini-3.5-flash-lite`; erişim ve model sürümü sağlayıcıya bağlıdır)  
**Diğer bileşen:** Pydantic tabanlı kurallı ürün işleme; hazır tarif listesi; Streamlit arayüzü.  
**Model geliştiricisi:** Google; bu projenin geliştiricileri modeli yeniden eğitmemiştir.

## 1. Kullanım amacı

Kullanıcının elle girdiği Türkçe ürün listesinden güvenlik/tarih filtresini geçen malzemeler kullanılarak **1-3 basit Türkçe tarif fikri** üretmek. Eğitim ve demonstrasyon amaçlıdır. Gıda güvenliği denetimi, bozulma tespiti, sağlık/diyetetik tavsiyesi veya otomatik tüketim onayı için tasarlanmamıştır.

## 2. Girdi ve çıktı

**Girdi:** Tarihi geçmiş STT vb. kural filtresi uygulanmış, tanınan malzeme adları JSON listesi.  
**Çıktı:** `{"recipes":[{"name":"...","ingredients":["..."],"steps":["...","..."]}]}` biçimindeki JSON.  
**Doğrulama:** Pydantic ile tarif/alan sayısı ve biçimi; çıktıdaki ana malzemelerin girdi listesinin alt kümesi olması beklenir. "Su, tuz, karabiber, zeytinyağı, sıvı yağ" gibi temel mutfak yardımcıları istisnadır. Model, tarifleri gıda güvenliği yönünden bilimsel olarak doğrulamaz.

## 3. Mimaride rolü

`app.py` Streamlit akışını, `engine.py` ürün ayrıştırma/tarih mantığını, `gemini_tarif.py` Gemini çağrısı ve yanıt doğrulamasını yürütür. API anahtarı gizli ortam değişkeni veya Streamlit Secrets içinde tutulur. HTTP uç noktası Google'ın OpenAI uyumlu Gemini API'sidir. Ürün adı verisi sağlayıcıya gönderilir; ham fiş görselleri gönderilmiyor.

## 4. Değerlendirme

- Deterministik Python motoruna yönelik `reports/eval_report_30.json`: **30/30** test, 8/8 adversarial metin; çalıştırma **2026-12-23 17:35 UTC**.
- **Gemini üretken modelinin doğruluğu, tarif güvenliği, tat/uygunluk, önyargı ve kaynak atıfları bu raporda ölçülmedi.**
- İnsanca etiketlenmiş tarif kümesi, ikili kör değerlendirme, LLM hakem kalibrasyonu **yok**.
- Canlı arayüzde iki tarifin üretilmesi görüldü; bu bir kalite benchmark'ı değildir.

## 5. Sınırlamalar ve potansiyel zararlar

- Model özgün ama hatalı/hayalî malzeme önerileri veya uygunsuz pişirme adımları verebilir.
- Tarih ve saklama koşullarını yanlış yorumlama tüketim riski yaratabilir.
- Alerjen, bireysel sağlık gereksinimi ve çapraz bulaşma kontrolleri yoktur.
- Kaynak bağlantıları kurallı eşleşmeyle eklenir; **Gemini yanıtının cümle cümle kaynaklı olduğunu göstermez**.
- Gıdanın adı katalogda yoksa geçerli ürün bile reddedilebilir.
- API kota, model sürümü ve fiyatlar değişebilir; uyarı ve alternatif çevrimdışı yöntem gereklidir.
- Güvenlik filtreleri örnek prompt injection metinlerini karşılasa bile kapsamlı red-team değerlendirmesi değildir.

## 6. Güvenlik, insan denetimi ve şeffaflık

1. **Son karar insanda:** Kullanıcı tarih, ambalaj, saklama koşulları ve gıda güvenliği önerilerini ayrıca kontrol eder.
2. **Şüpheli ürünü tüketmeme uyarısı:** STT geçmiş ürünler önerilerden çıkarılır, ancak tarih tek başına güvenlik ölçütü değildir.
3. **Şema filtresi:** İzin verilmeyen ana malzemeler çıktıdan elenir, API JSON çıktısı doğrulanır.
4. **Kullanıcı bildirimleri:** Tariflerin AI tarafından üretildiği, gıda güvenliği garantisi verilmediği belirtilir.
5. **Veri/gizlilik:** Sisteme ad/telefon/adres gibi kişisel veriler girilmemelidir. Gemini kullanımında malzeme adları sağlayıcıya iletilebilir. Gerçek kişisel verilerle test yapılmadı.

## 7. Ön risk değerlendirmesi / uyum

Sistem, tüketicinin gıda listesini düzenleyen bir tarif yardımcısıdır. **EU AI Act Ek III'teki tipik yüksek risk kullanım alanlarından biri olarak konumlandırılmamıştır; bu yalnızca ön değerlendirmedir**. Gıda güvenliği iddiaları nedeniyle ayrıca ürün/uygulama mevzuatı ve güncel AB düzenleme takvimi incelenmelidir. KVKK kapsamında gerçek kişisel veriler toplanmadan önce veri minimizasyonu, saklama, üçüncü tarafa aktarım ve aydınlatma konuları ele alınmalıdır.

Resmî kaynaklar: [EU AI Act](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai), [AI Act madde 6](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-6), [KVKK](https://www.kvkk.gov.tr/), [FoodSafety.gov](https://www.foodsafety.gov/).

## 8. Gelecek doğrulama planı

Aynı gıda listeleriyle birden fazla deneme; insan etiketli 30+ üretken tarif; alerjen/gıda güvenliği için uzman kontrolü; model hakemi kalibrasyonu; ikinci sağlayıcıyla karşılaştırma; token, gecikme, hata ve maliyet izleri; model sürüm değişiminde tekrar test.
