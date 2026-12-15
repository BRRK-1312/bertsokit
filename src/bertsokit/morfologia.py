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

import json
from dataclasses import dataclass, field
from functools import lru_cache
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
_JOKATUAK: dict[str, list[str]] = {}
for _lema, _formak in _M["aditz_jokatuak"].items():
    if not _lema.startswith("_"):
        for _f in _formak:
            _JOKATUAK.setdefault(_f, []).append(_lema)
_MOTA_ORDENA = {"jokatua": 0, "oina": 1, "izena": 2, "aditza": 3, "partizipioa": 4}
_ADITZ_IZEN_BUKAERAK = ("tze", "te")


class Lexikoa:
    """Lema-zerrenda kategoriekin (IZE, ADJ, ADI, ADB…). Lema bakoitza hitz bakar bat (garbitua)."""

    def __init__(self, lemak: dict[str, list[str]], metadatuak: dict | None = None):
        self.lemak = lemak
        self.metadatuak = metadatuak or {}
        self._cache: dict[str, Morfologia] = {}

    @classmethod
    def sortu(cls, sarrerak: Iterable, metadatuak: dict | None = None) -> "Lexikoa":
        """Sarrerak: "etxe", ("etxe", "IZE"), ("etxe", ["IZE"]) edo {"lema": "etxe", "kategoriak": ["IZE"]}.
        Hitz anitzeko lemak baztertzen dira; kategoriak batu eta ordenatzen dira."""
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
            garbia = _garbitu(lema)
            if len(garbia) != 1:
                continue
            lemak.setdefault(garbia[0], set()).update(kat)
        return cls({l: sorted(k) for l, k in lemak.items()}, metadatuak)

    @classmethod
    def irakurri(cls, datuak: dict) -> "Lexikoa":
        """JSON: {"metadatuak": {...}, "sarrerak": [{"lema", "kategoriak"}]}."""
        return cls.sortu(datuak["sarrerak"], datuak.get("metadatuak"))

    @classmethod
    def kargatu(cls, bidea: str) -> "Lexikoa":
        with open(bidea, encoding="utf-8") as f:
            return cls.irakurri(json.load(f))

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
    osagaiak: tuple[str, ...]  # hitz elkartua bada: ("jat", "etxe"); bestela ()


@dataclass
class Morfologia:
    hitza: str
    analisiak: list[Analisia] = field(default_factory=list)  # ordena determinista; lehena = hautatua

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
    """Lema elkartua bada, [aurrea, osagaia] (osagai luzeena); bestela []."""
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
        return Morfologia(hitza)
    return _morfologia(hitzak[-1], lexikoa)


def _aditz_izena(lema: str, lexikoa: Lexikoa) -> bool:
    """Lexikoko lema aditz baten izen-forma da (egite → egin, hartze → hartu)? Orduan aditza lehenesten da."""
    return any(lema.endswith(b) and any(lexikoa.aditza(l) for l in _erroak(lema[: -len(b)]))
               for b in _ADITZ_IZEN_BUKAERAK)


def _morfologia(hitza: str, lexikoa: Lexikoa) -> Morfologia:
    gordea = lexikoa._cache.get(hitza)
    if gordea is None:
        gordea = lexikoa._cache[hitza] = _analizatu(hitza, lexikoa)
    return gordea


def _analizatu(hitza: str, lexikoa: Lexikoa) -> Morfologia:
    ikusiak, analisiak = set(), []
    for lema in _JOKATUAK.get(hitza, []):  # zerrenda itxia: lexikoan ez badago ere
        ikusiak.add((lema, ""))
        analisiak.append(Analisia(lema, tuple(lexikoa.kategoriak(lema)) or ("ADI",), "", "jokatua", ()))
    for lema, atzizkia, mota in _hautagaiak(hitza):
        if lema not in lexikoa or (lema, atzizkia) in ikusiak:
            continue
        if mota in ("aditza", "partizipioa") and not lexikoa.aditza(lema):
            continue
        ikusiak.add((lema, atzizkia))
        analisiak.append(Analisia(lema, tuple(lexikoa.kategoriak(lema)), atzizkia, mota,
                                  tuple(osagaiak(lema, lexikoa))))
    analisiak.sort(key=lambda a: (a.mota != "jokatua",
                                  a.mota in ("oina", "izena") and _aditz_izena(a.lema, lexikoa),
                                  -len(a.lema), len(a.atzizkia), _MOTA_ORDENA[a.mota], a.lema, a.atzizkia))
    return Morfologia(hitza, analisiak)


def oinarria_badago(hitza: str, atzizkia: str, lexikoa: Lexikoa) -> bool:
    """`hitza` = oinarria + `atzizkia` da, eta oinarria lexikoan dago (zuzenean, -a lemekin edo aditz-erro
    gisa)? hartzera → har + tzera (hartu) bai; atzera → a + tzera ez."""
    oinarria = hitza[: -len(atzizkia)] if hitza.endswith(atzizkia) else ""
    if len(oinarria) < _OSAGAIA["aurrea_min"]:
        return False
    return (oinarria in lexikoa or oinarria + "a" in lexikoa
            or any(lexikoa.aditza(l) for l in _erroak(oinarria) if l != oinarria))


@dataclass
class Ahaidetasuna:
    lema_bera: bool
    osagai_komuna: str | None  # etxea / jatetxea → "etxe"; pilotaleku / topaleku → "leku"
    atzizki_komuna: str | None  # bi analisien azaleko atzizki berdina ("a")
    hitz_elkartua: bool  # bietako bat elkartua da
    kointzidentzia_grafikoa: bool  # bata bestearen amaieran, baina ahaidetasun morfologikorik gabe
    poto_posiblea: bool  # lema bera, forma desberdina (aviso morfologikoa)
    egoera: str  # "egiaztatua" (biak lexikoan) | "zehaztugabea" (ebidentzia nahikorik ez)
    barne_errepikapena: bool  # benetakoa: lema bera, edo baten lema bestearen osagaia (etxea / jatetxea);
    # bi elkartuk osagai bera izatea (pilotaleku / topaleku) ez


def _barnean(a: str, b: str) -> bool:
    if not a or not b or a == b:
        return False
    laburra, luzea = (a, b) if len(a) < len(b) else (b, a)
    return luzea.endswith(laburra)


def ahaidetasuna(a: str, b: str, lexikoa: Lexikoa) -> Ahaidetasuna:
    """Bi hitzen (edo lerro-amaieren) ahaidetasun lexikoa, morfologiaren arabera."""
    ha, hb = _garbitu(a), _garbitu(b)
    ha, hb = (ha[-1] if ha else ""), (hb[-1] if hb else "")
    ma, mb = _morfologia(ha, lexikoa), _morfologia(hb, lexikoa)
    if not ma.ezaguna or not mb.ezaguna:
        return Ahaidetasuna(False, None, None, False, False, False, "zehaztugabea", False)
    la, lb = ma.analisiak[0], mb.analisiak[0]
    lema_bera = la.lema == lb.lema
    osagai, lema_osagai = None, False
    if not lema_bera:
        if lb.osagaiak and la.lema == lb.osagaiak[-1]:
            osagai, lema_osagai = la.lema, True
        elif la.osagaiak and lb.lema == la.osagaiak[-1]:
            osagai, lema_osagai = lb.lema, True
        elif la.osagaiak and lb.osagaiak and la.osagaiak[-1] == lb.osagaiak[-1]:
            osagai = la.osagaiak[-1]
    atzizkia = la.atzizkia if la.atzizkia and la.atzizkia == lb.atzizkia else None
    kointzidentzia = _barnean(ha, hb) and not lema_bera and osagai is None
    return Ahaidetasuna(lema_bera, osagai, atzizkia, bool(la.osagaiak or lb.osagaiak), kointzidentzia,
                        lema_bera and ha != hb, "egiaztatua", (lema_bera and ha != hb) or lema_osagai)
