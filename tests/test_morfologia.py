import json
import os
from dataclasses import asdict

import pytest

from bertsokit import Hiztegia, Lexikoa, aberastasun_doitua, ahaidetasuna, errimak_bilatu, morfologia, neurria, oinak_sortu, osagaiak
from bertsokit.morfologia import oinarria_badago

def _json(x):
    return json.loads(json.dumps(asdict(x), ensure_ascii=False))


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
    assert [_json(a) for a in m.analisiak] == e["analisiak"]


@pytest.mark.parametrize("k", F["osagaiak"], ids=lambda k: k["lema"])
def test_osagaiak(k):
    assert osagaiak(k["lema"], L) == k["espero"]


@pytest.mark.parametrize("k", F["ahaidetasuna"], ids=lambda k: f"{k['a']}/{k['b']}")
def test_ahaidetasuna(k):
    assert _json(ahaidetasuna(k["a"], k["b"], L)) == k["espero"]


@pytest.mark.parametrize("k", F["oinarria_badago"], ids=lambda k: f"{k['hitza']}-{k['atzizkia']}")
def test_oinarria_badago(k):
    assert oinarria_badago(k["hitza"], k["atzizkia"], L) == k["espero"]


@pytest.mark.parametrize("k", F["aberastasun_doitua"], ids=lambda k: f"{k['a']}/{k['b']}")
def test_aberastasun_doitua_lexikoarekin(k):
    assert _json(aberastasun_doitua(k["a"], k["b"], L)) == k["espero"]


@pytest.mark.parametrize("k", F["neurria"], ids=lambda k: k["bertsoa"].splitlines()[-1])
def test_neurria_abisu_morfologikoak(k):
    d = neurria(k["bertsoa"], k["izena"], lexikoa=L)
    assert d.ondo == k["ondo"] and d.oharrak == k["oharrak"]
    assert neurria(k["bertsoa"], k["izena"]).oharrak == k["oharrak_lexikorik_gabe"]


@pytest.mark.parametrize("k", F["errimak_bilatu"], ids=lambda k: k["hitza"])
def test_errimak_bilatu_lexikoarekin(k):
    assert [_json(e) for e in errimak_bilatu(k["hitza"], H, lexikoa=L, **k["aukerak"])] == k["espero"]


@pytest.mark.parametrize("k", F["oinak_sortu"], ids=lambda k: json.dumps(k["aukerak"]))
def test_oinak_sortu_lexikoarekin(k):
    assert [_json(m) for m in oinak_sortu(H, k["neurria"], lexikoa=L, **k["aukerak"])] == k["espero"]


def test_ahaidetasuna_simetrikoa():
    hitzak = F["simetria"]
    for a in hitzak:
        for b in hitzak:
            x, y = _json(ahaidetasuna(a, b, L)), _json(ahaidetasuna(b, a, L))
            y["analisia_a"], y["analisia_b"] = y["analisia_b"], y["analisia_a"]
            assert x == y, (a, b)


def test_cachea_aldaezina():
    m = morfologia("etxea", L)
    with pytest.raises((AttributeError, TypeError)):
        m.analisiak.clear()
    with pytest.raises(Exception):
        m.analisiak = ()
    assert morfologia("etxea", L).lema == "etxe"


def test_lexikoak_zenbakidunak_baztertzen_ditu():
    lex = Lexikoa.sortu([("MP3", "IZE"), ("80/20 arau", "IZE"), ("arau", "IZE"), ("½", "IZE")])
    assert list(lex.lemak) == ["arau"]


def test_elkartu_egiaztatuak_bakarrik_zigortzen_dute():
    # elkartu-zerrenda hutsarekin, etxea / jatetxea ez da zigortzen (ondorioztatua bakarrik)
    hutsa = Lexikoa.irakurri(F["lexikoa"], elkartuak={})
    ah = ahaidetasuna("etxea", "jatetxea", hutsa)
    assert (ah.erlazioa, ah.egoera, ah.zigorra, ah.abisua) == ("elkartu_ondorioztatua", "posiblea", False, False)
    assert ahaidetasuna("etxea", "jatetxea", L).zigorra


@pytest.mark.parametrize("k", F["elkartu_kateatuak"]["bikoteak"], ids=lambda k: f"{k['a']}/{k['b']}")
def test_elkartu_kateatuak_simetrikoak(k):
    X = Lexikoa.sortu(F["elkartu_kateatuak"]["lemak"], elkartuak=F["elkartu_kateatuak"]["elkartuak"])
    x, y = _json(ahaidetasuna(k["a"], k["b"], X)), _json(ahaidetasuna(k["b"], k["a"], X))
    assert x == k["espero"]
    y["analisia_a"], y["analisia_b"] = y["analisia_b"], y["analisia_a"]
    assert x == y


def test_lexikoek_ez_dute_daturik_partekatzen():
    a = Lexikoa.sortu(["etxe", "jatetxe"])
    a.elkartuak.clear()
    b = Lexikoa.sortu(["etxe", "jatetxe"])
    assert "jatetxe" in b.elkartuak
    c = Lexikoa.sortu(["etxe", "jatetxe"])
    c.elkartuak["jatetxe"]["errepikatua"] = "x"
    assert Lexikoa.sortu(["etxe"]).elkartuak["jatetxe"]["errepikatua"] == "etxe"
    propioa = {"jatetxe": {"osagaiak": ["jan", "etxe"], "errepikatua": "etxe", "iturria": "x"}}
    d = Lexikoa.sortu(["etxe"], elkartuak=propioa)
    propioa["jatetxe"]["errepikatua"] = "y"
    assert d.elkartuak["jatetxe"]["errepikatua"] == "etxe"


def test_laguntzailea_errimak_eta_ahaidetasuna_bat_datoz():
    from bertsokit import errimak
    for a, b in [("hitza da", "bakoitza da"), ("egin du", "berdin du"), ("hartu du", "sartu du"),
                 ("hartu du", "hartu du"), ("ura da", "mendia da")]:
        assert bool(errimak([a, b]).potoak) == (ahaidetasuna(a, b, L).erlazioa == "potoa"), (a, b)


L042 = Lexikoa.sortu(F["kasuak_042"]["lemak"])


@pytest.mark.parametrize("k", F["kasuak_042"]["ahaidetasuna"], ids=lambda k: f"{k['a']}/{k['b']}")
def test_042_ahaidetasuna(k):
    x, y = _json(ahaidetasuna(k["a"], k["b"], L042)), _json(ahaidetasuna(k["b"], k["a"], L042))
    assert x == k["espero"]
    y["analisia_a"], y["analisia_b"] = y["analisia_b"], y["analisia_a"]
    assert x == y


@pytest.mark.parametrize("k", F["kasuak_042"]["aberastasun_doitua"], ids=lambda k: f"{k['a']}/{k['b']}/{k['lexikoa']}")
def test_042_aberastasun_doitua(k):
    assert _json(aberastasun_doitua(k["a"], k["b"], L042 if k["lexikoa"] else None)) == k["espero"]


@pytest.mark.parametrize("k", F["kasuak_042"]["aldaerarik_gabe"], ids=lambda k: f"{k['a']}/{k['b']}")
def test_042_aldaerarik_gabe(k):
    assert _json(ahaidetasuna(k["a"], k["b"], Lexikoa.sortu(F["kasuak_042"]["lemak"], aldaerak={}))) == k["espero"]


def test_042_neurria_aldaera():
    k = F["kasuak_042"]["neurria"]
    assert neurria(k["bertsoa"], k["izena"], lexikoa=L042).oharrak == k["oharrak"]


def test_042_aldaerak_instantziako():
    a = Lexikoa.sortu(["joko"])
    a.aldaerak["joko"]["aldaerak"].append("x")
    assert Lexikoa.sortu(["joko"]).aldaerak["joko"]["aldaerak"] == ["joku"]
