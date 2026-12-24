"""Fiş okuma için ağsız testler; API anahtarı gerektirmez."""
import io
import json
import sys
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fis_ocr import FisSonucu, fisten_urunleri_oku, goruntu_hazirla, json_oku, listeye_cevir


def photo_bytes():
    f = io.BytesIO()
    img = Image.new("RGB", (500, 850), "white")
    img.save(f, "PNG")
    return f.getvalue()


def test_goruntu_jpg_sonuc():
    output = goruntu_hazirla(photo_bytes())
    assert output.startswith(b"\xff\xd8")
    assert len(output) < 100_000


def test_hatalı_resim_reddedilir():
    with pytest.raises(ValueError):
        goruntu_hazirla(b"rastgele veri")


def test_fazla_buyuk_dosya_reddedilir():
    with pytest.raises(ValueError):
        goruntu_hazirla(b"x" * (8 * 1024 * 1024 + 1))


def test_json_code_fence():
    result = json_oku('```json\n{"items": [{"name": "süt", "quantity": 2}]}\n```')
    assert result.items[0].quantity == 2


def test_invalid_json_rejected():
    with pytest.raises(ValueError):
        json_oku("Bu fişte süt var")


def test_tarih_asla_uretilmez():
    result = FisSonucu.model_validate({"items": [{"name": "kaymak", "quantity": 1}]})
    text, missing = listeye_cevir(result)
    assert text == "kaymak | | 1 | BELİRSİZ"
    assert missing == []


def test_unknown_food_is_not_accepted():
    result = FisSonucu.model_validate({"items": [{"name": "istanbul", "quantity": 1}]})
    text, missing = listeye_cevir(result)
    assert not text
    assert missing == ["istanbul"]


def test_html_ve_injection_reddedilir():
    with pytest.raises(ValueError):
        FisSonucu.model_validate({"items": [{"name": "süt <script>", "quantity": 1}]})


def test_goruntu_istegi_mock(monkeypatch):
    sent = {}

    class FakeResponse:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self):
            return json.dumps({"candidates": [{"content": {"parts": [{"text": '{"items":[{"name":"süt","quantity":2}]}' }]}}]}).encode()

    def fake_urlopen(req, timeout=0):
        sent["payload"] = json.loads(req.data)
        sent["model_url"] = req.full_url
        return FakeResponse()

    monkeypatch.setattr('fis_ocr.request.urlopen', fake_urlopen)
    result = fisten_urunleri_oku(photo_bytes(), api_key="fake", model="gemini-test")
    assert result.items[0].name == "süt"
    assert len(sent["payload"]["contents"][0]["parts"]) == 2
    assert "gemini-test" in sent["model_url"]
