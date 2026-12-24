# Kullanım Senaryosu — Gıda İsrafı Radarı (24.12.2026)

## Amaç ve hedef kullanıcı

Ev/öğrenci mutfağında yiyecek ve içeceklerin etiket tarihlerini görmek, öncelikli değerlendirilecek ürünleri listelemek ve eldeki malzemelerden tarif fikirleri almak. Uygulama, **gerçek bozulmayı ölçmeyen** eğitim amaçlı bir prototiptir.

## Temel senaryo A — elle ürün listesi

1. Kullanıcı **Fiş → Elle yaz** menüsünden `ürün | YYYY-AA-GG | adet | STT/TETT` girer.
2. `engine.py`, Pydantic ile ad, tarih ve adet koşullarını denetler.
3. Kullanıcı **Listeyi radarda görmek için kaydet** butonuna basar.
4. **Radar** sekmesinde ürünler tarih yaklaşımı ve 0–7 gün kaydırıcısıyla görünür.
5. Hazır tarif veya Gemini/OpenRouter seçilir; üretilen tarifler görüntülenir.
6. RAG kaynaklarının kimlikleri, özetleri ve bağlantıları görünür. Kullanıcı güvenlik kararını kendisi verir.

## Temel senaryo B — fotoğraftan fiş okuma

1. **Fiş → Fotoğraftan fiş okut** seçilir, JPG/PNG yüklenir.
2. Kişisel bilgiler kapatılmış fiş, düğmeye basıldığında Gemini'ye gönderilir.
3. Gemini ürün adları/adetlerini ve gıda dışı/hizmet kalemlerini ayırmayı dener.
4. Katalogda olmayan fakat gıda olarak önerilen ürünler (ör. haydari, kuzu pirzola) kullanıcıya ayrıca sorulur; **seçilmeden eklenmez**.
5. Kullanıcı OCR sonucunu düzeltir; fişte yazmayan STT/TETT alanlarını bilinmeyen olarak bırakır.
6. **Kontrol ettim, listeye aktar** butonuyla aktarır; Radar'da kontrol eder.

## Kabul ölçütleri ve kanıtlar

| Ölçüt | Kanıt / son durum |
|---|---|
| Tarih türü ve tarih biçimi denetimi | `engine.py` + E01–E06 |
| Hazır tarif eşleştirme | E12–E15 |
| Gıda dışı/şüpheli metin kısıtları | E23–E30, 8/8 sentetik test |
| OCR ürünü ve gıda dışı ayrımı | `fis_ocr.py` + manuel restoran fişi testi; tam sayısal doğruluk ölçülmedi |
| Kullanıcı onayı | `app.py` içinde `approved_receipt_foods` oturum yönetimi |
| Kaynak getirme ve arayüz | `rag_retrieval.py` + `data/gida_kaynaklari.json` + `tests/test_rag.py` |
| İkinci sağlayıcı | Gemini ve OpenRouter canlı tarif ekranları görüldü |

## Hata ve geri dönüş

- Görsel bulanıksa veya API yoksa anlaşılır hata gösterilir; kullanıcı elle girebilir.
- Ürün tarihi yoksa **bozulma tahmini yapılmaz**; tarih alanı boş kalır.
- STT'si geçmiş ürünlerin tarif eşleştirmesi kural gereği engellenir, fakat gün hesabı gerçek gıda güvenliği garantisi değildir.
- LLM'in gıda dışı kalemi gıda sanması veya gerçek gıdayı elemesi mümkün; **insan kontrolü şarttır**.
- Harcanan token, örnek fiyatlardan hesaplanan maliyet ve model erişimi kullanıcıya açıklanır.

## Veri, mahremiyet ve insan denetimi

Fiş fotoğrafı üçüncü taraf Gemini API'sine gönderilir; istemeden önce kişisel alanlar kapatılmalıdır. Görüntünün kalıcı uygulama dosyasına kaydedilmediği kod düzeninde, sağlayıcının kendi veri işleme ilkeleri yine geçerlidir. Karar otomatik olarak 'ye/at/dondur' biçiminde verilmez; son onay kullanıcıdadır.
