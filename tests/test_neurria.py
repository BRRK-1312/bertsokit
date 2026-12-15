import json
from pathlib import Path

import pytest

from bertsokit import neurria

F = json.loads((Path(__file__).parents[1] / "fixtures" / "neurria.json").read_text("utf-8"))


@pytest.mark.parametrize("kasua", F["kasuak"], ids=lambda k: k.get("_oharra", "ondo"))
def test_kasuak(kasua):
    d = neurria(kasua["bertsoa"], kasua["izena"])
    assert d.ondo == kasua["ondo"], d.akatsak
    if "kostua" in kasua:
        assert d.kostua == kasua["kostua"]
    if "akatsak" in kasua:
        assert d.akatsak == kasua["akatsak"]
    if "oharrak" in kasua:
        assert d.oharrak == kasua["oharrak"]
    if "akats_kopurua" in kasua:
        assert d.akats_kopurua == kasua["akats_kopurua"]


@pytest.mark.parametrize("izena", ["kopla handia", "hamarreko txikia", "6 puntuko handia", "Zortziko Handia", "Sei puntuko handia",
                                   "Hamaseiko berdina", "Zazpi puntuko berdina", "Lauko handia"])
def test_izenak(izena):
    neurria("", izena)  # ez du salbuespenik altxatzen


def test_izen_ezezaguna():
    with pytest.raises(ValueError):
        neurria("", "bederatzi puntukoa")


def test_lerro_kopurua():
    assert "8 lerro behar dira, 2 daude" in neurria("a\nb", "zortziko txikia").akatsak


def test_etena_abisua():
    from bertsokit.neurria import _etena_dago
    assert _etena_dago("Hamaika aldiz egoten zine", 5, 5)
    assert not _etena_dago("gaur goizean etxetik irten naiz", 5, 5)


def test_etena_ez_da_akatsa():
    bertsoa = "gaur goizean etxetik irten naiz\nbidean ez dut inor ikusi"
    d = neurria(bertsoa, "kopla handia")
    assert "1. lerroa: ez dago etenik 5/5 (hitz baten erdian)" in d.oharrak
    assert not any("etenik" in a for a in d.akatsak)
