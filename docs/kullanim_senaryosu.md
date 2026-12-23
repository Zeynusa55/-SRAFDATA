# Kullanım Senaryosu - Gıda İsrafı Radarı

## 1. Hedef kullanıcı ve ihtiyaç

Küçük ev, öğrenci evi veya aile mutfağında alışveriş yapan kişi; dolaptaki gıda ürünlerinin etiket tarihlerini düzenli takip etmekte zorlanabilir. Ürünlerin öncelik sırasını görmeyi ve evdeki malzemeleri değerlendiren basit tarifler almayı ister.

## 2. Amaç ve sistem sınırı

Bu uygulama **ürünün ne zaman bozulacağını hesaplamaz**; kullanıcının yazdığı STT/TETT tarihine göre kaç gün kaldığını hesaplar. Ürün fiziksel güvenliğini, soğuk zincir durumunu veya bozulma belirtilerini değerlendirmez. Karar kullanıcıya aittir.

## 3. Girdiler

- Türkçe metin: `ürün | YYYY-AA-GG | adet | STT/TETT`.
- İsteğe bağlı ürün miktarı ve tarih türü.
- Radar için 0-7 gün ileri bakış kaydırıcısı.
- Tarif için çevrimdışı veya Gemini seçimi.
- API maliyet hesabı için birim token fiyatları kullanıcı tarafından girilir.

## 4. Örnek akış

1. Kullanıcı **Fiş** sayfasına girer ve elindeki ürünleri satır satır yazar.
2. Sistem `engine.py` ile ad, miktar ve tarih biçimini kontrol eder. Tanınmayan/şüpheli satırlarda uyarı oluşturur.
3. **Radar** alanı kalan gün sayısını ve ürün önceliklerini gösterir.
4. Tarihi geçmiş STT ürünleri tarif için seçilmez. STT/TETT farkları kullanıcının kararına yardımcı olacak uyarılarla açıklanır.
5. **Gemini** seçilirse güvenlik/tarih filtresinden geçen malzeme adları tarif üretmek üzere sağlayıcıya gönderilir.
6. Gemini çıktısı `gemini_tarif.py` içinde Pydantic şeması ve malzeme listesi filtresinden geçirilir.
7. **Etki** alanında liste sayıları ve örnek token maliyeti görülür. Bu alan gerçek gıda/CO₂ tasarrufu iddiası taşımaz.

## 5. Kabul senaryoları

| Senaryo | Beklenen davranış | Otomatik değerlendirme |
|---|---|---|
| STT yarın | Yakın tarih uyarısı | E02 |
| STT geçmiş | Tarihi geçmiş; hazır tariften çıkar | E05 / E18 |
| TETT geçmiş | Kalite tarihi geçti; güvenlik otomatik onaylanmaz | E06 |
| Yeni tanımlı gıda | Katalogda varsa kabul edilir | E07-E09 |
| Malzeme eşleşmesi | Hazır tarif eşleşir | E12-E15 |
| Gıda olmayan yer adı | Reddedilir/atlanır | E29 |
| SQL ifadeli ürün adı | Reddedilir/atlanır | E30 |
| Model üretimi | Geçerli JSON ve listeyle sınırlı malzeme | Ayrı insan/LLM eval **henüz yok** |

## 6. Başarısızlık ve geri dönüş

- Tanınmayan ürün: Uyarı gösterilir; kullanıcı adını düzeltebilir.
- Tarih/adet yanlış: Satır atlanabilir; düzeltme kullanıcıdan istenir.
- Gemini anahtarı, model veya kota yok: Hata mesajı gösterilir; çevrimdışı tarifler kullanılabilir.
- Sağlık/gıda güvenliği şüphesi: Tüketmeme ve güvenilir kaynağa başvurma uyarısı verilir.

## 7. Veri kaynakları ve etik

Test vakaları **sentetik** oluşturulmuştur. FoodSafety.gov kaynaklarına ürün anahtar sözcükleriyle bağlantı verilir; **tam RAG veya kaynak doğrulamalı yanıt sistemi değildir**. Gerçek fiş görseli OCR ile işlenmez. Gerçek fiş kullanılıyorsa kişisel bilgi alanları çıkarılmalı; KVKK, saklama ve sağlayıcı aktarımı açıkça ele alınmalıdır.

## 8. İnsan onayı ve risk

Uygulama "yemek güvenlidir" kararı vermez. Kullanıcı ambalaj, saklama koşulları, koku, görünüm ve güvenilir gıda güvenliği kaynaklarını değerlendirir. Şüphede tüketmemek tercih edilir. Tarih filtreleri gerçek güvenliği garanti etmez.

## 9. Geliştirme planı

Gerçek/anonim kullanıcı verisi, tutarlı insan etiketleri, kaynak getirme (RAG veya araç kullanımı), ürün kapsamı, Gemini tariflerinin insan değerlendirmesi, ayrıntılı izleme ve kullanıcı testleri ile genişletilecektir.
