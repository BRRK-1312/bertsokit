"""Bertso batek neurri bat betetzen duen egiaztatu (epaitzeko irizpideak, 3. eta 4. atalak).

Estrofa bat N puntuz osatzen da; puntu bakoitza bi lerrok: handikoetan 10/8,
txikikoetan 7/6 (3.1), berdinetan 8/8 (BDB: "Hamaseiko berdina"). Puntu bakoitzaren amaierak errimatu behar du (4.1).
Handikoen 10eko lerroek etena dute 5/5 (EKE, ahozkoliteratura.eus); doinuaren araberakoa denez (3.4),
abisu gisa ematen da, ez akats gisa.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .errima import ErrimaEmaitza, errimak
from .silabak import Aukera, Neurketa, _puskatuta, _zifrak_ditu, silabak

MOLDEAK = {"handia": (10, 8), "txikia": (7, 6), "berdina": (8, 8)}
IZENAK = {"kopla": 2, "lauko": 2, "zortziko": 4, "hamarreko": 5, "hamabiko": 6,
          "hamalauko": 7, "hamaseiko": 8}
ZENBAKIAK = {"bi": 2, "hiru": 3, "lau": 4, "bost": 5, "sei": 6, "zazpi": 7, "zortzi": 8,
             "bederatzi": 9, "hamar": 10, "hamaika": 11, "hamabi": 12}


@dataclass
class Lerroa:
    testua: str
    helburua: int
    neurketa: Neurketa
    aukera: Aukera | None  # None = ezin da helburura iritsi


@dataclass
class Akatsa:
    mota: str  # lerro_kopurua | silabak | zenbakiak | puskatuta | errima | gatazka | potoa
    lerroak: tuple[int, ...]  # 1etik hasita; lerro_kopurua-n hutsik
    mezua: str


@dataclass
class Diagnosia:
    neurria: str
    ondo: bool
    lerroak: list[Lerroa]
    errima: ErrimaEmaitza
    kostua: int  # erabilitako lizentziak (sinalefak…)
    akatsak: list[str] = field(default_factory=list)
    oharrak: list[str] = field(default_factory=list)  # abisuak: ez dute `ondo` aldatzen
    akats_egituratuak: list[Akatsa] = field(default_factory=list)

    @property
    def akats_kopurua(self) -> int:
        """Akats formalak, potoak kanpo: lerro bakoitzak akats bakarra (mezu eratorriak ez dira bikoizten)."""
        gakoak = {("lerroa", a.lerroak) if a.mota in _LERRO_AKATSAK else (a.mota, a.lerroak)
                  for a in self.akats_egituratuak if a.mota != "potoa"}
        return len(gakoak)

    def lerro_akatsa(self, i: int) -> bool:
        """i. lerroak (1etik) akats formalen bat du (silabak, zenbakiak, puskatuta)?"""
        return any(a.mota in _LERRO_AKATSAK and a.lerroak == (i,) for a in self.akats_egituratuak)


_LERRO_AKATSAK = ("silabak", "zenbakiak", "puskatuta")


def _moldea(izena: str) -> tuple[int, tuple[int, int]]:
    """'zortziko txikia', 'hamarreko handia', '6 puntuko handia'… → (puntuak, (luzea, laburra))."""
    hitzak = izena.lower().split()
    if len(hitzak) < 2 or hitzak[-1] not in MOLDEAK:
        raise ValueError(f"Neurri ezezaguna: {izena!r}")
    m = re.fullmatch(r"(\w+) puntuko", " ".join(hitzak[:-1]))
    if m:
        puntuak = int(m.group(1)) if m.group(1).isdigit() else ZENBAKIAK.get(m.group(1))
    else:
        puntuak = IZENAK.get(" ".join(hitzak[:-1]))
    if not puntuak:
        raise ValueError(f"Neurri ezezaguna: {izena!r}")
    return puntuak, MOLDEAK[hitzak[-1]]


def _etena_dago(testua: str, ezkerra: int, eskuina: int, **kw) -> bool:
    """Lerroa hitz-muga batean bana daiteke ezkerra/eskuina silabatan?"""
    hitzak = testua.split()
    return any(silabak(" ".join(hitzak[:k]), **kw).lortu(ezkerra)
               and silabak(" ".join(hitzak[k:]), **kw).lortu(eskuina)
               for k in range(1, len(hitzak)))


def _bukaera(o) -> str:
    return f"{o.aurrekoa} {o.hitza}" if o.aurrekoa else o.hitza


def neurria(bertsoa: str, izena: str, *, h: str = "isila", zorrotza: bool = False, lexikoa=None) -> Diagnosia:
    """Bertsoa (lerro bat lerro-erdi bakoitzeko) `izena` neurrian dagoen egiaztatu.

    `lexikoa` (aukerakoa, 0.4.0): abisu morfologikoak (lema bera egiaztatua, elkartu egiaztatua) eta atzizki-errepikapena
    morfologikoki egiaztatuta. Ez du `ondo` aldatzen."""
    puntuak, (luzea, laburra) = _moldea(izena)
    testuak = [l.strip() for l in bertsoa.strip().splitlines() if l.strip()]
    akatsak: list[Akatsa] = []
    oharrak: list[str] = []
    if len(testuak) != 2 * puntuak:
        akatsak.append(Akatsa("lerro_kopurua", (), f"{2 * puntuak} lerro behar dira, {len(testuak)} daude"))

    lerroak = []
    for i, testua in enumerate(testuak):
        helburua = luzea if i % 2 == 0 else laburra
        n = silabak(testua, h=h, zorrotza=zorrotza)
        aukera = n.lortu(helburua)
        lerroak.append(Lerroa(testua, helburua, n, aukera))
        zenbakiak = _zifrak_ditu(testua)
        if zenbakiak:  # ezin da neurtu: behin-behineko kontaketak ez du akats gehigarririk sortzen
            akatsak.append(Akatsa("zenbakiak", (i + 1,), f"{i + 1}. lerroa: zenbakiak letraz idatzi behar dira"))
        elif aukera is None:
            akatsak.append(Akatsa("silabak", (i + 1,),
                                  f"{i + 1}. lerroa: {helburua} silaba behar, {n.gutxienez}–{n.gehienez} ditu"))
        if aukera and not zenbakiak and helburua == 10 and not _etena_dago(testua, 5, 5, h=h, zorrotza=zorrotza):
            oharrak.append(f"{i + 1}. lerroa: ez dago etenik 5/5 (hitz baten erdian)")
        oharrak += [f"{i + 1}. lerroa: {o}" for o in n.oharrak if not (zenbakiak and o.startswith("zenbakiak"))]
        if _puskatuta(testua):
            akatsak.append(Akatsa("puskatuta", (i + 1,), f"{i + 1}. lerroa: hitza puskatuta lerro-amaieran (3.9)"))

    errima = errimak(testuak[1::2], lexikoa)
    for j in errima.okerrak:
        akatsak.append(Akatsa("errima", (2 * j + 2,),
                              f"{2 * j + 2}. lerroa: ez du errimatzen ({errima.oinak[j].hitza})"))
    for a, b in errima.gatazkak:
        akatsak.append(Akatsa("gatazka", (2 * a + 2, 2 * b + 2),
                              f"{2 * a + 2}. eta {2 * b + 2}. lerroek ez dute elkarrekin errimatzen "
                              f"({errima.oinak[a].hitza} / {errima.oinak[b].hitza})"))
    for a, b in errima.potoak:
        akatsak.append(Akatsa("potoa", (2 * a + 2, 2 * b + 2),
                              f"poto posiblea: {errima.oinak[a].hitza} ({2 * a + 2}. eta {2 * b + 2}. lerroak)"))
    for atzizkia, kideak in errima.atzizki_errepikapenak:  # kalitate-abisua (0.3.1): ez du `ondo` aldatzen
        oharrak.append(f"atzizki bera {len(kideak)} oinetan (-{atzizkia}): "
                       + " / ".join(errima.oinak[k].hitza for k in kideak))
    if lexikoa is not None:  # abisu morfologikoak (0.4.0): errimatzen duten eta poto ez diren bikoteetan
        from .errima import _bat_datoz
        from .morfologia import ahaidetasuna
        o = errima.oinak
        for a in range(len(o)):
            for b in range(a + 1, len(o)):
                if (a, b) in errima.potoak or not _bat_datoz(o[a].gakoa, o[b].gakoa):
                    continue
                ah = ahaidetasuna(o[a].lerroa, o[b].lerroa, lexikoa)  # lerro osoa: laguntzaileak (4.11)
                lerroak_ = f"{2 * a + 2}. eta {2 * b + 2}. lerroak"
                bikotea = f"{_bukaera(o[a])} / {_bukaera(o[b])}"
                if ah.abisua and ah.erlazioa == "lema_bera":
                    oharrak.append(f"{lerroak_}: lema bera, {ah.lema} ({bikotea})")
                elif ah.abisua and ah.erlazioa == "elkartu_egiaztatua":
                    oharrak.append(f"{lerroak_}: osagai errepikatua, {ah.lema} ({bikotea})")
                elif ah.abisua and ah.erlazioa == "aldaera":
                    oharrak.append(f"{lerroak_}: aldaera bera, {ah.lema} ({bikotea})")

    kostua = sum(l.aukera.kostua for l in lerroak if l.aukera)
    return Diagnosia(izena, not akatsak, lerroak, errima, kostua, [a.mezua for a in akatsak], oharrak, akatsak)
