"""bertsokit ebaluatu: orokortzea, akats txertatuak eta errima-aldaerak (estatistikak bakarrik).

    python tools/ebaluatu.py corpus/lagina.jsonl corpus/independentea.jsonl

1. Orokortzea: kalibrazio-laginaren eta multzo independentearen onarpen-tasa.
2. Akats txertatuak, multzo independenteko ahapaldi onartuetan (mota bakoitzeko bat):
   silaba bat gehiago, silaba bat gutxiago, oin ez-errimatua, oin errepikatua (potoa).
   Neurriak: zehaztasuna, estaldura (recall), F1, positibo eta negatibo faltsuak.
   Oharra: BDBko jatorrizko bertsoak zuzentzat hartzen dira (ez daude eskuz etiketatuta).
3. Errima-aldaerak: ñ bakarrik (oraingoa), N-M-Ñ familia, eta bustidura (i + n + bokala → iñ).
"""

from __future__ import annotations

import json
import random
import re
import sys
from contextlib import contextmanager

from bertsokit import ebaluatu, errima, neurria, silabak
from bertsokit.silabak import _garbitu

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from kalibratu import ahapaldiak, neurri_izena, neurria_puntuak  # noqa: E402

BOKALAK = set("aeiou")


def ahapaldi_zerrenda(bidea: str) -> list[tuple[str, str]]:
    """(neurri-izena, ahapaldia) lerro-kopuru egokia dutenak; estrofa aldatzen bada (3.2-3.3), puntu errealak."""
    zerrenda = []
    for lerroa in open(bidea, encoding="utf-8"):
        if not lerroa.strip():
            continue
        r = json.loads(lerroa)
        izena = neurri_izena(r.get("Neurria / Estrofaren izena", ""))
        if not izena:
            continue
        lerro_kopurua = 2 * neurria_puntuak(izena)
        for ah in ahapaldiak(r.get("testua", ""), lerro_kopurua):
            n = len(ah.splitlines())
            if n == lerro_kopurua:
                zerrenda.append((izena, ah))
            elif n % 2 == 0 and n >= 4:
                zerrenda.append((f"{n // 2} puntuko {izena.split()[-1]}", ah))
    return zerrenda


# --- Errima-aldaerak -------------------------------------------------------------------------

def bustidura(testua: str) -> str:
    """i + n + bokala → iñ (beasaina → beasaiña, laino → laiño)."""
    return re.sub(r"(?<=[iI])n(?=[aeiouAEIOU])", "ñ", testua)


@contextmanager
def aldaera(izena: str):
    """Errima-arauak aldi baterako aldatu (ebaluaziorako bakarrik)."""
    lehen = errima._SAILA.get("ñ")
    if izena == "N-M-Ñ":
        errima._SAILA["ñ"] = "N-M"
    try:
        yield bustidura if izena == "bustidura" else (lambda t: t)
    finally:
        if lehen is None:
            errima._SAILA.pop("ñ", None)
        else:
            errima._SAILA["ñ"] = lehen


ALDAERAK = ["ñ bakarrik", "N-M-Ñ", "bustidura"]


# --- Akats txertatuak --------------------------------------------------------------------------

def _silaba_finkoa(hitza: str) -> int | None:
    n = silabak(hitza)
    return n.naturala if n.gutxienez == n.gehienez == n.naturala else None


def _azkena(lerroa: str) -> str | None:
    """Lerroaren azken token-a, hitz garbi bakarra bada (bestela None)."""
    h = lerroa.split()
    g = _garbitu(h[-1]) if h else []
    return g[0] if len(g) == 1 else None


def silaba_gehiago(lerroak: list[str], rng: random.Random) -> tuple[list[str], int] | None:
    """'bat' txertatu hitz-muga batean, sinalefarik gabe (azken hitza ukitu gabe)."""
    hautagaiak = []
    for i, l in enumerate(lerroak):
        h = l.split()
        for k in range(1, len(h)):  # h[k-1] eta h[k] artean; oina ez da aldatzen
            ezk, esk = _garbitu(h[k - 1]), _garbitu(h[k])
            if ezk and esk and not (ezk[-1][-1] in BOKALAK and esk[0][0] in BOKALAK | {"h"}):
                hautagaiak.append((i, k))
    if not hautagaiak:
        return None
    i, k = rng.choice(hautagaiak)
    h = lerroak[i].split()
    berriak = list(lerroak)
    berriak[i] = " ".join(h[:k] + ["bat"] + h[k:])
    return berriak, i


def silaba_gutxiago(lerroak: list[str], rng: random.Random) -> tuple[list[str], int] | None:
    """Silaba bakarreko hitz bat kendu (ez oina), bokal berririk elkartu gabe."""
    hautagaiak = []
    for i, l in enumerate(lerroak):
        h = l.split()
        for k in range(len(h) - 1):  # azkena (oina) ez
            g = _garbitu(h[k])
            if len(g) != 1 or _silaba_finkoa(g[0]) != 1:
                continue
            ezk = _garbitu(h[k - 1]) if k > 0 else []
            esk = _garbitu(h[k + 1])
            if ezk and esk and ezk[-1][-1] in BOKALAK and esk[0][0] in BOKALAK | {"h"}:
                continue
            hautagaiak.append((i, k))
    if not hautagaiak:
        return None
    i, k = rng.choice(hautagaiak)
    h = lerroak[i].split()
    berriak = list(lerroak)
    berriak[i] = " ".join(h[:k] + h[k + 1:])
    return berriak, i


def errima_okerra(lerroak: list[str], rng: random.Random, biltegia: list[str]) -> tuple[list[str], int] | None:
    """Puntu-amaierako oin bat ordeztu silaba-kopuru bereko hitz batekin, azken bokala desberdina."""
    j = rng.choice(range(1, len(lerroak), 2))
    h = lerroak[j].split()
    jatorria = _azkena(lerroak[j])
    if jatorria is None or (s := _silaba_finkoa(jatorria)) is None:
        return None
    azken_bokala = [k for k in jatorria if k in BOKALAK][-1:]
    oinak = {_azkena(l) for l in lerroak[1::2]}
    hautagaiak = [w for w in biltegia if w not in oinak and _silaba_finkoa(w) == s
                  and [k for k in w if k in BOKALAK][-1:] != azken_bokala]
    if not hautagaiak:
        return None
    berriak = list(lerroak)
    berriak[j] = " ".join(h[:-1] + [rng.choice(hautagaiak)])
    return berriak, j


def potoa(lerroak: list[str], rng: random.Random) -> tuple[list[str], int] | None:
    """Puntu-amaierako oin bat beste baten oinarekin ordeztu (silaba-kopuru bera)."""
    bikoteak = []
    bikoitiak = list(range(1, len(lerroak), 2))
    for a in bikoitiak:
        for b in bikoitiak:
            if a == b:
                continue
            oa, ob = _azkena(lerroak[a]), _azkena(lerroak[b])
            if (oa and ob and oa != ob
                    and (s := _silaba_finkoa(oa)) is not None and s == _silaba_finkoa(ob)):
                bikoteak.append((a, b))
    if not bikoteak:
        return None
    a, b = rng.choice(bikoteak)
    berriak = list(lerroak)
    berriak[b] = " ".join(lerroak[b].split()[:-1] + [lerroak[a].split()[-1]])
    return berriak, b


def arrazoi_zuzena(mota: str, d, lerroa: int) -> bool:
    """Akatsa aldatutako lerroan detektatu da? (diagnostikoaren egiturarekin, ez testuarekin)."""
    if mota in ("silaba +1", "silaba −1"):
        return d.lerroak[lerroa].aukera is None
    j = (lerroa - 1) // 2  # puntu-amaierako lerroaren indizea errimen artean
    if mota == "errima okerra":
        return j in d.errima.okerrak or any(j in bikotea for bikotea in d.errima.gatazkak)
    return any(j in bikotea for bikotea in d.errima.potoak)


# --- Txostena ---------------------------------------------------------------------------------

def _marratxoa(lerroa: str) -> str:
    """Hitz puskatua simulatu: marratxoa azken letraren ondoren (amaierako puntuazioaren aurretik)."""
    m = re.search(r"[^\W\d_](?=[^\w]*$)", lerroa)
    return lerroa[:m.end()] + "-" + lerroa[m.end():] if m else lerroa + "-"


def neurtu(izena: str, testua: str, eraldatu) -> neurria:
    return neurria(eraldatu(testua), izena)


def ehunekoa(a: int, b: int) -> str:
    return f"{100 * a / b:.1f}%" if b else "—"


def metrikak(tp: int, fp: int, fn: int, tn: int) -> str:
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return f"{p:.3f} | {r:.3f} | {f1:.3f} | {fp} | {fn}"


def main(kalibrazioa: str, independentea: str) -> None:
    kal = ahapaldi_zerrenda(kalibrazioa)
    ind = ahapaldi_zerrenda(independentea)
    print(f"Kalibrazio-multzoa: {len(kal)} ahapaldi · Multzo independentea: {len(ind)} ahapaldi\n")

    # 1. Orokortzea
    print("## 1. Orokortzea (onarpen-tasa)\n")
    print("| Aldaera | Kalibrazioa | Independentea |\n|---|---|---|")
    onartuak: dict[str, list[bool]] = {}
    for izena in ALDAERAK:
        with aldaera(izena) as eraldatu:
            k = sum(neurtu(i, t, eraldatu).ondo for i, t in kal)
            onartuak[izena] = [neurtu(i, t, eraldatu).ondo for i, t in ind]
        print(f"| {izena} | {ehunekoa(k, len(kal))} | {ehunekoa(sum(onartuak[izena]), len(ind))} |")
    z_kal = sum(neurria(t, i, zorrotza=True).ondo for i, t in kal)
    z_ind = sum(neurria(t, i, zorrotza=True).ondo for i, t in ind)
    print(f"| ñ bakarrik + zorrotza | {ehunekoa(z_kal, len(kal))} | {ehunekoa(z_ind, len(ind))} |\n")

    # 2. Akats txertatuak (oinarrizko aldaerak onartutako ahapaldi independenteetan)
    rng = random.Random(1312)
    biltegia = sorted({w for _, t in kal for l in t.splitlines()[1::2] if (w := _azkena(l))})
    oinarria = [(i, t) for (i, t), ondo in zip(ind, onartuak["ñ bakarrik"]) if ondo]
    mutazioak: list[tuple[str, str, str, int]] = []  # (mota, izena, testua, lerroa)
    jatorriak: list[str] = []  # mutazio bakoitzaren jatorrizko ahapaldia
    for izena, testua in oinarria:
        lerroak = testua.splitlines()
        for mota, f in (("silaba +1", lambda l: silaba_gehiago(l, rng)),
                        ("silaba −1", lambda l: silaba_gutxiago(l, rng)),
                        ("errima okerra", lambda l: errima_okerra(l, rng, biltegia)),
                        ("potoa", lambda l: potoa(l, rng))):
            emaitza = f(lerroak)
            if emaitza:
                berriak, lerroa = emaitza
                mutazioak.append((mota, izena, "\n".join(berriak), lerroa))
                jatorriak.append(testua)

    print("## 2. Akats txertatuak\n")
    print(f"Oinarria: multzo independenteko {len(oinarria)} ahapaldi onartu; mota bakoitzeko akats bat txertatuta.\n")
    for izena in ALDAERAK:
        with aldaera(izena) as eraldatu:
            fp = sum(not o for o in onartuak[izena])
            tn = len(ind) - fp
            print(f"### {izena}\n")
            print("| Akats mota | Kasuak | Detektatuak | Arrazoi zuzenarekin | Zehaztasuna | Estaldura | F1 | PF | NF |")
            print("|---|---|---|---|---|---|---|---|---|")
            guztira = [0, 0]
            for mota in ("silaba +1", "silaba −1", "errima okerra", "potoa"):
                kasuak = [(i, t, l) for m, i, t, l in mutazioak if m == mota]
                emaitzak = [neurtu(i, t, eraldatu) for i, t, _ in kasuak]
                tp = sum(not d.ondo for d in emaitzak)
                zuzen = sum(arrazoi_zuzena(mota, d, l) for d, (_, _, l) in zip(emaitzak, kasuak))
                fn = len(kasuak) - tp
                guztira[0] += tp
                guztira[1] += fn
                print(f"| {mota} | {len(kasuak)} | {ehunekoa(tp, len(kasuak))} | {ehunekoa(zuzen, len(kasuak))} "
                      f"| {metrikak(tp, fp, fn, tn)} |")
            tp, fn = guztira
            print(f"| **guztira** | {tp + fn} | {ehunekoa(tp, tp + fn)} | | {metrikak(tp, fp, fn, tn)} |\n")
    print("PF (positibo faltsuak) = jatorrizko ahapaldi independente baztertuak; NF = detektatu gabeko akatsak.\n")

    # 3. Aldaerek aldatzen dituzten ahapaldiak
    print("## 3. Aldaerek erabakia aldatzen duten ahapaldiak (multzo independentea)\n")
    for izena in ALDAERAK[1:]:
        irabazi = sum(b and not a for a, b in zip(onartuak["ñ bakarrik"], onartuak[izena]))
        galdu = sum(a and not b for a, b in zip(onartuak["ñ bakarrik"], onartuak[izena]))
        print(f"- {izena}: +{irabazi} onartu, −{galdu} baztertu (ñ bakarrik aldaerarekin alderatuta)")

    # 4. Lizentzien atalasea: lerro bakoitzeko kostu maximoa
    print("\n## 4. Lizentzien atalasea (ñ bakarrik)\n")
    print("Ahapaldia onartzen da `ondo` bada eta lerro bakoitzaren lizentzia-kostua ≤ atalasea bada. "
          "Detekzioa atalase horretan **onartutako jatorrizkoetatik** sortutako mutazioetan bakarrik neurtzen da.\n")
    print("| Kostu max. lerroko | Jatorrizkoen onarpena (indep.) | Oinarri onartuak | silaba +1 detektatua | silaba −1 detektatua |")
    print("|---|---|---|---|---|")

    def onartua(d, atalasea):
        return d.ondo and all(l.aukera.kostua <= atalasea for l in d.lerroak)

    jatorrizkoak = [neurria(t, i) for i, t in ind]
    jatorrizko_d = {t: neurria(t, i) for (m, i, _, _), t in zip(mutazioak, jatorriak)}
    for atalasea in (0, 1, 2, 3, 99):
        izena = "mugarik ez" if atalasea == 99 else str(atalasea)
        a = sum(onartua(d, atalasea) for d in jatorrizkoak)
        oinarriak = {t for t, d in jatorrizko_d.items() if onartua(d, atalasea)}
        lerroak = []
        for mota in ("silaba +1", "silaba −1"):
            kasuak = [neurria(t, i) for (m, i, t, _), j in zip(mutazioak, jatorriak) if m == mota and j in oinarriak]
            lerroak.append(ehunekoa(sum(not onartua(d, atalasea) for d in kasuak), len(kasuak)))
        print(f"| {izena} | {ehunekoa(a, len(jatorrizkoak))} | {len(oinarriak)} | {lerroak[0]} | {lerroak[1]} |")

    # 5. Silaba-mutazioen sailkapena: zenbat dira benetako akats?
    print("\n## 5. Silaba-mutazioen sailkapena\n")
    print("Aldatutako lerroa jatorrizkoarekin alderatuta (helburuko silaba-kopururako kostua):\n")
    print("| Mutazioa | Kasuak | Akats argia (lizentziarekin ere ez) | Lizentzia gehiago behar | Kostu bera edo txikiagoa |")
    print("|---|---|---|---|---|")
    for mota in ("silaba +1", "silaba −1"):
        argia = gehiago = berdina = 0
        for (m, i, t, l), j in zip(mutazioak, jatorriak):
            if m != mota:
                continue
            berria = neurria(t, i).lerroak[l].aukera
            zaharra = jatorrizko_d[j].lerroak[l].aukera
            if berria is None:
                argia += 1
            elif berria.kostua > zaharra.kostua:
                gehiago += 1
            else:
                berdina += 1
        n = argia + gehiago + berdina
        print(f"| {mota} | {n} | {argia} ({ehunekoa(argia, n)}) | {gehiago} ({ehunekoa(gehiago, n)}) "
              f"| {berdina} ({ehunekoa(berdina, n)}) |")
    print("\n\"Akats argia\": ezin da helburura iritsi inolako lizentziarekin (beti detektatzen da). "
          "\"Kostu bera edo txikiagoa\": mutazioak ez du lerroa okertzen (adib. jatorrizkoak sinalefa behar zuen eta "
          "orain ez); ez da benetako akats bat.")

    # 6. ebaluatu(): puntuazioen banaketa eta bermea (saria < 1 ondo ez bada)
    print("\n## 6. ebaluatu(): puntuazioen banaketa\n")
    egiturazkoak = []  # berrikuslea 3: lerro bat soberan, hitza puskatuta, zenbakiak
    for izena, testua in oinarria:
        lerroak = testua.splitlines()
        j = rng.randrange(len(lerroak))
        egiturazkoak += [(izena, "\n".join(lerroak + [lerroak[0]])),
                         (izena, "\n".join(lerroak[:j] + [_marratxoa(lerroak[j])] + lerroak[j + 1:])),
                         (izena, "\n".join(lerroak[:j] + [lerroak[j] + " 7"] + lerroak[j + 1:]))]
    multzoak = {
        "jatorrizkoak, ondo": [e for e in (ebaluatu(t, i) for i, t in ind) if e.ondo],
        "jatorrizkoak, ez ondo": [e for e in (ebaluatu(t, i) for i, t in ind) if not e.ondo],
        "akats txertatuak (2. atala)": [ebaluatu(t, i) for _, i, t, _ in mutazioak],
        "egiturazkoak (lerroa soberan, -, zifrak)": [ebaluatu(t, i) for i, t in egiturazkoak],
    }
    print("| Multzoa | Kasuak | ondo | Batez bestekoa | Min. | Max. | ondo ez eta saria = 1 |")
    print("|---|---|---|---|---|---|---|")
    for izena, ebak in multzoak.items():
        p_ = [e.puntuazioa for e in ebak]
        hutsak = sum(not e.ondo and e.saria >= 1 for e in ebak)
        print(f"| {izena} | {len(ebak)} | {sum(e.ondo for e in ebak)} | {sum(p_) / len(p_):.1f} | {min(p_):.1f} "
              f"| {max(p_):.1f} | {hutsak} |")
    print("\n\"akats txertatuak\" multzoko ondo direnak lizentziek xurgatutako mutazioak dira (2. eta 5. atalak).")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
