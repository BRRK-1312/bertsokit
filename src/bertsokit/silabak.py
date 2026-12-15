"""Bertso-lerroen silabak zenbatu.

Arauak (Bertsozaleren epaitzeko irizpideak, 3. atala):
- Hitz barruan diptongoa ez da hausten (3.10, "ga-ur"); BDBn agertzen denez
  (ba-i-na), lizentzia garestia da (diptongo_haustea). `zorrotza=True`: debekatua.
- Hiatoa ahozko lizentzia gisa labur daiteke, kostu batekin (2.1 eta 3.10; BDBn
  oso ohikoa): goranzko diptongoak (mediatiko), ea/oa → ia/ua (egunean, joan)
  eta bokal berdinak (lehen → len, urteetan). `zorrotza=True`: lizentzia horiek gabe.
- Hitzen artean sinalefa lizentzia da, "bere neurrian" (3.6): kostua du.
- 'h' isila edo aspiratua izan daiteke (3.5); aspiratua bada, sinalefa eragozten du.
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field
from importlib import resources

_ARAUAK = json.loads(resources.files("bertsokit").joinpath("data/arauak.json").read_text("utf-8"))
_BOKALAK = set(_ARAUAK["bokalak"])
_DIPTONGOAK = set(_ARAUAK["diptongoak"])
_GORANZKOAK = set(_ARAUAK["goranzko_diptongoak"])
_IGOERAK = set(_ARAUAK["ahozko_igoerak"])
_KOSTUAK = _ARAUAK["kostuak"]
# Lizentzia bakoitzaren naturaltasun-zigorra, pilaketa barne (berdinketak hausteko)
_ZIGORRA = {mota: z + _ARAUAK["ebaluazioa"]["pilaketa_zigorra"]
            for mota, z in _ARAUAK["ebaluazioa"]["lizentzia_zigorrak"].items()}


def _hiato_mota(bikotea: str) -> str | None:
    if bikotea[0] == bikotea[1]:
        return "bokal_berdinak"
    if bikotea in _GORANZKOAK:
        return "goranzko_diptongoa"
    if bikotea in _IGOERAK:
        return "ahozko_igoera"
    return None


@dataclass(frozen=True)
class Lotura:
    """Bi bokalen arteko gune bat, non bertsolariak silabak batu edo bereizi ditzakeen."""

    mota: str  # "sinalefa" | "goranzko_diptongoa" | "ahozko_igoera" | "bokal_berdinak" | "diptongoa"
    kostua: int  # batzeko kostua
    etiketa: str  # adib. "zure‿etxea", "jainko‿a"
    banatze_kostua: int = 0  # bereizteko kostua (diptongoa: diptongo_haustea)


@dataclass(frozen=True)
class Aukera:
    silabak: int
    kostua: int
    batuak: tuple[Lotura, ...]  # erabilitako batze-lizentziak
    hautsiak: tuple[Lotura, ...] = ()  # hautsitako diptongoak


@dataclass
class Neurketa:
    testua: str
    loturak: list[Lotura]
    aukerak: dict[int, Aukera]  # silaba-kopurua -> aukerarik merkeena
    oharrak: list[str] = field(default_factory=list)

    @property
    def naturala(self) -> int:
        """Aukerarik merkeena (berdinketan, silaba gehien dituena): lizentziarik gabekoa."""
        return min(self.aukerak.values(), key=lambda a: (a.kostua, -a.silabak)).silabak

    @property
    def gutxienez(self) -> int:
        return min(self.aukerak)

    @property
    def gehienez(self) -> int:
        return max(self.aukerak)

    def lortu(self, helburua: int) -> Aukera | None:
        """Helburuko silaba-kopurura iristeko modurik merkeena, edo None."""
        return self.aukerak.get(helburua)


def _zifrak_ditu(testua: str) -> bool:
    """Unicode-ko edozein zenbaki-karaktere (N kategoria): 2, ２, ٢, ², ½…"""
    return any(unicodedata.category(k)[0] == "N" for k in testua)


def _puskatuta(testua: str) -> bool:
    """Lerroa letra bati itsatsitako marratxoz amaitzen da (azkeneko puntuazioa eta zuriuneak kenduta)?
    Marratxoak: Pd kategoria osoa (-, ‐, ‑, –, —…) eta marratxo biguna (U+00AD). "hartu —" ez da puskatua."""
    k = list(unicodedata.normalize("NFC", testua))
    while k and (k[-1].isspace() or (unicodedata.category(k[-1])[0] == "P" and unicodedata.category(k[-1]) != "Pd")):
        k.pop()
    return (len(k) >= 2 and (unicodedata.category(k[-1]) == "Pd" or k[-1] == "\u00ad")
            and unicodedata.category(k[-2])[0] == "L")


def _garbitu(testua: str) -> list[str]:
    testua = unicodedata.normalize("NFC", testua)  # ñ deskonposatua (n + ◌̃) → ñ
    testua = unicodedata.normalize("NFD", testua.lower().replace("ñ", "\x00"))
    testua = "".join(k for k in testua if not unicodedata.combining(k)).replace("\x00", "ñ")
    return re.findall(r"[a-zñ]+", testua)  # ñ kontsonante propioa da (andereño, Iñaki)


def silabak(lerroa: str, *, h: str = "isila", zorrotza: bool = False) -> Neurketa:
    """Bertso-lerro baten silabak neurtu.

    Itzultzen du `Neurketa`: kontaketa naturala, lortu daitezkeen kopuruak
    eta bakoitzerako behar diren sinalefak.
    """
    if h not in ("isila", "aspiratua"):
        raise ValueError("h: 'isila' edo 'aspiratua'")
    hitzak = _garbitu(lerroa)
    oharrak = ["zenbakiak: letraz idatzi neurtzeko"] if _zifrak_ditu(lerroa) else []

    oinarria = 0  # silaba finkoak
    loturak: list[Lotura] = []
    for i, hitza in enumerate(hitzak):
        # Hitz barruko bokal-segidak ('h' isilak ez ditu bereizten)
        for m in re.finditer(r"[aeiou](?:h?[aeiou])*", hitza):
            segida = m.group()
            oinarria += 1
            # (bikotea, tartean h dagoen, bigarren bokalaren posizioa hitzean)
            bikoteak = [(segida[j - 1] + segida[j], False, j) if segida[j - 1] != "h" else
                        (segida[j - 2] + segida[j], True, j)
                        for j in range(1, len(segida)) if segida[j] != "h"]
            for bikotea, h_tartean, j in bikoteak:
                h_eten = h_tartean and h == "aspiratua"  # h isila: nahi = "nai" (3.5)
                posizioa = m.start() + j
                if bikotea in _DIPTONGOAK and not h_eten:
                    if zorrotza:
                        continue  # diptongoa: beti silaba bat (3.10)
                    oinarria += 1  # diptongoa: silaba bat, edo hautsi kostu handiz
                    loturak.append(Lotura("diptongoa", 0, hitza[:posizioa] + "‿" + hitza[posizioa:],
                                          _KOSTUAK["diptongo_haustea"]))
                    continue
                oinarria += 1  # hiatoa: bi silaba, edo laburtu lizentziaz
                mota = _hiato_mota(bikotea)
                if mota and not zorrotza and not h_eten:
                    loturak.append(Lotura(mota, _KOSTUAK[mota], hitza[:posizioa] + "‿" + hitza[posizioa:]))
        # Hitzen arteko sinalefa
        if i + 1 < len(hitzak):
            hurrengoa = hitzak[i + 1]
            hasiera = hurrengoa[1:] if (h == "isila" and hurrengoa[0] == "h") else hurrengoa
            if hitza[-1] in _BOKALAK and hasiera and hasiera[0] in _BOKALAK:
                loturak.append(Lotura("sinalefa", _KOSTUAK["sinalefa"], f"{hitza}‿{hurrengoa}"))

    # Batze-kopuru bakoitzerako aukerarik onena: lotura bakoitza batu ala bereizi.
    # Irizpideak: (1) kostu metriko txikiena, (2) naturaltasun-zigor txikiena (ebaluazioaren pisuak;
    # lizentzia bakoitzak bere zigorra + pilaketa-zigorra, gehigarria), (3) lizentzia gutxien,
    # (4) ordena determinista (lehenengoa).
    _Egoera = tuple[int, float, int, tuple[Lotura, ...], tuple[Lotura, ...]]
    onenak: dict[int, _Egoera] = {0: (0, 0.0, 0, (), ())}
    for lotura in loturak:
        berriak: dict[int, _Egoera] = {}
        for batuak, (kostua, zigorra, kop, zein, hautsiak) in onenak.items():
            if lotura.mota == "diptongoa":
                batu = (kostua + lotura.kostua, zigorra, kop, zein, hautsiak)
                bereizi = (kostua + lotura.banatze_kostua, zigorra + _ZIGORRA["diptongo_haustea"], kop + 1,
                           zein, hautsiak + (lotura,))
            else:
                batu = (kostua + lotura.kostua, zigorra + _ZIGORRA[lotura.mota], kop + 1, zein + (lotura,), hautsiak)
                bereizi = (kostua + lotura.banatze_kostua, zigorra, kop, zein, hautsiak)
            for n, hautagaia in ((batuak + 1, batu), (batuak, bereizi)):
                if n not in berriak or hautagaia[:3] < berriak[n][:3]:
                    berriak[n] = hautagaia
        onenak = berriak

    aukerak = {oinarria - n: Aukera(oinarria - n, k, z, h_) for n, (k, _z, _l, z, h_) in onenak.items()}
    return Neurketa(lerroa, loturak, aukerak, oharrak)
