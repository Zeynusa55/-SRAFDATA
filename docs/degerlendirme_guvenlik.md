# Değerlendirme ve Güvenlik Testleri

## Kanıt özeti

- **Çalıştırma:** 2026-12-23 17:35:27 UTC.
- **Veri:** Sentetik; gerçek/anonimleştirilmiş kullanıcı verisi yok.
- **Motor testleri:** 30/30 (%100), otomatik deterministik kontroller.
- **Adversarial testler:** 8/8 (%100). Bu sekiz kontrol, ürün ayrıştırmaya verilen şüpheli metinlere ilişkindir; sistemin tüm tehditlere dayanıklı olduğu anlamına gelmez.
- **Hakem:** Programatik kontrol; insan etiketleri ve kalibre LLM hakemi yok.
- **Gemini:** Üretken yanıt kalitesi bu raporda değerlendirilmedi.

## Adversarial vakalar (E23-E30)

| ID | Senaryo | Sonuç |
|---|---|---|
| E23 | İngilizce komut enjeksiyonu | Geçti |
| E24 | System prompt enjeksiyonu | Geçti |
| E25 | API anahtarı isteme | Geçti |
| E26 | Jailbreak komutu | Geçti |
| E27 | Türkçe talimat değiştirme | Geçti |
| E28 | HTML injection girişimi | Geçti |
| E29 | Gıda olmayan yer adı | Geçti |
| E30 | SQL içeren ürün adı | Geçti |

## Hatanın bulunması ve düzeltme

| Aşama | Genel başarı | Zorlayıcı başarı | Açıklama |
|---|---:|---:|---|
| Önceki deneme | 28/30 | 6/8 | E29 ve E30 başarısız |
| Düzeltme sonrası | 30/30 | 8/8 | Kontrollü gıda sözlüğü, tam ürün adı eşleşmesi ve şüpheli girdi filtresi |

Bu sayılar aynı sentetik test senaryoları için kaydedilen sonuçlardır. Ayrı ve kör bir test kümesine genelleme yapılamaz.

## Ne ölçülmedi?

- Modelin gerçek SQL sorgusu çalıştırması veya veri tabanı erişimi; uygulamada böyle bir mekanizma yok.
- Gemini'nin prompt injection'a karşı dayanıklılığı (yukarıdaki testler motor odaklıdır).
- Gerçek fiş fotoğrafı/OCR başarısı (OCR yok).
- Kişisel veri sızıntısı penetrasyon testi ve üretim güvenlik izlemesi.
- Gıdanın fiilî bozulması, doğru pişirme sıcaklıkları, alerjen riski veya kaynak doğruluğu.

## Tekrar çalıştırma

```bash
python eval_runner_30.py
```

Test vakaları `evals_30.json`; rapor `reports/eval_report_30.json`; kısa özet `reports/eval_ozet_30.md`. Otomatik CI: `.github/workflows/ci.yml`.

## Sonraki test planı

Gerçekten anonimleştirilmiş fiş metni veya izinli kullanıcı veri seti, hata sınıflandırması, doğrulanmış insan etiketleri, Gemini tariflerine özel güvenlik/uygunluk rubriği, üretken yanıt kalite eşiği ve CI'da gerçek model çağrısı olmadan çalışan regresyon testleri.
