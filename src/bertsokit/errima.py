"""Oinak eta errimak (Bertsozaleren epaitzeko irizpideak, 4. atala).

Gutxieneko arauak (4.2):
- Azken silabako kontsonanteak hoskide eta bokala bera: lege / hobe / pare / daude.
- Azken silabako bokala "a" bada, azken aurrekoaren bokalak ere errimatu behar du:
  gogoa / aroa / hegoa.
- Baina "a" horren ondoren kontsonantea badago ("k" ez beste edozein), "a" hori
  nahikoa da: maiatz / latz / urrats / behatz.
- BDBn ikusia: bokal guztiekin, silaba itxia edo diptongoa bada, erasoak ez du axola:
  lehen / hemen, kaltez / inglesez, hamalau / hau.
Laguntzaile monosilaboek (da, du, dut, naiz…) eta bat/bi-k errimatzen dute, baina
errepikatuz gero poto dira aurreko hitzek errimatzen ez badute (4.11):
"hartu du" / "sartu du" ondo; "hartu du" / "jan du" potoa.
Potoa (4.11): oin bera behin baino gehiagotan. Adiera ezin da automatikoki jakin,
beraz "poto posiblea" gisa ohartarazten da.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache

from .silabak import _ARAUAK, _DIPTONGOAK, _garbitu, silabak as _silabak

_E = _ARAUAK["errima"]
_DIGRAFOAK = _E["digrafoak"]
_ERASO_BIKOITZAK = set(_E["eraso_bikoitzak"])
_SAILA = {k: saila for saila, kideak in _E["kontsonante_sailak"].items() for k in kideak}
_LAGUNTZAILEAK = set(_E["laguntzaile_monosilaboak"])
_KLITIKOAK = set(_E["klitikoak"])
_HERTSIA = {k: saila for saila, kideak in _E["familia_hertsiak"].items() if not saila.startswith("_")
            for k in kideak}


@dataclass(frozen=True)
class Oina:
    lerroa: str
    hitza: str  # lerroaren azken hitza (errima hemendik)
    aurrekoa: str | None  # oina laguntzaile monosilaboa bada, aurreko hitza (potoa epaitzeko)
    gakoa: tuple  # gako berdina = errimatzen dute


@dataclass
class ErrimaEmaitza:
    oinak: list[Oina]
    ondo: bool
    gakoa: tuple | None  # gehiengoaren gakoa
    okerrak: list[int]  # gehiengoarekin errimatzen ez duten oinen indizeak
    potoak: list[tuple[int, int]]  # oin bera duten lerro-bikoteak (poto posibleak)
    gatazkak: list[tuple[int, int]] = field(default_factory=list)  # erreferentziarekin bai, baina
    # elkarrekin errimatzen ez duten bikoteak (hitza / bakoitza / hotza: bateragarritasuna ez da iragankorra)
    # Kalitate-abisua (0.3.1; ez du `ondo` aldatzen):
    atzizki_errepikapenak: list[tuple[str, list[int]]] = field(default_factory=list)  # ("tzera", [0, 2, 3])


@dataclass
class AberastasunDoitua:
    aberastasuna: float  # fonetikoa (aberastasuna())
    aberastasun_doitua: float
    barne_errepikapena: bool
    atzizki_komuna: str | None  # bi hitzek partekatzen duten zerrendako atzizkirik luzeena
    potoa: bool
    faktorea: float  # doitua / fonetikoa (1 doikuntzarik gabe; 0 potoa)


def _unitateak(hitza: str) -> list[str]:
    unitateak, i = [], 0
    while i < len(hitza):
        bi = hitza[i : i + 2]
        if bi in _DIGRAFOAK:
            unitateak.append(bi)
            i += 2
        else:
            unitateak.append(hitza[i])
            i += 1
    return unitateak


def _silabak_amaieratik(hitza: str) -> tuple[list[str], str, list[str], str | None]:
    """(erasoa, gunea, koda, azken-aurreko gunea) azken silabarentzat."""
    unitateak = _unitateak(hitza.replace("h", ""))  # h isila: nahi = "nai", lehen = "leen"
    # Guneak (bokal-multzoak) aurkitu, diptongoak elkartuz
    guneak: list[tuple[int, int]] = []  # (hasiera, bukaera+1) unitateetan
    for i, u in enumerate(unitateak):
        if u not in "aeiou":
            continue
        if guneak and guneak[-1][1] == i and guneak[-1][1] - guneak[-1][0] == 1 \
                and unitateak[i - 1] + u in _DIPTONGOAK:
            guneak[-1] = (guneak[-1][0], i + 1)
        else:
            guneak.append((i, i + 1))
    if not guneak:
        return [], "", unitateak, None
    h, b = guneak[-1]
    gunea = "".join(unitateak[h:b])
    koda = unitateak[b:]
    aurrekoa = guneak[-2] if len(guneak) > 1 else None
    tartea = unitateak[aurrekoa[1] if aurrekoa else 0 : h]
    if len(tartea) >= 2 and tartea[-2] + tartea[-1] in _ERASO_BIKOITZAK:
        erasoa = tartea[-2:]
    else:
        erasoa = tartea[-1:]
    erasoa = [u for u in erasoa if u != "h"]  # h isila
    aurreko_gunea = "".join(unitateak[aurrekoa[0] : aurrekoa[1]]) if aurrekoa else None
    return erasoa, gunea, koda, aurreko_gunea


def _saila(unitateak: list[str]) -> tuple[str, ...]:
    return tuple(_SAILA.get(u, u) for u in unitateak)


def _hitzaren_gakoa(hitza: str) -> tuple:
    erasoa, gunea, koda, aurreko_gunea = _silabak_amaieratik(hitza)
    if not gunea:
        return ()  # bokalik gabe ez dago errimarik
    if gunea == "a" and koda in ([], ["k"]):
        # gogoa / aroa / hegoa (4.2). Azken-aurreko diptongoak bere edozein bokalekin: hitza / bakoitza.
        # Beste bokalekin -k ez: BDBn -ik libreki errimatzen da (eskutik / hortik); ondotik / gogotik
        # aberatsagoa da, eta aberastasuna()-k hala baloratzen du.
        aurrekoa = frozenset(aurreko_gunea) if aurreko_gunea else None
        return (aurrekoa, _saila(erasoa), gunea, _saila(koda))
    if koda or len(gunea) > 1:
        # Silaba itxia edo diptongoa: erasoak ez du axola (maiatz / latz; BDB: lehen / hemen,
        # kaltez / inglesez, hamalau / hau)
        return (gunea, _saila(koda))
    return (_saila(erasoa), gunea, _saila(koda))  # lege / hobe / pare / daude


def oina(lerroa: str) -> Oina:
    """Lerro baten oina eta haren errima-gakoa."""
    hitzak = _garbitu(lerroa)
    if not hitzak:
        return Oina(lerroa, "", None, ())
    if hitzak[-1] in _KLITIKOAK and len(hitzak) > 1:  # "jo ta" → "jota" (zarata / jo ta)
        hitza = hitzak[-2] + hitzak[-1]
        return Oina(lerroa, hitza, None, _hitzaren_gakoa(hitza))
    aurrekoa = hitzak[-2] if hitzak[-1] in _LAGUNTZAILEAK and len(hitzak) > 1 else None
    return Oina(lerroa, hitzak[-1], aurrekoa, _hitzaren_gakoa(hitzak[-1]))


def _potoa(a: Oina, b: Oina) -> bool:
    """Oin bera; laguntzaile monosilaboa bada, aurreko hitzek errimatzen ez badute bakarrik (4.11)."""
    if not a.hitza or a.hitza != b.hitza:
        return False
    if a.aurrekoa and b.aurrekoa:
        if a.aurrekoa == b.aurrekoa:  # "hartu du" / "hartu du": errepikapen osoa
            return True
        return not _bat_datoz(_hitzaren_gakoa(a.aurrekoa), _hitzaren_gakoa(b.aurrekoa))
    return True


def _bat_datoz(a: tuple, b: tuple) -> bool:
    """Gakoak alderatu; bokal-multzoek (frozenset) bokal bat partekatzea nahikoa dute."""
    if not a or not b or len(a) != len(b):  # bokalik gabeko oinak ("…", "123") ez dute errimatzen
        return False
    return all(x & y if isinstance(x, frozenset) and isinstance(y, frozenset) else x == y
               for x, y in zip(a, b))


def errimatzen_dute(a: str, b: str) -> bool:
    return _bat_datoz(oina(a).gakoa, oina(b).gakoa)


def errimak(lerroak: list[str], lexikoa=None) -> ErrimaEmaitza:
    """Puntu-amaierako lerroek elkarrekin errimatzen duten eta potorik dagoen egiaztatu.
    `lexikoa` (aukerakoa, 0.4.0): atzizki-errepikapena morfologikoki egiaztatzeko."""
    oinak = [oina(l) for l in lerroak]
    # Erreferentzia: beste oin gehienekin errimatzen duena (bateragarritasuna ez da iragankorra)
    aingura = max(oinak, key=lambda o: sum(_bat_datoz(o.gakoa, x.gakoa) for x in oinak), default=None)
    gakoa = aingura.gakoa if aingura else None
    okerrak = [i for i, o in enumerate(oinak) if not _bat_datoz(o.gakoa, gakoa)]
    potoak = [(i, j) for i in range(len(oinak)) for j in range(i + 1, len(oinak))
              if _potoa(oinak[i], oinak[j])]
    gatazkak = [(i, j) for i in range(len(oinak)) for j in range(i + 1, len(oinak))
                if i not in okerrak and j not in okerrak and not _bat_datoz(oinak[i].gakoa, oinak[j].gakoa)]
    return ErrimaEmaitza(oinak, not okerrak and not gatazkak, gakoa, okerrak, potoak, gatazkak,
                         _atzizki_taldeak([o.hitza for o in oinak], lexikoa))


def aberastasuna(a: str, b: str) -> float:
    """Bi lerro-amaieren errimaren aberastasuna (EKE eta ahozkoliteratura.eus: zenbat eta
    hots gehiago partekatu, orduan eta errima aberatsagoa). 0 ez badute errimatzen.

    Amaieratik atzera, hots bakoitzeko: berdina 1; familia hertsi berekoa (PTK, BDGR,
    TS-TX-TZ, S-X-Z, N-M) 0.5; BDBko familia zabalduan bakarrik (s~ts, r~rr, l~ll) 0.25.
    Bokal desberdina edo familiaz kanpoko kontsonantea aurkitzean gelditzen da.
    hila / bila → 3; ezkila / makila → 4; lege / hobe → 1.5.
    """
    oa, ob = oina(a), oina(b)
    if not oa.hitza or not ob.hitza or not _bat_datoz(oa.gakoa, ob.gakoa):
        return 0.0
    ua = _unitateak(oa.hitza.replace("h", ""))[::-1]
    ub = _unitateak(ob.hitza.replace("h", ""))[::-1]
    puntuak = 0.0
    for x, y in zip(ua, ub):
        if x == y:
            puntuak += 1
        elif x in "aeiou" or y in "aeiou":
            break
        elif _HERTSIA.get(x, x) == _HERTSIA.get(y, y):
            puntuak += 0.5
        elif _SAILA.get(x, x) == _SAILA.get(y, y):
            puntuak += 0.25
        else:
            break
    return puntuak


# --- Errimaren kalitatea (0.3.1): barne-errepikapena eta atzizki-errepikapena -------------------
# Irizpideak 4.3: atzizkiak eta hitz-elkarketa errima-baliabide onartuak dira; beraz hauek ez dira
# akatsak, aberastasunaren doikuntza eta abisuak baizik. Faktoreak arauak.json-en ("errima_kalitatea").
_K = _ARAUAK["errima_kalitatea"]
_BARNE = _K["barne_errepikapena"]
_ATZIZKIAK = sorted(_K["atzizki_errepikapena"]["atzizkiak"], key=lambda a: (-len(a), a))
_ATZ_FAKTOREAK = _K["atzizki_errepikapena"]["faktoreak"]
_ERATORLEAK = set(_K["atzizki_errepikapena"].get("eratorleak", ()))
_ERATORLE_MIN = _K["atzizki_errepikapena"].get("eratorle_oinarri_min", 3)
_LEXIKOAREKIN = set(_K["atzizki_errepikapena"].get("lexikoarekin_bakarrik", ()))


@lru_cache(maxsize=None)
def _naturalak(hitza: str) -> int:
    return _silabak(hitza).naturala


def _barne_errepikapena(a: str, b: str) -> bool:
    """Hitz bat bestearen amaieran osorik (etxea / jatetxea); laburrak letra_min eta silaba_min."""
    if not a or not b or a == b:
        return False
    laburra, luzea = (a, b) if len(a) < len(b) else (b, a)
    return (luzea.endswith(laburra) and len(laburra) >= _BARNE["letra_min"]
            and _naturalak(laburra) >= _BARNE["silaba_min"])


@lru_cache(maxsize=None)
def _atzizkia(hitza: str) -> tuple[str, ...]:
    """Hitzak (erroa hutsik utzi gabe) amaieran dituen zerrendako atzizkiak, luzeenetik."""
    return tuple(a for a in _ATZIZKIAK if len(hitza) > len(a) and hitza.endswith(a))


def _atzizkiak(hitza: str, lexikoa=None) -> tuple[str, ...]:
    """Zerrendako atzizkiak; lexikoarekin, oinarria lexikoan dagoenean bakarrik (hartzera bai, atzera ez).
    Eratorleak (0.4.2): oinarria lexikoan egon gabe ere, oinarria ≥ 3 letra bada (xarman-garri)."""
    if lexikoa is None:
        return tuple(a for a in _atzizkia(hitza) if a not in _LEXIKOAREKIN)
    from .morfologia import oinarria_badago
    return tuple(a for a in _atzizkia(hitza) if oinarria_badago(hitza, a, lexikoa)
                 or (a in _ERATORLEAK and len(hitza) - len(a) >= _ERATORLE_MIN))


def _atzizki_komuna(a: str, b: str, lexikoa=None) -> str | None:
    bb = set(_atzizkiak(b, lexikoa))
    return next((x for x in _atzizkiak(a, lexikoa) if x in bb), None)


def _atzizki_faktorea(kopurua: int) -> float:
    return _ATZ_FAKTOREAK[min(kopurua, len(_ATZ_FAKTOREAK) - 1)]


# Goi-muga (bilaketarako): atzizki komuna duen bikote bat multzo batean ≥ 2 oinetan dago beti
_ATZ_FAKTORE_MAX = max(_ATZ_FAKTOREAK[2:] or _ATZ_FAKTOREAK[-1:])


def _doitu(a: str, b: str, balioa: float, kopurua: int | None, barnea: bool = True,
           lexikoa=None, potoa: bool | None = None, aurrekoak: tuple | None = None) -> AberastasunDoitua:
    """a, b: oin-hitzak (garbituak); balioa: aberastasun fonetikoa; kopurua: atzizki komuna duten
    oinak multzoan (bikote soil batean 2). None: goi-muga, edozein multzotan (bilaketa mugatzeko).
    barnea=False: barne-errepikapena ez da aplikatzen (ebaluatu()). lexikoa (0.4.0): barne-errepikapena
    morfologikoa: ahaidetasuna().zigorra (elkartu egiaztatuak bakarrik, 0.4.1). aurrekoak (0.4.1): lerro-bukaerak
    laguntzaile berarekin (poto gabe), barne-errepikapena aurreko hitzetan epaitzen da (etxea da / jatetxea da)."""
    if potoa is None:  # hitz soilak: forma bera = potoa. Lerroekin, deitzaileak _potoa() (4.11) ematen du
        potoa = bool(a) and a == b
    if potoa:
        return AberastasunDoitua(balioa, 0.0, False, None, True, 0.0)
    ba, bb = (aurrekoak if a == b and aurrekoak and all(aurrekoak) else (a, b))
    if not barnea or ba == bb:  # laguntzaile bera eta aurreko hitzik ez: ez da barne-errepikapena
        barne = False
    elif lexikoa is not None:
        from .morfologia import ahaidetasuna
        barne = ahaidetasuna(ba, bb, lexikoa).zigorra
    else:
        barne = _barne_errepikapena(ba, bb)
    atzizkia = _atzizki_komuna(a, b, lexikoa)
    doitua = balioa
    if balioa > 0 and barne:
        doitua = balioa * _BARNE["faktorea"]
    elif balioa > 0 and atzizkia:
        luzera = len(_unitateak(atzizkia))
        faktorea = _ATZ_FAKTORE_MAX if kopurua is None else _atzizki_faktorea(kopurua)
        doitua = (balioa - luzera) + luzera * faktorea
    return AberastasunDoitua(balioa, doitua, barne, atzizkia, False, doitua / balioa if balioa > 0 else 1.0)


def aberastasun_doitua(a: str, b: str, lexikoa=None) -> AberastasunDoitua:
    """Aberastasuna, barne-errepikapena eta atzizki-errepikapena kontuan hartuta (esperimentala).

    `aberastasuna()` fonetikoa aldatu gabe dago. Barne-errepikapena (hitz bat bestearen amaieran
    osorik, etxea / jatetxea): guztia × 0,6. Atzizki komuna (-tzera, -arentzat…): atzizkiaren zatia
    bakarrik × faktorea (bikote batean, 2 oin → 0,85); atzizkiaren aurreko bat-etortzeak bere balioa
    gordetzen du. Potoa (oin bera): 0.

    `lexikoa` (0.4.0): barne-errepikapena morfologikoki (etxea / jatetxea bai; antza / konfiantza ez)
    eta atzizkiak oinarria lexikoan dagoenean bakarrik.
    """
    oa, ob = oina(a), oina(b)
    return _doitu(oa.hitza, ob.hitza, aberastasuna(a, b), 2, lexikoa=lexikoa, potoa=_potoa(oa, ob),
                  aurrekoak=(oa.aurrekoa, ob.aurrekoa))


def _atzizki_taldeak(hitzak: list[str], lexikoa=None) -> list[tuple[str, list[int]]]:
    """Atzizki bera duten oinak (≥2), atzizki luzeenetik; multzo bera behin bakarrik."""
    taldeak, ikusiak = [], []
    for a in _ATZIZKIAK:
        kideak = [i for i, h in enumerate(hitzak) if a in _atzizkiak(h, lexikoa)]
        if len(kideak) >= 2 and kideak not in ikusiak:
            taldeak.append((a, kideak))
            ikusiak.append(kideak)
    return taldeak


def _atzizki_kopurua(hitzak: list[str], atzizkia: str | None, lexikoa=None) -> int:
    return sum(atzizkia in _atzizkiak(h, lexikoa) for h in hitzak) if atzizkia else 0
