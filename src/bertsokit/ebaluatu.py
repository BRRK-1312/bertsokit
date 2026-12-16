"""Bertsoen ebaluazio mailakatua (0.2.0; 0.2.1ean zuzendua).

`neurria()` balidatzaile formala da (ondo / akatsak). `ebaluatu()`-k puntuazio azalgarri eta
lerroz lerro banagarria ematen du, bertso-eskolarako (0–100) eta IArako (`saria`, 0–1).
Pisuak eta zigorrak `data/arauak.json`-en daude ("ebaluazioa"), balio esperimentalak dira.

Dimentsioak (0–100):
- neurria: espero diren lerroetatik (2 × puntuak) zuzenak direnen ehunekoa, lerro kopuru handienaren
  gainean (soberako lerroek ere zigortzen dute). Lerro bat zuzena da helburura irits badaiteke eta
  lerro-akatsik ez badu (zenbakiak, hitz puskatua).
- errima: erreferentziarekin eta elkarren artean errimatzen duten oinen ehunekoa.
- naturaltasuna: neurtutako lerroen batez bestekoa; lerro bakoitza 100 · max(0, 1 − Z / eskala),
  Z = lizentzia bakoitzaren zigorra + pilaketa-zigorra lehenengoaz gaindiko lizentzia bakoitzeko.
- aberastasuna: oin-bikote guztien aberastasunaren batez bestekoa (gehienezkoa = 100), ordenarekiko
  independentea; potoa diren edo errimatzen ez duten bikoteek 0; bi oin baino gutxiago → 0.
  0.3.1: bikote bakoitza × atzizki-errepikapenaren faktorea (atzizki bera duten oin kopurua
  ahapaldian). Barne-errepikapena ez (bilaketan bakarrik, analisi morfologikoa arte).
- etena: 10eko lerroetan 5/5 etena dutenen ehunekoa (10eko lerrorik ez badago, ez da kontuan hartzen
  eta pisuak berrnormalizatzen dira).
Puntuazioa = dimentsioen batez besteko haztatua × akats_faktorea^(akats kopurua)
× poto_faktorea^(poto kopurua). Oin bera hiru aldiz agertzeak bi errepikapen balio ditu; potoak ez dira
akats gisa berriz zenbatzen, eta lerro bakoitzak akats bakarra zenbatzen du. Bermea: `ondo` ez bada,
puntuazioa ≤ ondo_gabeko_muga (99), beraz saria < 1.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .errima import _atzizki_komuna, _atzizki_kopurua, _doitu
from .errima import aberastasuna as _aberastasuna
from .neurria import Diagnosia, _etena_dago, _moldea, neurria
from .silabak import _ARAUAK

_E = _ARAUAK["ebaluazioa"]
_PISUAK = _E["pisuak"]
_ZIGORRAK = _E["lizentzia_zigorrak"]
_DIMENTSIOAK = ("neurria", "errima", "naturaltasuna", "aberastasuna", "etena")


@dataclass
class LerroEbaluazioa:
    testua: str
    helburua: int
    silabak: int  # kontaketa naturala
    lortua: bool  # helburura irits daiteke eta lerro-akatsik ez (zenbakiak, hitz puskatua)
    kostua: int  # erabilitako lizentzien kostua (lortua bada)
    lizentziak: list[str]  # erabilitako lizentzia-motak
    naturaltasuna: float | None  # 0–100 (lortua ez bada, None)
    etena: bool | None  # 10eko lerroetan bakarrik


@dataclass
class Ebaluazioa:
    ondo: bool  # neurria()-ren erabakia
    puntuazioa: float  # 0–100
    neurria: float
    errima: float
    naturaltasuna: float
    aberastasuna: float
    etena: float | None
    akats_kopurua: int  # akats formalak, potoak kanpo
    poto_kopurua: int
    potoak: list[tuple[int, int]]
    kostua: int
    akatsak: list[str]
    oharrak: list[str]
    lerroak: list[LerroEbaluazioa]
    diagnosia: Diagnosia = field(repr=False)

    @property
    def saria(self) -> float:
        """Puntuazioa 0–1 eskalan (IArako saria eta hautagaien hautaketarako)."""
        return self.puntuazioa / 100


def _lerro_naturaltasuna(lizentziak: list[str]) -> float:
    zigorra = 0.0
    for mota in lizentziak:
        zigorra += _ZIGORRAK[mota]
    if len(lizentziak) > 1:
        zigorra += _E["pilaketa_zigorra"] * (len(lizentziak) - 1)
    return 100 * max(0.0, 1 - zigorra / _E["naturaltasun_eskala"])


def _poto_kopurua(potoak: list[tuple[int, int]]) -> int:
    """Errepikapenak, ez bikoteak: oin bera hiru aldiz = bi errepikapen (osagai bakoitzeko n − 1)."""
    gurasoa: dict[int, int] = {}

    def bilatu(x: int) -> int:
        while gurasoa.setdefault(x, x) != x:
            x = gurasoa[x]
        return x

    for a, b in potoak:
        gurasoa[bilatu(a)] = bilatu(b)
    taldeak: dict[int, int] = {}
    for x in list(gurasoa):
        erroa = bilatu(x)
        taldeak[erroa] = taldeak.get(erroa, 0) + 1
    return sum(n - 1 for n in taldeak.values())


def _batez_bestekoa(balioak: list[float]) -> float:
    guztira = 0.0
    for b in balioak:
        guztira += b
    return guztira / len(balioak) if balioak else 0.0


def ebaluatu(bertsoa: str, izena: str, *, h: str = "isila", zorrotza: bool = False) -> Ebaluazioa:
    """Bertsoa `izena` neurrian ebaluatu: puntuazio mailakatua (0–100), dimentsioka eta lerroz lerro."""
    d = neurria(bertsoa, izena, h=h, zorrotza=zorrotza)
    puntuak, _ = _moldea(izena)

    lerroak: list[LerroEbaluazioa] = []
    for i, l in enumerate(d.lerroak, 1):
        lortua = l.aukera is not None and not d.lerro_akatsa(i)
        if lortua:
            lizentziak = [b.mota for b in l.aukera.batuak] + ["diptongo_haustea"] * len(l.aukera.hautsiak)
            naturaltasuna: float | None = _lerro_naturaltasuna(lizentziak)
            kostua = l.aukera.kostua
        else:
            lizentziak, naturaltasuna, kostua = [], None, 0
        etena = _etena_dago(l.testua, 5, 5, h=h, zorrotza=zorrotza) if l.helburua == 10 and lortua else None
        lerroak.append(LerroEbaluazioa(l.testua, l.helburua, l.neurketa.naturala, lortua,
                                       kostua, lizentziak, naturaltasuna, etena))

    # Neurria eta errima (lerro/oin kopuru okerra ere zigortzen da)
    esperoak = 2 * puntuak
    neurria_p = 100 * sum(l.lortua for l in lerroak[:esperoak]) / max(esperoak, len(lerroak))
    e = d.errima
    gatazkan = {i for bikotea in e.gatazkak for i in bikotea}
    onak = sum(1 for i in range(len(e.oinak)) if i not in e.okerrak and i not in gatazkan)
    errima_p = 100 * onak / max(len(e.oinak), puntuak)

    naturaltasuna_p = _batez_bestekoa([l.naturaltasuna for l in lerroak if l.naturaltasuna is not None])

    potoak = set(e.potoak)
    aberastasunak = []
    oin_hitzak = [o.hitza for o in e.oinak]
    for i in range(len(e.oinak)):
        for j in range(i + 1, len(e.oinak)):
            if (i, j) in potoak:
                aberastasunak.append(0.0)  # errima errepikatua ez da saritzen
            else:  # errimatzen ez badute, 0; atzizki-errepikapena doituta (0.3.1)
                balioa = _aberastasuna(e.oinak[i].lerroa, e.oinak[j].lerroa)
                hi, hj = e.oinak[i].hitza, e.oinak[j].hitza
                doit = _doitu(hi, hj, balioa, _atzizki_kopurua(oin_hitzak, _atzizki_komuna(hi, hj)),
                              barnea=False, potoa=False)  # potoak goian (errimak(), 4.11)
                aberastasunak.append(100 * min(1.0, balioa / _E["aberastasun_gehienezkoa"]) * doit.faktorea)
    aberastasuna_p = _batez_bestekoa(aberastasunak)

    etenak = [l.etena for l in lerroak if l.etena is not None]
    etena_p = 100 * sum(etenak) / len(etenak) if etenak else None

    balioak = {"neurria": neurria_p, "errima": errima_p, "naturaltasuna": naturaltasuna_p,
               "aberastasuna": aberastasuna_p, "etena": etena_p}
    haztatua = pisuak = 0.0
    for dim in _DIMENTSIOAK:
        if balioak[dim] is not None:
            haztatua += _PISUAK[dim] * balioak[dim]
            pisuak += _PISUAK[dim]
    oinarria = haztatua / pisuak

    akats_kopurua = d.akats_kopurua
    poto_kopurua = _poto_kopurua(e.potoak)
    puntuazioa = oinarria
    for _ in range(akats_kopurua):
        puntuazioa *= _E["akats_faktorea"]
    for _ in range(poto_kopurua):
        puntuazioa *= _E["poto_faktorea"]
    if not d.ondo:  # bermea: akats formala duen bertsoak ez du inoiz saria = 1 lortzen
        puntuazioa = min(puntuazioa, _E["ondo_gabeko_muga"])

    return Ebaluazioa(d.ondo, puntuazioa, neurria_p, errima_p, naturaltasuna_p, aberastasuna_p, etena_p,
                      akats_kopurua, poto_kopurua, list(e.potoak), d.kostua, d.akatsak, d.oharrak, lerroak, d)


@dataclass
class Hautagaia:
    testua: str
    indizea: int  # jatorrizko zerrendako posizioa
    ebaluazioa: Ebaluazioa


def _normalizatu(testua: str) -> str:
    return "\n".join(" ".join(l.split()) for l in testua.strip().splitlines() if l.strip())


def sailkatu(hautagaiak: list[str], izena: str, *, top_k: int | None = None, ondo_bakarrik: bool = False,
             errepikatuak_kendu: bool = False, ondo_lehenetsi: bool = True, h: str = "isila",
             zorrotza: bool = False) -> list[Hautagaia]:
    """Hautagai-bertsoak ebaluatu eta ordenatu (onenetik txarrenera), modu egonkor eta deterministan.

    `ondo_lehenetsi` (lehenetsia): bertso formalki zuzenak lehenengo; ordenari bakarrik eragiten dio,
    ez puntuazioari. Ondoren puntuazio handiagoa; berdinketan: poto gutxiago, naturaltasun handiagoa, aberastasun handiagoa, kostu txikiagoa,
    jatorrizko ordena.
    """
    emaitzak: list[Hautagaia] = []
    ikusiak: set[str] = set()
    for i, testua in enumerate(hautagaiak):
        if errepikatuak_kendu:
            gakoa = _normalizatu(testua)
            if gakoa in ikusiak:
                continue
            ikusiak.add(gakoa)
        ev = ebaluatu(testua, izena, h=h, zorrotza=zorrotza)
        if ondo_bakarrik and not ev.ondo:
            continue
        emaitzak.append(Hautagaia(testua, i, ev))
    emaitzak.sort(key=lambda x: (ondo_lehenetsi and not x.ebaluazioa.ondo, -x.ebaluazioa.puntuazioa, x.ebaluazioa.poto_kopurua,
                                 -x.ebaluazioa.naturaltasuna, -x.ebaluazioa.aberastasuna,
                                 x.ebaluazioa.kostua, x.indizea))
    return emaitzak if top_k is None else emaitzak[:top_k]
