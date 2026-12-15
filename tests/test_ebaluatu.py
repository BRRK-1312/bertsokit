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
                  "akats_kopurua", "poto_kopurua", "kostua"):
        assert _berdin(getattr(e, gakoa), espero[gakoa]), gakoa
    assert e.saria == pytest.approx(espero["puntuazioa"] / 100)
    assert len(e.lerroak) == len(espero["lerroak"])
    for l, el in zip(e.lerroak, espero["lerroak"]):
        for gakoa, balioa in el.items():
            assert _berdin(getattr(l, gakoa), balioa), gakoa


SAILKATU = [(s, k) for s in (F["sailkatu"], F["sailkatu_ondo"]) for k in s["kasuak"]]


@pytest.mark.parametrize("s,kasua", SAILKATU, ids=lambda x: json.dumps(x.get("aukerak")) if "aukerak" in x else "")
def test_sailkatu(s, kasua):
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


# Bermeak (berrikuslea 3): akats formala duen bertsoak ez du inoiz saria = 1 lortzen
_OINARRIA = "Goizean goiz jaiki naiz\nkafea dut hartu\nkalera irten eta\nlanera naiz sartu"
_ALDAERAK = [
    _OINARRIA,
    _OINARRIA + "\ngoizean goiz jaiki naiz",  # lerro bat soberan
    _OINARRIA.replace("kafea dut hartu", "kafea dut hartu-"),  # hitza puskatuta
    _OINARRIA.replace("kafea dut hartu", "kafea dut 2 hartu"),  # zenbakiak
    _OINARRIA.replace("Goizean goiz jaiki naiz", "gaur"),  # silabak
    _OINARRIA.replace("sartu", "hartu"),  # potoa
    "\n".join(_OINARRIA.splitlines()[:3]),  # lerro bat falta
]


@pytest.mark.parametrize("bertsoa", [k["bertsoa"] for k in F["kasuak"]] + _ALDAERAK)
def test_saria_bermea(bertsoa):
    izena = next((k["izena"] for k in F["kasuak"] if k["bertsoa"] == bertsoa), "kopla txikia")
    e = ebaluatu(bertsoa, izena)
    assert 0.0 <= e.saria <= 1.0
    assert e.ondo or e.saria < 1.0


def test_akats_faktorea():
    e = ebaluatu(_OINARRIA + "\ngoizean goiz jaiki naiz", "kopla txikia")
    assert e.akats_kopurua == 1
    oinarria = (30 * 80 + 30 * 100 + 20 * 100 + 15 * 100) / 95  # neurria = 4 / max(4, 5)
    assert e.puntuazioa == pytest.approx(oinarria * 0.85)


def test_aberastasuna_ordenarekiko_independentea():
    a = ebaluatu("Goizean goiz jaiki naiz\nkafea dut hartu\nkalera irten eta\nagur bat botatu\n"
                 "Bidean lagun batek\nlanera naiz sartu\neguna hasi da ta\npozez dut kantatu", "zortziko txikia")
    b = ebaluatu("Goizean goiz jaiki naiz\nkafea dut hartu\nkalera irten eta\nlanera naiz sartu\n"
                 "Bidean lagun batek\nagur bat botatu\neguna hasi da ta\npozez dut kantatu", "zortziko txikia")
    assert a.aberastasuna == pytest.approx(b.aberastasuna)
