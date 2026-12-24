# Demo video metni ve ekran akışı — en fazla 2 dakika

**Çekim hedefi:** 90–110 saniye. Gerçek kişisel veri veya API anahtarı ekranda görünmesin. Video YouTube *Unlisted* veya Drive görüntüleme bağlantısıyla paylaşılabilir.

| Süre | Ekran | Konuşma taslağı |
|---|---|---|
| **0–15 sn** | Başlık / Radar | “Projemin adı Gıda İsrafı Radarı. Amaç, yiyeceklerin etiket tarihlerini takip etmeyi ve eldeki malzemeleri değerlendirmeyi kolaylaştırmak.” |
| **15–35 sn** | Fiş sekmesi, *Elle yaz* | “Ürün adını, adedini ve varsa STT/TETT bilgisini Türkçe olarak giriyoruz. Sistem tarihleri kontrol ediyor ve kullanıcıya uyarı veriyor.” |
| **35–55 sn** | Fotoğraftan fiş okut, test fişi | “Fiş fotoğrafını Gemini ile okuyabiliyoruz. Gıda dışı kalemler ayrılıyor; katalogda bulunmayan yiyecekler kullanıcı onayından sonra ekleniyor. Fişte olmayan son tüketim tarihleri tahmin edilmiyor.” |
| **55–75 sn** | Radar + tarif | “Radar etiket tarihine kalan süreyi gösteriyor. Gemini veya OpenRouter ile yeni tarif önerileri alınabiliyor.” |
| **75–90 sn** | RAG kaynakları | “Sistem, Türkçe kaynak derleminden ilgili gıda güvenliği notlarını getirip bağlantılarını gösteriyor.” |
| **90–105 sn** | GitHub Actions + Etki maliyeti | “30 sentetik değerlendirme vakasının 30'u, 8 zorlayıcı girdinin 8'i geçti. CI yeşil. Etki bölümünde token üzerinden örnek maliyet hesaplıyoruz.” |
| **105–115 sn** | Son görünüm | “Bu bir bozulma sensörü değil. Gerçek fiş doğruluğu ve gıda güvenliği için insan onayı gerekiyor.” |

**Kayıt öncesi:** Gerçek bir fiş kullanıyorsanız kişisel/kart alanlarını kapatın. Gizli sekmeden uygulamayı kontrol edin. Görev çubuğunda kişisel bildirimler görünmesin. Video linkini `README.md` ve `TESLIM.md` içindeki yer tutuculara ekleyin.

## 3 dakikalık sunum için 5 slayt akışı

1. **Problem ve hedef kullanıcı (30 sn)** — Etiket tarihleri ve gıda israfı sorunu.
2. **Çözüm ve demo (55 sn)** — Fiş fotoğrafı/elle liste, kullanıcı onayı, radar.
3. **Teknoloji ve mimari (40 sn)** — Streamlit, Gemini, OpenRouter, Pydantic, yerel RAG.
4. **Değerlendirme ve maliyet (35 sn)** — 28/30'dan 30/30'a; 8/8 zorlayıcı; CI yeşil; maliyet senaryosu.
5. **Güvenlik, sınırlamalar, kapanış (20 sn)** — Gerçek bozulmayı ölçmez; görsel OCR ve tarif kalitesi ayrıca test edilmeli.
