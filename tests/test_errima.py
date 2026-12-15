import json
from pathlib import Path

import pytest

from bertsokit import aberastasuna, errimak, errimatzen_dute

F = json.loads((Path(__file__).parents[1] / "fixtures" / "errima.json").read_text("utf-8"))


@pytest.mark.parametrize("taldea", F["errimatzen_dute"], ids=lambda t: "/".join(t))
def test_errimatzen_dute(taldea):
    assert errimak(taldea).ondo


@pytest.mark.parametrize("bikotea", F["ez_dute_errimatzen"], ids=lambda t: "/".join(t))
def test_ez_dute_errimatzen(bikotea):
    assert not errimatzen_dute(*bikotea)


@pytest.mark.parametrize("kasua", F["potoak"], ids=lambda k: "/".join(k["lerroak"]))
def test_potoak(kasua):
    assert errimak(kasua["lerroak"]).potoak == [tuple(b) for b in kasua["bikoteak"]]


def test_okerrak_seinalatzen_ditu():
    emaitza = errimak(["lege", "hobe", "sua", "pare"])
    assert not emaitza.ondo and emaitza.okerrak == [2]


@pytest.mark.parametrize("a,b,balioa", F["aberastasuna"], ids=lambda x: str(x))
def test_aberastasuna(a, b, balioa):
    assert aberastasuna(a, b) == balioa


@pytest.mark.parametrize("kasua", F["gatazkak"], ids=lambda k: "/".join(k["lerroak"]))
def test_gatazkak(kasua):
    e = errimak(kasua["lerroak"])
    assert e.ondo == kasua["ondo"]
    assert e.gatazkak == [tuple(b) for b in kasua["gatazkak"]]


def test_fixtureak_nfd_mantentzen_du():
    # Editoreek NFC-ra bihur dezakete; orduan proba hau ez litzateke ezer egiaztatzen ari
    import unicodedata
    assert any(unicodedata.normalize("NFC", l) != l for k in F["potoak"] for l in k["lerroak"])


@pytest.mark.parametrize("kasua", F["aberastasun_doitua"], ids=lambda k: f"{k['a']}/{k['b']}")
def test_aberastasun_doitua(kasua):
    from dataclasses import asdict
    from bertsokit import aberastasun_doitua
    assert asdict(aberastasun_doitua(kasua["a"], kasua["b"])) == kasua["espero"]


@pytest.mark.parametrize("kasua", F["kalitatea"], ids=lambda k: "/".join(k["lerroak"]))
def test_kalitate_abisuak(kasua):
    e = errimak(kasua["lerroak"])
    assert [list(x) for x in e.barne_errepikapenak] == kasua["barne_errepikapenak"]
    assert [[a, k] for a, k in e.atzizki_errepikapenak] == kasua["atzizki_errepikapenak"]
