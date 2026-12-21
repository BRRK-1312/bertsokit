"""Analisi morfologiko arina eta ahaidetasun lexikoa (0.4.0).

Motor propioa, erregela deklaratiboekin (`arauak.json` → "morfologia") eta kanpoko lema-lexiko batekin
(`Lexikoa`; Open Data Euskadi, CC BY 4.0: `tools/lexikoa_prestatu.py`). Lineaz kanpo, Python eta
TypeScript emaitza berdinekin. Ez da analizatzaile osoa: atzizki bakar bat kentzen du (deklinabidea,
aditz-izena, partizipioa) eta lema-hautagaiak lexikoan egiaztatzen ditu. Ez du testuingurua erabiltzen
desanbiguatzeko: hautagaiak ordena determinista batean ematen ditu (lema luzeena lehenik).

Hitz elkartuak: lema = aurrea + osagaia, osagaia lexikoan (≥ 4 letra, ≥ 2 silaba) eta aurrea lema,
azken bokalik gabeko lema (bank-etxe), aditz-erroa (ikas-tetxe) edo arauetako elkarketa-forma (jat-etxe).
"""

from __future__ import annotations

import copy
import json
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files
from typing import Iterable

from .silabak import _ARAUAK, _garbitu
from .silabak import silabak as _silabak

_M = _ARAUAK["morfologia"]
_IZEN = sorted(set(_M["izen_atzizkiak"]), key=lambda a: (-len(a), a))
_ADITZ_IZEN = sorted(set(_M["aditz_atzizkiak"]["izen_formak"]), key=lambda a: (-len(a), a))
_PARTIZIPIO = sorted(set(_M["aditz_atzizkiak"]["partizipio_formak"]), key=lambda a: (-len(a), a))
_ERRO_BUKAERAK = _M["erro_bukaerak"]
_ELKARKETA = _M["elkarketa_formak"]
_OSAGAIA = _M["osagaia"]
_ATZIZKI_BURUAK = set(_OSAGAIA["atzizki_buruak"])
# Egiaztatutako elkartuak (0.4.1): zigortzen diren bakarrak. Fitxategi deklaratibo bereizia.
_ELKARTU_EGIAZTATUAK: dict[str, dict] = json.loads(
    files("bertsokit").joinpath("data/elkartu_egiaztatuak.json").read_text(encoding="utf-8"))["elkartuak"]
# Aldaera grafiko eta dialektalak (0.4.2): lema nagusia → {aldaerak, iturria}.
_ALDAERAK: dict[str, dict] = json.loads(
    files("bertsokit").joinpath("data/aldaerak.json").read_text(encoding="utf-8"))["aldaerak"]
_JOKATUAK: dict[str, list[str]] = {}
for _lema, _formak in _M["aditz_jokatuak"].items():
    if not _lema.startswith("_"):
        for _f in _formak:
            _JOKATUAK.setdefault(_f, []).append(_lema)
_AFIXUAK = _M["jokatu_afixuak"]
_GARDENAK = set(_OSAGAIA.get("osagai_gardenak", ()))
_MOTA_ORDENA = {"jokatua": 0, "oina": 1, "izena": 2, "aditza": 3, "partizipioa": 4}
_ADITZ_IZEN_BUKAERAK = ("tze", "te")


class Lexikoa:
    """Lema-zerrenda kategoriekin (IZE, ADJ, ADI, ADB…). Lema bakoitza hitz bakar bat (garbitua).

    `elkartuak`: egiaztatutako elkartuak ({lema: {osagaiak, errepikatua, iturria}}); lehenetsia,
    paketeko `elkartu_egiaztatuak.json`. `aldaerak` (0.4.2): {lema nagusia: {aldaerak, iturria}};
    lehenetsia, paketeko `aldaerak.json`."""

    def __init__(self, lemak: dict[str, list[str]], metadatuak: dict | None = None,
                 elkartuak: dict[str, dict] | None = None, aldaerak: dict[str, dict] | None = None):
        self.lemak = lemak
        self.metadatuak = metadatuak or {}
        # kopia sakona instantzia bakoitzeko: lexiko baten aldaketak ez dio besteei eragiten
        self.elkartuak = copy.deepcopy(_ELKARTU_EGIAZTATUAK if elkartuak is None else elkartuak)
        self.aldaerak = copy.deepcopy(_ALDAERAK if aldaerak is None else aldaerak)
        self._nagusia = {v: l for l, d in sorted(self.aldaerak.items()) for v in d["aldaerak"]}
        self._cache: dict[str, Morfologia] = {}

    @classmethod
    def sortu(cls, sarrerak: Iterable, metadatuak: dict | None = None,
              elkartuak: dict[str, dict] | None = None, aldaerak: dict[str, dict] | None = None) -> "Lexikoa":
        """Sarrerak: "etxe", ("etxe", "IZE"), ("etxe", ["IZE"]) edo {"lema": "etxe", "kategoriak": ["IZE"]}.
        Hitz anitzeko lemak eta zenbakidunak (MP3, 80/20) baztertzen dira, garbitu aurretik;
        kategoriak batu eta ordenatzen dira."""
        lemak: dict[str, set[str]] = {}
        for s in sarrerak:
            if isinstance(s, str):
                lema, kat = s, []
            elif isinstance(s, dict):
                lema, kat = s["lema"], s.get("kategoriak", [])
            else:
                lema, kat = s[0], s[1] if len(s) > 1 else []
            if isinstance(kat, str):
                kat = [kat]
            if any(unicodedata.category(k)[0] == "N" for k in lema):
                continue  # garbitzeak zifrak kenduko lituzke: MP3 → mp
            garbia = _garbitu(lema)
            if len(garbia) != 1:
                continue
            lemak.setdefault(garbia[0], set()).update(kat)
        return cls({l: sorted(k) for l, k in lemak.items()}, metadatuak, elkartuak, aldaerak)

    @classmethod
    def irakurri(cls, datuak: dict, elkartuak: dict[str, dict] | None = None,
                 aldaerak: dict[str, dict] | None = None) -> "Lexikoa":
        """JSON: {"metadatuak": {...}, "sarrerak": [{"lema", "kategoriak"}]}."""
        return cls.sortu(datuak["sarrerak"], datuak.get("metadatuak"), elkartuak, aldaerak)

    @classmethod
    def kargatu(cls, bidea: str, elkartuak: dict[str, dict] | None = None,
                aldaerak: dict[str, dict] | None = None) -> "Lexikoa":
        with open(bidea, encoding="utf-8") as f:
            return cls.irakurri(json.load(f), elkartuak, aldaerak)

    def datuak(self) -> dict:
        return {"metadatuak": self.metadatuak,
                "sarrerak": [{"lema": l, "kategoriak": k} for l, k in self.lemak.items()]}

    def __len__(self) -> int:
        return len(self.lemak)

    def __contains__(self, lema: str) -> bool:
        return lema in self.lemak

    def kategoriak(self, lema: str) -> list[str]:
        return self.lemak.get(lema, [])

    def aditza(self, lema: str) -> bool:
        return "ADI" in self.lemak.get(lema, ())


@dataclass(frozen=True)
class Analisia:
    lema: str
    kategoriak: tuple[str, ...]
    atzizkia: str  # azaleko atzizkia ("" atzizkirik gabe): etxe + "etatik"
    mota: str  # jokatua (dago → egon) | oina | izena | aditza (aditz-izena: har-tzea) | partizipioa (hartu-ko)
    osagaiak: tuple[str, ...]  # hitz elkartua bada: ("jan", "etxe") edo ("pilota", "leku"); bestela ()
    elkarketa: str  # "egiaztatua" (elkartu_egiaztatuak.json) | "ondorioztatua" (erregelaz) | ""


@dataclass(frozen=True)
class Morfologia:
    hitza: str
    analisiak: tuple[Analisia, ...] = ()  # ordena determinista; lehena = hautatua (aldaezina: cachean dago)

    @property
    def ezaguna(self) -> bool:
        return bool(self.analisiak)

    @property
    def lema(self) -> str | None:
        return self.analisiak[0].lema if self.analisiak else None

    @property
    def kategoria(self) -> str | None:
        return self.analisiak[0].kategoriak[0] if self.analisiak and self.analisiak[0].kategoriak else None

    @property
    def atzizkiak(self) -> list[str]:
        return [self.analisiak[0].atzizkia] if self.analisiak and self.analisiak[0].atzizkia else []

    @property
    def osagaiak(self) -> list[str]:
        return list(self.analisiak[0].osagaiak) if self.analisiak else []

    @property
    def anbiguoa(self) -> bool:
        return len({a.lema for a in self.analisiak}) > 1


@lru_cache(maxsize=None)
def _naturalak(hitza: str) -> int:
    return _silabak(hitza).naturala


def _erroak(erroa: str) -> list[str]:
    """Aditz-erro baten lema posibleak: har → hartu, hardu, hari, harn, har."""
    return [erroa + b for b in _ERRO_BUKAERAK]


def _aurrea_onartua(aurrea: str, lexikoa: Lexikoa) -> bool:
    if aurrea in lexikoa:
        return True
    if aurrea in _ELKARKETA and _ELKARKETA[aurrea] in lexikoa:
        return True
    if any(aurrea + v in lexikoa for v in "aeiou"):  # bank-etxe (banku), land-etxe (landa)
        return True
    return any(lexikoa.aditza(l) for l in _erroak(aurrea) if l != aurrea)  # hel-buru (heldu), konpon-bide


def osagaiak(lema: str, lexikoa: Lexikoa) -> list[str]:
    """Lema elkartua bada, haren osagaiak: egiaztatua bada, fitxategikoak (["jan", "etxe"]); bestela
    erregelaz, [aurrea, osagaia] (osagai luzeena; atzizki eratorleak ez). Bestela []."""
    if lema in lexikoa.elkartuak:
        return list(lexikoa.elkartuak[lema]["osagaiak"])
    return _ondorioztatu(lema, lexikoa)


def _ondorioztatu(lema: str, lexikoa: Lexikoa) -> list[str]:
    if any(lema.endswith(a) for a in _ATZIZKI_BURUAK):
        return []  # eratorria (mai-tasun, ari-keta, etor-kizun), ez elkartua
    lema_kat = lexikoa.kategoriak(lema)
    if lema_kat and not any(k in _OSAGAIA["kategoriak"] for k in lema_kat):
        return []  # elkartua izena edo izenondoa da (sail-katu ez)
    for k in range(_OSAGAIA["aurrea_min"], len(lema) - _OSAGAIA["letra_min"] + 1):
        aurrea, osagaia = lema[:k], lema[k:]
        kat = lexikoa.kategoriak(osagaia)
        if (osagaia in lexikoa and (not kat or any(k in _OSAGAIA["kategoriak"] for k in kat))
                and _naturalak(osagaia) >= _OSAGAIA["silaba_min"]
                and _aurrea_onartua(aurrea, lexikoa)):
            return [aurrea, osagaia]
    return []


def _hautagaiak(hitza: str) -> list[tuple[str, str, str]]:
    """(lema, atzizkia, mota) hautagai guztiak, lexikoa begiratu gabe."""
    emaitza = [(hitza, "", "oina")]
    for a in _IZEN:
        if hitza.endswith(a) and len(hitza) > len(a):
            erroa = hitza[: -len(a)]
            emaitza.append((erroa, a, "izena"))
            emaitza.append((erroa + "a", a, "izena"))  # neska + etan → nesketan
            if erroa.endswith("rr"):
                emaitza.append((erroa[:-1], a, "izena"))  # lur + a → lurra
    for a in _ADITZ_IZEN:
        if hitza.endswith(a) and len(hitza) > len(a):
            for lema in _erroak(hitza[: -len(a)]):
                emaitza.append((lema, a, "aditza"))
    for a in _PARTIZIPIO:
        if hitza.endswith(a) and len(hitza) > len(a):
            emaitza.append((hitza[: -len(a)], a, "partizipioa"))
    return emaitza


def morfologia(hitza: str, lexikoa: Lexikoa) -> Morfologia:
    """Hitz baten analisiak (lema, kategoriak, atzizkia, osagaiak). Lerro bat ematen bada, azken hitza.

    Ordena: forma jokatuak (zerrenda itxia), gero lema luzeena (aditz-izenak, egite / hartze, aditzaren
    ondoren), atzizki laburrena, mota (oina, izena, aditza, partizipioa), alfabetoa.
    """
    hitzak = _garbitu(hitza)
    if not hitzak:
        return Morfologia(hitza)  # aldaezina
    return _morfologia(hitzak[-1], lexikoa)


def _aditz_izena(lema: str, lexikoa: Lexikoa) -> bool:
    """Lexikoko lema aditz baten izen-forma da (egite → egin, hartze → hartu)? Orduan aditza lehenesten da."""
    return any(lema.endswith(b) and any(lexikoa.aditza(l) for l in _erroak(lema[: -len(b)]))
               for b in _ADITZ_IZEN_BUKAERAK)


def _familiakoa(lema: str, oinarria: str) -> bool:
    """`lema` = `oinarria` bera edo haren aditz-izena (abiatze → abiatu, egite → egin)."""
    return lema == oinarria or any(lema.endswith(b) and oinarria in _erroak(lema[: -len(b)])
                                   for b in _ADITZ_IZEN_BUKAERAK)


def _morfologia(hitza: str, lexikoa: Lexikoa) -> Morfologia:
    gordea = lexikoa._cache.get(hitza)
    if gordea is None:
        gordea = lexikoa._cache[hitza] = _analizatu(hitza, lexikoa)
    return gordea


def _jokatu_eratorriak(hitza: str) -> list[tuple[str, str]]:
    """(lema, afixua) mendeko forma jokatuetarako (0.4.2): bait-du, ba-lira, zuen-ak, zue-la (zuen).
    Afixuak kenduta, oinarria zerrenda itxian egon behar da."""
    emaitza = []
    for kendu, gehitu in [["", ""]] + _AFIXUAK["aurrizkiak"]:
        if not hitza.startswith(kendu):
            continue
        gorputza = gehitu + hitza[len(kendu):]
        for atz in [""] + _AFIXUAK["atzizkiak"]:
            if (not kendu and not atz) or not gorputza.endswith(atz) or len(gorputza) <= len(atz):
                continue
            oinarria = gorputza[: len(gorputza) - len(atz)]
            for o in (oinarria, oinarria + "n"):
                for lema in _JOKATUAK.get(o, []):
                    emaitza.append((lema, f"{kendu}-{atz}" if kendu else atz))
    return emaitza


def _analizatu(hitza: str, lexikoa: Lexikoa) -> Morfologia:
    ikusiak, analisiak = set(), []
    for lema in _JOKATUAK.get(hitza, []):  # zerrenda itxia: lexikoan ez badago ere
        ikusiak.add((lema, ""))
        analisiak.append(Analisia(lema, tuple(lexikoa.kategoriak(lema)) or ("ADI",), "", "jokatua", (), ""))
    for lema, atzizkia, mota in _hautagaiak(hitza):
        lema = lexikoa._nagusia.get(lema, lema)  # aldaera → lema nagusia (0.4.2)
        if lema not in lexikoa or (lema, atzizkia) in ikusiak:
            continue
        if mota in ("aditza", "partizipioa") and not lexikoa.aditza(lema):
            continue
        ikusiak.add((lema, atzizkia))
        osag = osagaiak(lema, lexikoa)
        elkarketa = "egiaztatua" if lema in lexikoa.elkartuak else ("ondorioztatua" if osag else "")
        analisiak.append(Analisia(lema, tuple(lexikoa.kategoriak(lema)), atzizkia, mota, tuple(osag), elkarketa))
    for lema, afixua in _jokatu_eratorriak(hitza):  # mendeko formak: lexikokoen ondoren
        if (lema, afixua) not in ikusiak and not any(a.lema == lema and a.mota == "jokatua" for a in analisiak):
            ikusiak.add((lema, afixua))
            analisiak.append(Analisia(lema, tuple(lexikoa.kategoriak(lema)) or ("ADI",), afixua, "jokatua", (), ""))
    analisiak.sort(key=lambda a: (0 if a.mota == "jokatua" and not a.atzizkia else 2 if a.mota == "jokatua" else 1,
                                  a.mota in ("oina", "izena") and _aditz_izena(a.lema, lexikoa),
                                  -len(a.lema), len(a.atzizkia), _MOTA_ORDENA[a.mota], a.lema, a.atzizkia))
    return Morfologia(hitza, tuple(analisiak))


def oinarria_badago(hitza: str, atzizkia: str, lexikoa: Lexikoa) -> bool:
    """`hitza` = oinarria + `atzizkia` da, eta oinarria lexikoan dago (zuzenean, -a lemekin edo aditz-erro
    gisa)? hartzera → har + tzera (hartu) bai; atzera → a + tzera ez."""
    oinarria = hitza[: -len(atzizkia)] if hitza.endswith(atzizkia) else ""
    if len(oinarria) < _OSAGAIA["aurrea_min"]:
        return False
    return (oinarria in lexikoa or oinarria + "a" in lexikoa
            or any(lexikoa.aditza(l) for l in _erroak(oinarria) if l != oinarria))


@dataclass(frozen=True)
class Ahaidetasuna:
    """Bi hitzen ahaidetasuna (0.4.1). Ahaidetasuna eta zigorra bereizita daude: osagai bat partekatzea
    eta errima pobrea izatea erabaki desberdinak dira.

    erlazioa: potoa | aldaera | elkartu_egiaztatua | lema_bera | elkartu_ondorioztatua | osagai_komuna |
              kointzidentzia | ez | zehaztugabea
    egoera:   egiaztatua (nahikoa babestua) | posiblea (interpretazio bateragarri bat dago) |
              ez (analisiek baztertzen dute) | zehaztugabea (informazio nahikorik ez)
    abisua:   neurria()-k abisatu behar du (potoa, aldaera, elkartu egiaztatua, lema bera egiaztatua)
    zigorra:  bilaketan zigortu (potoa, aldaera eta elkartu egiaztatua; lehen analisietan bakarrik)
    arrazoia: zein arauk justifikatzen duen; analisia_a / analisia_b: erabilitako analisiak.
    Simetrikoa: ahaidetasuna(a, b) eta ahaidetasuna(b, a) berdinak dira (analisiak trukatuta).
    """
    erlazioa: str
    egoera: str
    abisua: bool
    zigorra: bool
    lema: str | None  # lema komuna (lema_bera) edo errepikatutakoa (elkartuak)
    osagai_komuna: str | None
    atzizki_komuna: str | None
    arrazoia: str
    analisia_a: Analisia | None
    analisia_b: Analisia | None


def _barnean(a: str, b: str) -> bool:
    if not a or not b or a == b:
        return False
    laburra, luzea = (a, b) if len(a) < len(b) else (b, a)
    return luzea.endswith(laburra)


def _bikote_onena(bikoteak: list[tuple[int, int, str]]) -> tuple[int, int, str] | None:
    """Analisi-bikoterik lehenetsiena (simetrikoa): indize-batura, txikiena, handiena, lema."""
    return min(bikoteak, key=lambda b: (b[0] + b[1], min(b[0], b[1]), max(b[0], b[1]), b[2]), default=None)


def ahaidetasuna(a: str, b: str, lexikoa: Lexikoa) -> Ahaidetasuna:
    """Bi hitzen (edo lerro-amaieren) ahaidetasun lexikoa, analisi guztiak kontuan hartuta.

    Potoa errimak()-en irizpide berarekin (4.11): laguntzaile monosilabo bera ("hitza da" / "bakoitza da")
    ez da potoa aurreko hitzek errimatzen badute; orduan aurreko hitzen ahaidetasuna ematen da."""
    from .errima import _potoa, oina  # zirkularra ez izateko

    oa, ob = oina(a), oina(b)
    ha, hb = oa.hitza, ob.hitza
    if not ha or not hb:
        return Ahaidetasuna("zehaztugabea", "zehaztugabea", False, False, None, None, None, "hitzik_ez", None, None)
    if ha == hb and not _potoa(oa, ob):
        r = ahaidetasuna(oa.aurrekoa, ob.aurrekoa, lexikoa)
        return Ahaidetasuna(r.erlazioa, r.egoera, r.abisua, r.zigorra, r.lema, r.osagai_komuna, r.atzizki_komuna,
                            f"laguntzailea:{ha}:{r.arrazoia}", r.analisia_a, r.analisia_b)
    ma, mb = _morfologia(ha, lexikoa), _morfologia(hb, lexikoa)
    A, B = ma.analisiak, mb.analisiak
    if ha == hb:
        return Ahaidetasuna("potoa", "egiaztatua", True, True, A[0].lema if A else None, None, None,
                            "forma_berdina", A[0] if A else None, B[0] if B else None)
    if not A or not B:
        return Ahaidetasuna("zehaztugabea", "zehaztugabea", False, False, None, None, None,
                            "analisirik_ez", A[0] if A else None, B[0] if B else None)

    def emaitza(erlazioa, egoera, abisua, zigorra, lema, osagaia, arrazoia, i, j):
        x, y = A[i], B[j]
        atz = x.atzizkia if x.atzizkia and x.atzizkia == y.atzizkia else None
        return Ahaidetasuna(erlazioa, egoera, abisua, zigorra, lema, osagaia, atz, arrazoia, x, y)

    # 1. Elkartu egiaztatua: baten lema fitxategian, eta bestearen lema haren `errepikatua`
    # (justifikatzen duen lema: bere `errepikatua` bestearen lema dena; biak badira, txikiena → simetrikoa)
    elk = lexikoa.elkartuak
    bik = []
    for i, x in enumerate(A):
        for j, y in enumerate(B):
            just = [l for l, besta in ((x.lema, y.lema), (y.lema, x.lema))
                    if l in elk and elk[l]["errepikatua"] == besta]
            if just:
                bik.append((i, j, min(just)))
    o = _bikote_onena(bik)
    if o:
        i, j, lema = o
        lehena = i == 0 and j == 0  # bigarren mailako analisiek ez dute inoiz zigortzen
        return emaitza("elkartu_egiaztatua", "egiaztatua" if lehena else "posiblea", lehena, lehena,
                       elk[lema]["errepikatua"], elk[lema]["errepikatua"], f"elkartu_egiaztatuak:{lema}", i, j)

    # 2. Lema bera, edozein analisitan; egiaztatua bi hitzek lema bakarra badute edo (0.4.2) lema hori
    # bien lehen analisia bada
    bik = [(i, j, x.lema) for i, x in enumerate(A) for j, y in enumerate(B) if x.lema == y.lema]
    o = _bikote_onena(bik)
    if o:
        i, j, lema = o
        # aldaera (0.4.2): lema bera aldaera baten bidez eta atzizki bera (jokurik / jokorik): ia potoa
        aldaerak = lexikoa.aldaerak.get(lema, {}).get("aldaerak", ())
        if (A[i].atzizkia == B[j].atzizkia and A[i].mota == B[j].mota
                and any(h.startswith(v) for h in (ha, hb) for v in aldaerak)):
            lehena = i == 0 and j == 0
            return emaitza("aldaera", "egiaztatua" if lehena else "posiblea", lehena, lehena, lema, None,
                           f"aldaera:{lema}", i, j)
        bakarra = len({x.lema for x in A}) == 1 and len({y.lema for y in B}) == 1
        # lehen analisiak (0.4.2): beste hautagaiak lema beraren aditz-izenak badira bakarrik (abiatze ← abiatu);
        # beste lema bat badago (gara: gar), posiblea
        lehena = i == 0 and j == 0 and all(_familiakoa(z.lema, lema) for z in A + B)
        arrazoia = "lema_bakarra" if bakarra else "lehen_analisiak" if lehena else "lema_hautagaietan"
        return emaitza("lema_bera", "egiaztatua" if bakarra or lehena else "posiblea", bakarra or lehena, False,
                       lema, None, arrazoia, i, j)

    # 3. Erregelaz ondorioztatutako elkartuak (lehen analisiak): informazioa, zigorrik ez; osagai nagusi
    # gardenekin (0.4.2: leku, toki, ontzi…) egiaztatutzat: abisua eta zigorra
    x, y = A[0], B[0]
    for luzea, laburra in ((y, x), (x, y)):
        if luzea.osagaiak and laburra.lema == luzea.osagaiak[-1]:
            if laburra.lema in _GARDENAK:
                return emaitza("elkartu_egiaztatua", "egiaztatua", True, True, laburra.lema, laburra.lema,
                               f"osagai_gardena:{laburra.lema}", 0, 0)
            return emaitza("elkartu_ondorioztatua", "posiblea", False, False, laburra.lema, laburra.lema,
                           "elkartu_erregela", 0, 0)
    if x.osagaiak and y.osagaiak and x.osagaiak[-1] == y.osagaiak[-1]:
        return emaitza("osagai_komuna", "posiblea", False, False, None, x.osagaiak[-1], "osagai_komuna", 0, 0)
    if _barnean(ha, hb):
        return emaitza("kointzidentzia", "ez", False, False, None, None, "kointzidentzia_grafikoa", 0, 0)
    return emaitza("ez", "ez", False, False, None, None, "erlaziorik_ez", 0, 0)
