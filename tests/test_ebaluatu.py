import json
from pathlib import Path

import pytest

from bertsokit import ebaluatu, sailkatu

F = json.loads((Path(__file__).parents[1] / "fixtures" / "ebaluatu.json").read_text("utf-8"))


def _berdin(a, b):
    if isinstance(b, float) and a is not None:
        return a == pytest.approx(b, abs=1e-9)
    return a == b


@pytest.mark.parametrize("kasua", F["kasuak"], ids=lambda k: k["_oharra"])
def test_ebaluatu(kasua):
    e = ebaluatu(kasua["bertsoa"], kasua["izena"])
    espero = kasua["espero"]
    for gakoa in ("ondo", "puntuazioa", "neurria", "errima", "naturaltasuna", "aberastasuna", "etena",
                  "poto_kopurua", "kostua"):
        assert _berdin(getattr(e, gakoa), espero[gakoa]), gakoa
    assert e.saria == pytest.approx(espero["puntuazioa"] / 100)
    assert len(e.lerroak) == len(espero["lerroak"])
    for l, el in zip(e.lerroak, espero["lerroak"]):
        for gakoa, balioa in el.items():
            assert _berdin(getattr(l, gakoa), balioa), gakoa


@pytest.mark.parametrize("kasua", F["sailkatu"]["kasuak"], ids=lambda k: json.dumps(k["aukerak"]))
def test_sailkatu(kasua):
    s = F["sailkatu"]
    emaitza = sailkatu(s["hautagaiak"], s["izena"], **kasua["aukerak"])
    assert [h.indizea for h in emaitza] == kasua["ordena"]
    assert all(h.testua == s["hautagaiak"][h.indizea] for h in emaitza)


def test_poto_faktorea():
    ona = F["kasuak"][0]
    potoa = F["kasuak"][2]
    oinarria = ebaluatu(potoa["bertsoa"], potoa["izena"])
    assert oinarria.poto_kopurua == 1
    # potoaren puntuazioa = (potorik gabeko oinarria) × 0,7
    assert oinarria.puntuazioa < ebaluatu(ona["bertsoa"], ona["izena"]).puntuazioa
