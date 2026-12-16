"""bertsokit-en motor morfologikoa Apertium-ekin alderatu (lema-hautagaiak), CoNLL-U multzo batean.

    python tools/apertium_konparatu.py eu_bdt-ud-test.conllu hiztegiak/opendata-euskadi-lexikoa.json

Apertium (GPL) kanpoko tresna gisa bakarrik: `lt-proc` eta euskarazko analizatzailea instalatuta behar dira
(Debian/Ubuntu: `apt install lttoolbox apertium-eu-es`). Ez da bertsokit-en paketeetan sartzen.
Neurtzen dena: erreferentziako lema hautagaien artean dagoen (eta bertsokit-en kasuan, lehena den).
UD Basque-BDT: CC BY-NC-SA 3.0, ebaluaziorako bakarrik (ez banatu).
"""

from __future__ import annotations

import collections
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from bertsokit import Lexikoa, morfologia  # noqa: E402

ANALIZATZAILEA = "/usr/share/apertium/apertium-eu-es/eu-es.automorf.bin"
KATEGORIAK = ("NOUN", "ADJ", "VERB", "ADV")


def conllu(bidea: str):
    with open(bidea, encoding="utf-8") as f:
        for lerroa in f:
            z = lerroa.rstrip("\n").split("\t")
            if len(z) > 5 and z[0].isdigit() and z[3] in KATEGORIAK and z[1].isalpha():
                yield z[1].lower(), z[2].lower(), z[3]


def apertium(formak: list[str], analizatzailea: str = ANALIZATZAILEA) -> list[set[str]]:
    """Forma bakoitzeko Apertium-en lema-hautagaiak (bat lerro bakoitzeko)."""
    sarrera = "\n".join(formak) + "\n"
    irteera = subprocess.run(["lt-proc", "-a", analizatzailea], input=sarrera, capture_output=True,
                             text=True, check=True).stdout
    emaitza = []
    for lerroa in irteera.split("\n")[: len(formak)]:
        lemak = set()
        for unitatea in re.findall(r"\^([^$]*)\$", lerroa):
            for analisia in unitatea.split("/")[1:]:
                if not analisia.startswith("*"):  # *ezezaguna
                    lemak.add(re.split(r"<", analisia, maxsplit=1)[0].lower().split("+")[0])
        emaitza.append(lemak)
    return emaitza


def main(conllu_bidea: str, lexikoa_bidea: str) -> None:
    lexikoa = Lexikoa.kargatu(lexikoa_bidea)
    datuak = list(conllu(conllu_bidea))
    ap = apertium([f for f, _, _ in datuak])
    n, gu, gu1, apk, bietan = (collections.Counter() for _ in range(5))
    for (forma, lema, pos), ap_lemak in zip(datuak, ap):
        m = morfologia(forma, lexikoa)
        gure = [a.lema for a in m.analisiak]
        n[pos] += 1
        gu[pos] += lema in gure
        gu1[pos] += bool(gure) and gure[0] == lema
        apk[pos] += lema in ap_lemak
        bietan[pos] += lema in gure or lema in ap_lemak
    print("| Kategoria | Kasuak | bertsokit (hautagaietan) | bertsokit (lehena) | Apertium (hautagaietan) | Biak batera |")
    print("|---|---|---|---|---|---|")
    for pos in KATEGORIAK + ("guztira",):
        k = (lambda c: sum(c.values())) if pos == "guztira" else (lambda c: c[pos])
        t = k(n)
        print(f"| {pos} | {t} | {100 * k(gu) / t:.1f}% | {100 * k(gu1) / t:.1f}% | {100 * k(apk) / t:.1f}% "
              f"| {100 * k(bietan) / t:.1f}% |")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
