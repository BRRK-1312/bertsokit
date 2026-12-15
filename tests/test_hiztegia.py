import json
import os
from dataclasses import asdict

import pytest

from bertsokit import Hiztegia, errimak_bilatu, oinak_sortu

F = json.load(open(os.path.join(os.path.dirname(__file__), "..", "fixtures", "hiztegia.json"), encoding="utf-8"))
H = Hiztegia.irakurri(F["hiztegia"])


def test_irakurri_eta_datuak():
    assert len(H) == len(F["hiztegia"]["sarrerak"])
    assert H.datuak() == F["hiztegia"]
    assert "Etxea" in H and "etxe" not in H and "jo ta" not in H


def test_kargatu(tmp_path):
    bidea = tmp_path / "h.json"
    bidea.write_text(json.dumps(F["hiztegia"], ensure_ascii=False), encoding="utf-8")
    assert Hiztegia.kargatu(str(bidea)).datuak() == F["hiztegia"]


def test_sortu():
    sarrera = [tuple(x) if isinstance(x, list) else x for x in F["sortu"]["sarrera"]]
    assert Hiztegia.sortu(sarrera).datuak()["sarrerak"] == F["sortu"]["espero"]


@pytest.mark.parametrize("kasua", F["errimak_bilatu"], ids=lambda k: f"{k['hitza']} {json.dumps(k['aukerak'])}")
def test_errimak_bilatu(kasua):
    assert [asdict(e) for e in errimak_bilatu(kasua["hitza"], H, **kasua["aukerak"])] == kasua["espero"]


@pytest.mark.parametrize("kasua", F["oinak_sortu"], ids=lambda k: f"{k['neurria']} {json.dumps(k['aukerak'])}")
def test_oinak_sortu(kasua):
    assert [asdict(m) for m in oinak_sortu(H, kasua["neurria"], **kasua["aukerak"])] == kasua["espero"]


@pytest.mark.parametrize("kasua", F["erroreak"], ids=lambda k: json.dumps(k["aukerak"]))
def test_erroreak(kasua):
    with pytest.raises(ValueError):
        oinak_sortu(H, kasua["neurria"], **kasua["aukerak"])


def test_oinak_sortu_zerrendarekin_eta_bermeak():
    # hitz-zerrenda soila (maiztasuna 0); multzo guztiak: bikote guztiek errimatzen dute, potorik ez
    from bertsokit import errimatzen_dute
    hitzak = [s["hitza"] for s in F["hiztegia"]["sarrerak"]]
    multzoak = oinak_sortu(hitzak, "zortziko txikia", top_k=20)
    assert multzoak and all(m.maiztasuna == 0 for m in multzoak)
    for m in multzoak:
        assert len(m.oinak) == 4 and len(set(m.oinak)) == 4
        assert all(errimatzen_dute(a, b) for i, a in enumerate(m.oinak) for b in m.oinak[i + 1:])
    gakoak = [(-m.aberastasuna, -m.aberastasun_min, m.kostua, -m.maiztasuna, m.oinak) for m in multzoak]
    assert gakoak == sorted(gakoak)


def test_bilaketa_zehatza():
    # adarkatu eta mugatu = indar gordina (konbinazio guztiak) sail txiki batean
    from itertools import combinations
    from bertsokit import aberastasuna, errimatzen_dute
    hitzak = ["hartu", "sartu", "lortu", "sortu", "gertu", "neurtu", "onartu", "elkartu", "apurtu", "lapurtu"]
    guztiak = []
    for c in combinations(sorted(hitzak), 4):
        if all(errimatzen_dute(a, b) for a, b in combinations(c, 2)):
            balioak = [aberastasuna(a, b) for a, b in combinations(c, 2)]
            guztiak.append((-sum(balioak) / 6, -min(balioak), 0, 0, list(c)))
    guztiak.sort()
    lortuak = [m.oinak for m in oinak_sortu(hitzak, "zortziko txikia", top_k=8)]
    assert lortuak == [g[4] for g in guztiak[:8]]
