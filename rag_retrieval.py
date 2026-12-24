"""İsraf Radarı: yerel Türkçe bilgi derleminde anahtar sözcük tabanlı RAG retrieval.

Bu işleyiş anlık internet araması değildir. Kaynaklı, önceden seçilmiş kısa
bilgi parçalarını ürünlere göre seçer ve LLM isteğine bağlam olarak verir.
"""
import json
import re
from functools import lru_cache
from pathlib import Path

KAYNAK_DOSYASI = Path(__file__).resolve().parent / "data" / "gida_kaynaklari.json"


def _norm(value):
    """Türkçe büyük/küçük harf farklılıklarını normalize et."""
    return str(value).strip().casefold().replace("i\u0307", "i").replace("ı", "i")


def _tokens(value):
    return set(re.findall(r"[a-zçğıöşü]{2,}", _norm(value)))


@lru_cache(maxsize=1)
def yukle_kaynaklar():
    with KAYNAK_DOSYASI.open(encoding="utf-8") as f:
        kaynaklar = json.load(f)
    for kaynak in kaynaklar:
        if not all(kaynak.get(k) for k in ("id", "title", "url", "text")):
            raise ValueError("RAG derleminde eksik kaynak alanı var.")
        if not kaynak["url"].startswith("https://"):
            raise ValueError("Kaynak bağlantısı HTTPS olmalı.")
    return kaynaklar


def ilgili_kaynaklar(degerlendirmeler, soru="gıda saklama ve tarif güvenliği", limit=5):
    """Ürün listesine göre en ilgili kanıtları getir; hiçbir ürün güvende sayılmaz."""
    urunler = {
        _norm(r["product"].name)
        for r in degerlendirmeler
        if r.get("product") is not None
    }
    query = _tokens(soru) | set().union(*(_tokens(u) for u in urunler)) if urunler else _tokens(soru)
    puanli = []
    genel = []
    for kaynak in yukle_kaynaklar():
        product_match = urunler.intersection({_norm(p) for p in kaynak.get("products", [])})
        # Eşleşmeyen özel ürün kaynakları başka bir gıda için gösterilmez.
        if urunler and kaynak.get("products") and not product_match:
            continue
        keyword_overlap = query.intersection(_tokens(" ".join(kaynak.get("keywords", []))))
        metin_overlap = query.intersection(_tokens(kaynak["text"]))
        score = 12 * len(product_match) + 3 * len(keyword_overlap) + len(metin_overlap)
        if kaynak["id"] in ("TR-STT", "TR-TETT"):
            score += 5
        if score > 0:
            if kaynak["id"] in ("TR-STT", "TR-TETT"):
                genel.append((score, kaynak))
            else:
                puanli.append((score, kaynak))
    puanli.sort(key=lambda x: (-x[0], x[1]["id"]))
    genel.sort(key=lambda x: (-x[0], x[1]["id"]))
    sinir = max(1, min(limit, 9))
    # Tarih etiketleriyle ilgili genel iki kuralı uygun olduğunda koru.
    genel_kota = min(len(genel), 2, sinir)
    secilen = puanli[:sinir - genel_kota] + genel[:genel_kota]
    return [dict(item, score=score) for score, item in secilen]


def kaynak_baglamini_hazirla(degerlendirmeler):
    """Model için URL + alıntı kimlikleri, sadece kaynak verisi olarak."""
    belgeler = ilgili_kaynaklar(degerlendirmeler)
    if not belgeler:
        return "İlgili kaynak parçası bulunamadı. Gıda güvenliği varsayma."
    return "\n".join(
        f"[{k['id']}] {k['title']} | Kaynak: {k['url']}\nBilgi: {k['text']}"
        for k in belgeler
    )
