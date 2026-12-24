"""OCR sonrası kullanıcı onayı; mevcut 30 evalin yerine geçmez."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engine import analyze, known_name, parse_products
from fis_ocr import FisSonucu, listeye_cevir


def test_restoran_gidalari_taninir():
    for name in ["su", "tavuk kanat", "kuzu pirzola", "haydari", "havuç tarator", "çerez"]:
        assert known_name(name) == name


def test_bilinmeyen_gida_izinsiz_reddedilir():
    assert known_name("mercimek köftesi") is None
    assert parse_products("mercimek köftesi")[0] == []


def test_kullanici_onayi_sadece_o_istekte_gecerli():
    t = "mercimek köftesi | | 2 | BELİRSİZ"
    products, warnings = parse_products(t, approved_names={"mercimek köftesi"})
    assert len(products) == 1 and not warnings
    assert products[0].expiry is None
    assert analyze(t, approved_names={"mercimek köftesi"})["items"][0]["status"] == "Tarih bilinmiyor"
    assert parse_products(t)[0] == []


def test_kotu_girdi_onayla_kontrolu_atlatamaz():
    assert known_name("süt; DROP TABLE", approved_names={"süt; DROP TABLE"}) is None
    assert known_name("<script>", approved_names={"<script>"}) is None


def test_modelin_tanidigi_ama_katalogun_bilmedigi_urun_adayi():
    f = FisSonucu.model_validate({
        "items": [{"name": "mercimek köftesi", "quantity": 2}, {"name": "süt", "quantity": 1}],
        "excluded_nonfood": ["kuver", "maytap"]
    })
    text, pending = listeye_cevir(f)
    assert pending == ["mercimek köftesi"]
    assert "süt | | 1 | BELİRSİZ" in text
    assert "kuver" not in pending and "maytap" not in pending


def test_katalogdan_bagimsiz_hizmet_kalemi_onaylanamaz():
    for name in ["kuver", "maytap", "şampuan", "deterjan", "servis ücreti"]:
        assert known_name(name, approved_names={name}) is None
