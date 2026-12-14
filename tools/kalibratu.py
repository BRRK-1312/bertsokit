"""BDB lagin batekin bertsokit kalibratu: estatistikak bakarrik, bertsoen testurik gabe.

    python tools/kalibratu.py corpus/lagina.jsonl
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter

from bertsokit import neurria
from bertsokit.neurria import _moldea
from bertsokit.errima import _silabak_amaieratik


def neurria_puntuak(izena: str) -> int:
    return _moldea(izena)[0]


def neurri_izena(bdb: str) -> str | None:
    """'Hamabiko handia (hg) / Sei puntuko handia (ip)' → bertsokit-ek ulertzen duen lehen izena."""
    for zatia in bdb.split("/"):
        izena = re.sub(r"\(.*?\)", "", zatia).split(",")[0].strip()  # "…berdina, 16 silabaz"
        try:
            neurria("", izena)
            return izena
        except ValueError:
            continue
    return None


# Goiburuak: "Izena:", "J.Agirre", "Mandaluniz", "Neurria: …", "(1) oharra"
GOIBURUA = re.compile(r"^(([A-ZÑ][\w.ñÑ-]*\s?){1,2}:|[A-ZÑ][a-zñ]?\.\s*[\wñÑ-]+( [\wñÑ-]+)?|[A-ZÑ][\wñÑ-]+|\(?\d+\).*"
                      r"|(Neurria|Doinua|Puntua|Gaia|Gai-jartzailea)\s*:.*)$")
HIZLARIA = re.compile(r"^[A-ZÑ]\.\s*[\wñÑ-]+:\s*")  # "X. Amuriza: lehen lerroa"
OHARRAK = re.compile(r"\((\d+|bis|bir)\)|\b(bis|bir)\.?\s*$")


def ahapaldiak(testua: str, lerro_kopurua: int | None = None) -> list[str]:
    """BDBko testua ahapalditan. Lerro hutsak bereizle dira; goiburuak (hizlariak, 'Neurria:'…),
    '(bis)' eta oin-oharrak kendu. Bloke laburrak elkartzen dira batura zehatza bada (puntua 2 + 6);
    lerro hutsik gabeko bloke luzeak zatitzen dira multiploa bada."""
    blokeak, uneko = [], []
    for lerroa in testua.splitlines():
        lerroa = OHARRAK.sub("", lerroa).strip()
        lerroa = HIZLARIA.sub("", lerroa)
        if not lerroa:  # lerro hutsa: ahapaldi-bereizlea
            if uneko:
                blokeak.append(uneko)
            uneko = []
        elif not GOIBURUA.match(lerroa):  # goiburuak (izenak, 'Neurria:'…) kendu; puntutan-ariketetan
            uneko.append(lerroa)            # ahapaldi barruan agertzen dira

    if uneko:
        blokeak.append(uneko)
    if lerro_kopurua:
        elkartuak, i = [], 0
        while i < len(blokeak):
            b = blokeak[i]
            if len(b) < lerro_kopurua and i + 1 < len(blokeak) and len(b) + len(blokeak[i + 1]) == lerro_kopurua:
                b = b + blokeak[i + 1]
                i += 1
            elkartuak.append(b)
            i += 1
        blokeak = []
        for b in elkartuak:
            if len(b) > lerro_kopurua and len(b) % lerro_kopurua == 0:
                blokeak += [b[j:j + lerro_kopurua] for j in range(0, len(b), lerro_kopurua)]
            else:
                blokeak.append(b)
    return ["\n".join(b) for b in blokeak]


def main(bidea: str) -> None:
    erregistroak = [json.loads(l) for l in open(bidea, encoding="utf-8") if l.strip()]
    izenak = Counter(r.get("Neurria / Estrofaren izena", "—") for r in erregistroak)
    print(f"{len(erregistroak)} bertso-orri\n\nNeurriak BDBn:")
    for izena, n in izenak.most_common(15):
        print(f"  {n:4}  {izena}  → {neurri_izena(izena) or 'EZ DA EZAGUTZEN'}")

    for aldaera, kw in [("zorrotza (batua, lizentziarik gabe hitz barruan)", {"zorrotza": True}), ("lehenetsia (ahozko lizentziekin)", {})]:
        guztiak = ondo = lerro_kopuru_okerra = 0
        lizentziak, desbideratzeak, akats_motak = Counter(), Counter(), Counter()
        errima_bikoteak = Counter()
        hamarrekoak = etenik_gabe = 0
        for r in erregistroak:
            izena = neurri_izena(r.get("Neurria / Estrofaren izena", ""))
            if not izena:
                continue
            lerroak = 2 * neurria_puntuak(izena)
            for ah in ahapaldiak(r.get("testua", ""), lerroak):
                n = len(ah.splitlines())
                if n != lerroak and n % 2 == 0:  # estrofa aldatu du (3.2-3.3): puntu kopuru errealarekin
                    d = neurria(ah, f"{n // 2} puntuko {izena.split()[-1]}", **kw)
                else:
                    d = neurria(ah, izena, **kw)
                guztiak += 1
                hamarrekoak += sum(l.helburua == 10 and l.aukera is not None for l in d.lerroak)
                etenik_gabe += sum("etenik" in o for o in d.oharrak)
                ondo += d.ondo
                if any("lerro behar dira" in a for a in d.akatsak):
                    lerro_kopuru_okerra += 1
                    continue
                for l in d.lerroak:
                    if l.aukera:
                        lizentziak.update(b.mota for b in l.aukera.batuak)
                        lizentziak.update("diptongo_haustea" for _ in l.aukera.hautsiak)
                    else:
                        desb = (l.neurketa.gutxienez - l.helburua) if l.neurketa.gutxienez > l.helburua \
                            else (l.neurketa.gehienez - l.helburua)
                        desbideratzeak[desb] += 1
                for a in d.akatsak:
                    akats_motak[re.sub(r"^\d+\. lerroa: |\(.*\)|\d+", "#", a).strip()] += 1
                gakoa = d.errima.gakoa
                for j in d.errima.okerrak:
                    o = d.errima.oinak[j]
                    ona = next(x for x in d.errima.oinak if x.gakoa == gakoa)
                    eraso_a = "".join(_silabak_amaieratik(o.hitza)[0]) or "∅"
                    eraso_b = "".join(_silabak_amaieratik(ona.hitza)[0]) or "∅"
                    errima_bikoteak[f"{ona.hitza} / {o.hitza}   [{eraso_b}~{eraso_a}]"] += 1
        print(f"\n== {aldaera} ==")
        print(f"ahapaldiak: {guztiak}, ondo: {ondo} ({100 * ondo / max(guztiak, 1):.0f}%), "
              f"lerro-kopuru okerra: {lerro_kopuru_okerra}")
        print("lizentziak (ondo neurtutako lerroetan):", dict(lizentziak))
        print(f"etena 5/5: {etenik_gabe} / {hamarrekoak} 10eko lerrok ez dute ({100 * etenik_gabe / max(hamarrekoak, 1):.0f}%)")
        print("neurtu ezin diren lerroen desbideratzea (silabak):", dict(sorted(desbideratzeak.items())))
        print("akats motak:", akats_motak.most_common(6))
        print("errimatzen ez duten oinak (adibideak):")
        for k, n in errima_bikoteak.most_common(15):
            print(f"  {n:3}  {k}")


if __name__ == "__main__":
    main(sys.argv[1])
