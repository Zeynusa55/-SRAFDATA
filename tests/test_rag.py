"""API anahtarı gerektirmeyen kaynak getirimi testleri."""
from datetime import date
from types import SimpleNamespace

from rag_retrieval import ilgili_kaynaklar, kaynak_baglamini_hazirla, yukle_kaynaklar


def item(ad, typ="STT"):
    return {"product": SimpleNamespace(name=ad, date_type=typ), "status": "Tarih var", "days": 2}


def test_tavuk_icin_pisirme_kaynagi():
    ids = [k["id"] for k in ilgili_kaynaklar([item("tavuk")], limit=9)]
    assert "US-CHICKEN" in ids


def test_yumurta_kaynagi():
    ids = [k["id"] for k in ilgili_kaynaklar([item("yumurta")], limit=9)]
    assert "US-EGGS" in ids


def test_cilek_icin_meyve_yikama():
    ids = [k["id"] for k in ilgili_kaynaklar([item("çilek")], limit=9)]
    assert "US-PRODUCE" in ids


def test_stt_ve_tett_aciklamalari():
    ids = [k["id"] for k in ilgili_kaynaklar([item("yoğurt")], limit=9)]
    assert {"TR-STT", "TR-TETT"}.issubset(ids)


def test_harici_baglanti_sadece_https():
    assert all(k["url"].startswith("https://") for k in yukle_kaynaklar())


def test_baglam_id_ve_url_gosteriyor():
    metin = kaynak_baglamini_hazirla([item("tavuk")])
    assert "https://" in metin
    assert "[US-CHICKEN]" in metin


def test_tarihi_gecmis_urun_kaynak_aramasini_engellemez():
    x = item("tavuk")
    x["status"] = "STT geçmiş"
    assert ilgili_kaynaklar([x])


def test_derlem_bos_degil():
    assert len(yukle_kaynaklar()) >= 5




def _provide_test_openai_if_missing(monkeypatch):
    """Yerel test ortamında OpenAI SDK yoksa yalnız mock API testleri için shim."""
    import sys
    import types
    try:
        import openai
        if hasattr(openai, "OpenAI") and hasattr(openai, "BadRequestError"):
            return
    except ImportError:
        pass
    fake = types.ModuleType("openai")
    fake.OpenAI = type("OpenAI", (), {})
    fake.BadRequestError = type("BadRequestError", (Exception,), {})
    fake.NotFoundError = type("NotFoundError", (Exception,), {})
    monkeypatch.setitem(sys.modules, "openai", fake)

def test_gemini_modeline_kaynak_ekleniyor(monkeypatch):
    import json
    _provide_test_openai_if_missing(monkeypatch)
    import gemini_tarif
    captured = {}

    class FakeCompletions:
        def create(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps({
                    "recipes": [{"name": "Tavuk çorbası", "ingredients": ["tavuk"],
                                 "steps": ["Tavuğu hazırla", "İyice pişir"]}]
                }, ensure_ascii=False)))],
                usage=SimpleNamespace(prompt_tokens=13, completion_tokens=24)
            )

    class FakeOpenAI:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(gemini_tarif, "OpenAI", FakeOpenAI)
    monkeypatch.setenv("GEMINI_API_KEY", "dummy-key-not-real")
    results, inp, out = gemini_tarif.yeni_tarif_uret([item("tavuk")])
    assert results and inp == 13 and out == 24
    assert "US-CHICKEN" in captured["messages"][1]["content"]


def test_openrouter_modeline_kaynak_ekleniyor(monkeypatch):
    import json
    _provide_test_openai_if_missing(monkeypatch)
    import openrouter_tarif
    captured = {}

    class FakeCompletions:
        def create(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                choices=[SimpleNamespace(
                    message=SimpleNamespace(content=json.dumps({"recipes": [
                        {"name": "Çilekli tatlı", "ingredients": ["çilek"],
                         "steps": ["Çileği yıka", "Servis et"]}
                    ]}, ensure_ascii=False)),
                    finish_reason="stop"
                )],
                model="test/free-model",
                usage=SimpleNamespace(prompt_tokens=12, completion_tokens=21)
            )

    class FakeOpenAI:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(openrouter_tarif, "OpenAI", FakeOpenAI)
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy-key-not-real")
    res, inp, out, model = openrouter_tarif.openrouter_tarif_uret([item("çilek")])
    assert res and inp == 12 and out == 21 and model == "test/free-model"
    assert "US-PRODUCE" in captured["messages"][1]["content"]
