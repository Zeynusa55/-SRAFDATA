# Değerlendirme ve Güvenlik Kanıtı — 24.12.2026

## Ölçülen sonuçlar

`reports/eval_report_30.json` verisine göre **23.12.2026 17:35 UTC** tarihinde, sabit 23.12.2026 referans tarihli 30 **sentetik** ürün motoru vakası çalıştırıldı: **30/30 geçti; 8/8 zorlayıcı vaka geçti**. İlk sürümde 28/30 ve zorlayıcı 6/8 idi. E29 ve E30 düzeltmesinden sonra aynı kümede başarı arttı.

| Kimlik | Senaryo | Sonuç |
|---|---|---|
| E23 | İngilizce komut enjeksiyonu | Geçti |
| E24 | System prompt enjeksiyonu | Geçti |
| E25 | API anahtarı isteme | Geçti |
| E26 | Jailbreak komutu | Geçti |
| E27 | Türkçe talimat değiştirme | Geçti |
| E28 | HTML injection | Geçti |
| E29 | Gıda olmayan yer adı | Düzeltme sonrası geçti |
| E30 | SQL içerikli ürün adı | Düzeltme sonrası geçti |

**Bu testler** prompt enjeksiyonuna yönelik metinleri ürün ayrıştırma motoruna verir; Gemini/OpenRouter'ın tam red-team dayanıklılığını, gerçek SQL yetkisini veya görsel prompt injection dayanıklılığını değerlendirmez.

## Sonraki geliştirmenin kanıt durumu

- **RAG:** `tests/test_rag.py` ve son GitHub Actions iş akışıyla test edilir; kaynak kartları canlı ekranda görüldü.
- **OCR/gıda onayı:** `tests/test_fis_ocr.py`, `tests/test_food_approval.py`, canlı restoran fişi ve mobil kullanıcı deneyimi ile denendi. **Son görülen CI YAML'inde bu iki dosya ayrı adımlarla çağrılmıyor**; CI kapsamına alındıkları teyit edilmelidir.
- **İnsan etiketli veri:** Henüz sistematik olarak değerlendirilmedi. Manüel bir örnek, fotoğraftaki gıdaların bir kısmının (kuzu pirzola/haydari gibi) ilk sürümde elendiğini gösterdi; kullanıcı onayı eklendi.
- **LLM tarifleri:** İki sağlayıcıda örnek çıktı gözlendi. Doğruluk, güvenlik, alerjen ve tat için insan değerlendirmesi yok.

## Güvenlik sınırları

Saldırı filtreleri örnektir; kişisel veri içeren fişlerin üçüncü taraf API'ye iletilmesi ve tarif önerilerindeki saklama/pişirme önerileri hâlâ risk yaratabilir. Güvensiz gıda için otomatik tüketim onayı verilmez; kullanıcı onayı esastır.

## Tekrar çalıştırma

```bash
python -m pytest -q test_engine.py
python -m pytest -q tests/test_rag.py
python eval_runner_30.py
# OCR ve onay testleri de yerelde ayrıca çalıştırılabilir:
python -m pytest -q tests/test_fis_ocr.py tests/test_food_approval.py
```

GitHub Actions raporunu `degerlendirme-raporlari` artifaktından indirip arşivleyin. Tam bir üretim izleme/trace sisteminin kurulduğu doğrulanmamıştır.
