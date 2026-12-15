import json
from pathlib import Path

import pytest

from bertsokit import silabak

KASUAK = json.loads((Path(__file__).parents[1] / "fixtures" / "silabak.json").read_text("utf-8"))


@pytest.mark.parametrize("kasua", KASUAK, ids=lambda k: f"{k['testua']!r}")
def test_fixtures(kasua):
    aukerak = {k: kasua[k] for k in ("h", "zorrotza") if k in kasua}
    n = silabak(kasua["testua"], **aukerak)
    assert n.naturala == kasua["naturala"]
    assert n.gutxienez == kasua["gutxienez"]
    for helburua, etiketak in kasua.get("lortu", {}).items():
        assert [l.etiketa for l in n.lortu(int(helburua)).batuak] == etiketak


def test_lortu_ematen_du_sinalefa_merkeena():
    aukera = silabak("zure etxea").lortu(4)
    assert aukera.kostua == 1
    assert [l.etiketa for l in aukera.batuak] == ["zure‿etxea"]


def test_lortu_ezinezkoa():
    assert silabak("zure etxea").lortu(2) is None
    assert silabak("zure etxea", zorrotza=True).lortu(3) is None


def test_zenbakiak_ohartarazten_du():
    assert silabak("1990ean").oharrak


def test_diptongo_haustea_lizentzia_garestia():
    n = silabak("baina ez dut izan")
    assert n.naturala == 6
    aukera = n.lortu(7)
    assert aukera.kostua == 2
    assert [l.etiketa for l in aukera.hautsiak] == ["ba‿ina"]


def test_diptongo_haustea_zorrotza():
    assert silabak("gaur", zorrotza=True).lortu(2) is None


def test_sinalefa_diptongo_haustea_baino_merkeagoa():
    # 'zure etxea' 4 silabatan: sinalefa (1), ez diptongorik hautsi
    assert silabak("zure etxea").lortu(4).hautsiak == ()
