import json
import os
from dataclasses import asdict

import pytest

from bertsokit import Hiztegia, Lexikoa, aberastasun_doitua, ahaidetasuna, errimak_bilatu, morfologia, neurria, oinak_sortu, osagaiak
from bertsokit.morfologia import oinarria_badago

_DIR = os.path.join(os.path.dirname(__file__), "..", "fixtures")
F = json.load(open(os.path.join(_DIR, "morfologia.json"), encoding="utf-8"))
L = Lexikoa.irakurri(F["lexikoa"])
H = Hiztegia.irakurri(json.load(open(os.path.join(_DIR, "hiztegia.json"), encoding="utf-8"))["hiztegia"])


def test_lexikoa(tmp_path):
    assert L.datuak() == F["lexikoa"]
    assert "etxe" in L and "lan egin" not in L and L.kategoriak("ur") == ["IZE"]
    bidea = tmp_path / "l.json"
    bidea.write_text(json.dumps(F["lexikoa"], ensure_ascii=False), encoding="utf-8")
    assert Lexikoa.kargatu(str(bidea)).datuak() == F["lexikoa"]


@pytest.mark.parametrize("k", F["morfologia"], ids=lambda k: k["hitza"])
def test_morfologia(k):
    m = morfologia(k["hitza"], L)
    e = k["espero"]
    assert (m.lema, m.kategoria, m.atzizkiak, m.osagaiak, m.anbiguoa, m.ezaguna) == (
        e["lema"], e["kategoria"], e["atzizkiak"], e["osagaiak"], e["anbiguoa"], e["ezaguna"])
    assert [asdict(a) for a in m.analisiak] == [{**a, "kategoriak": tuple(a["kategoriak"]), "osagaiak": tuple(a["osagaiak"])}
                                                for a in e["analisiak"]]


@pytest.mark.parametrize("k", F["osagaiak"], ids=lambda k: k["lema"])
def test_osagaiak(k):
    assert osagaiak(k["lema"], L) == k["espero"]


@pytest.mark.parametrize("k", F["ahaidetasuna"], ids=lambda k: f"{k['a']}/{k['b']}")
def test_ahaidetasuna(k):
    assert asdict(ahaidetasuna(k["a"], k["b"], L)) == k["espero"]


@pytest.mark.parametrize("k", F["oinarria_badago"], ids=lambda k: f"{k['hitza']}-{k['atzizkia']}")
def test_oinarria_badago(k):
    assert oinarria_badago(k["hitza"], k["atzizkia"], L) == k["espero"]


@pytest.mark.parametrize("k", F["aberastasun_doitua"], ids=lambda k: f"{k['a']}/{k['b']}")
def test_aberastasun_doitua_lexikoarekin(k):
    assert asdict(aberastasun_doitua(k["a"], k["b"], L)) == k["espero"]


@pytest.mark.parametrize("k", F["neurria"], ids=lambda k: k["bertsoa"].splitlines()[5])
def test_neurria_abisu_morfologikoak(k):
    d = neurria(k["bertsoa"], k["izena"], lexikoa=L)
    assert d.ondo == k["ondo"] and d.oharrak == k["oharrak"]
    assert neurria(k["bertsoa"], k["izena"]).oharrak == k["oharrak_lexikorik_gabe"]


@pytest.mark.parametrize("k", F["errimak_bilatu"], ids=lambda k: k["hitza"])
def test_errimak_bilatu_lexikoarekin(k):
    assert [asdict(e) for e in errimak_bilatu(k["hitza"], H, lexikoa=L, **k["aukerak"])] == k["espero"]


@pytest.mark.parametrize("k", F["oinak_sortu"], ids=lambda k: json.dumps(k["aukerak"]))
def test_oinak_sortu_lexikoarekin(k):
    assert [asdict(m) for m in oinak_sortu(H, k["neurria"], lexikoa=L, **k["aukerak"])] == k["espero"]
