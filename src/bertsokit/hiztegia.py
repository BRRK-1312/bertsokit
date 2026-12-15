"""Hiztegiak, alderantzizko errima-bilaketa eta oin-multzoak (0.3.0).

Liburutegiak ez dakar hiztegirik (MIT, arina): `Hiztegia.kargatu(fitxategia)` edo
`Hiztegia.sortu(hitzak)`. FrequencyWords prestatzeko: `tools/hiztegia_prestatu.py`.
Kargatu ondoren, dena lineaz kanpo dabil.

Indizea: errima-gakoa bere bokal-multzorik gabe (gogoa / aroa: azken-aurreko bokala).
Bi hitzek errimatzen badute, sail bera dute; beraz oin-multzo bat sail bakar baten barruan dago.
Sail barruan bateragarritasuna bikoteka egiaztatzen da (ez da iragankorra: hitza / bakoitza / hotza).
"""

from __future__ import annotations

import bisect
import json
from dataclasses import dataclass, field
from typing import Iterable

from .errima import _bat_datoz, aberastasuna, oina
from .neurria import _moldea
from .silabak import Neurketa, _garbitu, silabak as _silabak


@dataclass
class Sarrera:
    hitza: str
    maiztasuna: int
    silabak: int  # silaba naturalak (kargatzean motor honekin kalkulatuak)
    iturria: str
    neurketa: Neurketa = field(repr=False, compare=False)
    gakoa: tuple = field(repr=False, compare=False)


@dataclass
class ErrimaHautagaia:
    hitza: str
    maiztasuna: int
    naturala: int
    gutxienez: int
    gehienez: int
    kostua: int  # lizentzien kostua eskatutako silaba-kopurura iristeko (0 lizentziarik gabe)
    lizentziak: list[str]  # erabilitako lizentzia-motak
    aberastasuna: float  # aberastasuna(bilatutakoa, hitza)


@dataclass
class OinMultzoa:
    oinak: list[str]  # alfabetikoki; azken_oina, emanez gero, azkena
    aberastasuna: float  # bikote guztien aberastasunaren batez bestekoa (balio gordina)
    aberastasun_min: float  # bikoterik txarrena
    kostua: int  # lizentzien kostua guztira
    maiztasuna: int  # maiztasunen batura


def _saila(gakoa: tuple) -> tuple | None:
    """Indize-saila: gakoa bokal-multzorik gabe. Gako hutsak ez du errimatzen."""
    if not gakoa:
        return None
    return ("a",) + gakoa[1:] if len(gakoa) == 4 else gakoa


class Hiztegia:
    """Hitz-zerrenda indexatua. Sarrera bakoitza hitz bakar bat da (minuskulaz, azenturik gabe, ñ gordeta)."""

    def __init__(self, sarrerak: list[Sarrera], metadatuak: dict | None = None):
        self.sarrerak = sarrerak
        self.metadatuak = metadatuak or {}
        self._hitzez = {s.hitza: s for s in sarrerak}
        self._sailak: dict[tuple, list[Sarrera]] = {}
        for s in sarrerak:
            saila = _saila(s.gakoa)
            if saila is not None:
                self._sailak.setdefault(saila, []).append(s)

    @classmethod
    def sortu(cls, hitzak: Iterable, iturria: str = "", metadatuak: dict | None = None) -> "Hiztegia":
        """Hitzetatik: "etxea", ("etxea", 120) edo {"hitza": "etxea", "maiztasuna": 120, "iturria": …}.
        Hitz bakar bat ematen ez dutenak baztertzen dira; errepikatuetan maiztasun handiena."""
        bildu: dict[str, list] = {}
        for h in hitzak:
            if isinstance(h, str):
                testua, maiztasuna, it = h, 0, iturria
            elif isinstance(h, dict):
                testua, maiztasuna, it = h["hitza"], int(h.get("maiztasuna", 0)), h.get("iturria", iturria)
            else:
                testua, maiztasuna, it = h[0], int(h[1]), iturria
            garbia = _garbitu(testua)
            if len(garbia) != 1:
                continue
            hitza = garbia[0]
            if hitza not in bildu:
                bildu[hitza] = [maiztasuna, it]
            elif maiztasuna > bildu[hitza][0]:
                bildu[hitza][0] = maiztasuna
        sarrerak = []
        for hitza, (maiztasuna, it) in bildu.items():
            n = _silabak(hitza)
            sarrerak.append(Sarrera(hitza, maiztasuna, n.naturala, it, n, oina(hitza).gakoa))
        return cls(sarrerak, metadatuak)

    @classmethod
    def irakurri(cls, datuak: dict) -> "Hiztegia":
        """JSON formatua: {"metadatuak": {...}, "sarrerak": [{"hitza", "maiztasuna", "silabak", "iturria"}]}.
        Silabak motor honekin berriz kalkulatzen dira (fitxategikoa informazioa da)."""
        return cls.sortu(datuak["sarrerak"], metadatuak=datuak.get("metadatuak"))

    @classmethod
    def kargatu(cls, bidea: str) -> "Hiztegia":
        with open(bidea, encoding="utf-8") as f:
            return cls.irakurri(json.load(f))

    def datuak(self) -> dict:
        """Gordetzeko formatua (kargatu / irakurri-ren alderantzizkoa)."""
        return {"metadatuak": self.metadatuak,
                "sarrerak": [{"hitza": s.hitza, "maiztasuna": s.maiztasuna, "silabak": s.silabak,
                              "iturria": s.iturria} for s in self.sarrerak]}

    def __len__(self) -> int:
        return len(self.sarrerak)

    def __contains__(self, hitza: str) -> bool:
        return self.sarrera(hitza) is not None

    def sarrera(self, hitza: str) -> Sarrera | None:
        garbia = _garbitu(hitza)
        return self._hitzez.get(garbia[0]) if len(garbia) == 1 else None

    def _saila(self, gakoa: tuple) -> list[Sarrera]:
        saila = _saila(gakoa)
        return self._sailak.get(saila, []) if saila is not None else []


def _silaba_egokitzea(s: Sarrera, helburua: int | None, lizentziak: bool,
                      gehienez: int | None = None) -> tuple[int, list[str]] | None:
    """(kostua, lizentziak) silaba-baldintza betetzen bada, bestela None.
    helburua: zehatza. gehienez: naturala ≤ gehienez (edo lizentziekin iritsi)."""
    n = s.neurketa
    if helburua is None and gehienez is not None:
        if n.naturala <= gehienez:
            return 0, []
        helburua = gehienez if lizentziak else None
        if helburua is None:
            return None
    if helburua is None:
        return 0, []
    if not lizentziak:
        return (0, []) if n.naturala == helburua else None
    aukera = n.lortu(helburua)
    if aukera is None:
        return None
    return aukera.kostua, [b.mota for b in aukera.batuak] + ["diptongo_haustea"] * len(aukera.hautsiak)


def errimak_bilatu(hitza: str, hiztegia: Hiztegia, *, silabak: int | None = None, lizentziak: bool = False,
                   aberastasuna_min: float = 0, top_k: int | None = None) -> list[ErrimaHautagaia]:
    """Hiztegian `hitza`-rekin errimatzen duten hitzak (hitza bera kanpo: potoa).

    silabak=None: murrizketarik ez. lizentziak=False: silaba natural zehatzak; True: lizentziekin
    iristen bada (kostua eta lizentziak emaitzan). Ordena: kostu txikiena, aberastasun handiena,
    maiztasun handiena, alfabetikoa.
    """
    o = oina(hitza)
    emaitzak = []
    for s in hiztegia._saila(o.gakoa):
        if s.hitza == o.hitza or not _bat_datoz(o.gakoa, s.gakoa):
            continue
        egokitzea = _silaba_egokitzea(s, silabak, lizentziak)
        if egokitzea is None:
            continue
        ab = aberastasuna(o.hitza, s.hitza)
        if ab < aberastasuna_min:
            continue
        n = s.neurketa
        emaitzak.append(ErrimaHautagaia(s.hitza, s.maiztasuna, n.naturala, n.gutxienez, n.gehienez,
                                        egokitzea[0], egokitzea[1], ab))
    emaitzak.sort(key=lambda e: (e.kostua, -e.aberastasuna, -e.maiztasuna, e.hitza))
    return emaitzak[:top_k] if top_k is not None else emaitzak


def oinak_sortu(hitzak, neurria: str, *, azken_oina: str | None = None, silabak: int | None = None,
                lizentziak: bool = False, top_k: int = 10, hautagai_muga: int | None = 200) -> list[OinMultzoa]:
    """Oin-multzo bateragarriak: bikote guztiek errimatzen dute, potorik gabe.

    hitzak: Hiztegia edo hitz-zerrenda. Oin kopurua neurritik (puntuak). Silabak: silabak=None bada,
    oin bakoitzak puntuaren lerro laburrean sartu behar du (naturala ≤ laburra; lizentziak=True: iristen
    bada); bestela errimak_bilatu() bezala. azken_oina (aukerakoa, zerrendatik kanpokoa izan daiteke):
    multzo guztiak harekin amaitzen dira. hautagai_muga: sail bakoitzeko hautagai onenak bakarrik
    (kostua, maiztasuna, alfabetoa), bilaketa mugatzeko. Bilaketa zehatza (adarkatu eta mugatu).

    Ordena: aberastasun-batezbesteko handiena, bikoterik txarrena onena, kostu txikiena,
    maiztasun handiena, alfabetikoa.
    """
    hiztegia = hitzak if isinstance(hitzak, Hiztegia) else Hiztegia.sortu(hitzak)
    puntuak, (_luzea, laburra) = _moldea(neurria)
    if puntuak < 2:
        raise ValueError("oinak_sortu: gutxienez bi puntu behar dira")

    def egokitu(s: Sarrera):
        if silabak is not None:
            return _silaba_egokitzea(s, silabak, lizentziak)
        return _silaba_egokitzea(s, None, lizentziak, gehienez=laburra)

    aingura = None
    if azken_oina is not None:
        aingura = hiztegia.sarrera(azken_oina)
        if aingura is None:  # zerrendatik kanpokoa: maiztasuna 0
            kanpokoa = Hiztegia.sortu([azken_oina]).sarrerak
            aingura = kanpokoa[0] if kanpokoa else None
        if aingura is None or not aingura.gakoa:
            raise ValueError(f"azken_oina ez da baliozko hitz bat: {azken_oina!r}")
        a_egokitzea = egokitu(aingura)
        if a_egokitzea is None:
            raise ValueError(f"azken_oina ez da sartzen eskatutako silabetan: {azken_oina!r}")
        sailak = [hiztegia._saila(aingura.gakoa)]
    else:
        sailak = [hiztegia._sailak[k] for k in sorted(hiztegia._sailak, key=repr)]

    onenak: list[tuple] = []  # (gakoa, OinMultzoa), ordenatuta
    for saila in sailak:
        hautagaiak = []
        for s in saila:
            if aingura is not None and (s.hitza == aingura.hitza or not _bat_datoz(aingura.gakoa, s.gakoa)):
                continue
            e = egokitu(s)
            if e is not None:
                hautagaiak.append((s, e[0]))
        hautagaiak.sort(key=lambda x: (x[1], -x[0].maiztasuna, x[0].hitza))
        if hautagai_muga is not None:
            hautagaiak = hautagaiak[:hautagai_muga]
        _bilatu(hautagaiak, aingura, a_egokitzea[0] if aingura else 0, puntuak, top_k, onenak)
    return [m for _, m in onenak]


def _bilatu(hautagaiak, aingura, aingura_kostua, k, top_k, onenak) -> None:
    """Adarkatu eta mugatu sail bakar batean. `onenak` lekuan eguneratzen da (top_k)."""
    behar = k - (1 if aingura else 0)
    if len(hautagaiak) < behar or top_k <= 0:
        return
    n = len(hautagaiak)
    hitzak = [s.hitza for s, _ in hautagaiak]
    w = [[None] * n for _ in range(n)]  # bikoteen aberastasuna; None = ez dute errimatzen
    for i in range(n):
        for j in range(i + 1, n):
            if _bat_datoz(hautagaiak[i][0].gakoa, hautagaiak[j][0].gakoa):
                w[i][j] = w[j][i] = aberastasuna(hitzak[i], hitzak[j])
    wa = [aberastasuna(hitzak[i], aingura.hitza) for i in range(n)] if aingura else None
    maxw = []
    for i in range(n):
        balioak = [x for x in w[i] if x is not None] + ([wa[i]] if aingura else [])
        maxw.append(max(balioak) if balioak else -1.0)
    # maxw beheranzko ordenan: hurrengo hautagaien bikote guztiak ≤ maxw[hurrengoa]
    ordena = sorted(range(n), key=lambda i: (-maxw[i], hautagaiak[i][1], -hautagaiak[i][0].maiztasuna, hitzak[i]))
    bikoteak = k * (k - 1) // 2

    def gakoa(aukeratuak, batura, minimoa, kostua, maiztasuna):
        oinak = sorted(hitzak[i] for i in aukeratuak) + ([aingura.hitza] if aingura else [])
        return (-(batura / bikoteak), -minimoa, kostua, -maiztasuna, tuple(oinak)), oinak

    def sakondu(p, aukeratuak, batura, minimoa, kostua, maiztasuna, eginak):
        if len(aukeratuak) == behar:
            g, oinak = gakoa(aukeratuak, batura, minimoa, kostua, maiztasuna)
            if len(onenak) < top_k or g < onenak[-1][0]:
                bisect.insort(onenak, (g, OinMultzoa(oinak, batura / bikoteak, minimoa, kostua, maiztasuna)))
                if len(onenak) > top_k:
                    onenak.pop()
            return
        for q in range(p, n):
            if n - q < behar - len(aukeratuak):
                return
            i = ordena[q]
            if maxw[i] < 0:
                return
            # muga: falta diren bikote guztiak ≤ maxw[i] (ordena beheranzkoa)
            if len(onenak) == top_k and (batura + (bikoteak - eginak) * maxw[i]) / bikoteak < -onenak[-1][0][0]:
                return
            balioak = [w[i][j] for j in aukeratuak]
            if any(x is None for x in balioak):
                continue
            if aingura:
                balioak.append(wa[i])
            s, kostu_i = hautagaiak[i]
            sakondu(q + 1, aukeratuak + [i], batura + sum(balioak), min([minimoa] + balioak),
                    kostua + kostu_i, maiztasuna + s.maiztasuna, eginak + len(balioak))

    hasiera_kostua = aingura_kostua
    hasiera_maiztasuna = aingura.maiztasuna if aingura else 0
    sakondu(0, [], 0.0, float("inf"), hasiera_kostua, hasiera_maiztasuna, 0)
