"""FrequencyWords-en euskarazko zerrenda deskargatu, garbitu eta bertsokit hiztegi gisa gorde.

    python tools/hiztegia_prestatu.py                      # deskargatu eta eu_50k.json sortu
    python tools/hiztegia_prestatu.py --sarrera eu_50k.txt # deskargatu gabe, fitxategi lokaletik
    python tools/hiztegia_prestatu.py --zerrenda full      # eu_full.txt (handiagoa)

Emaitza (`--irteera`, lehenetsia: hiztegiak/frequencywords-eu-50k.json) behin sortuta, dena lineaz
kanpo dabil: `Hiztegia.kargatu(bidea)`.

Lizentzia: FrequencyWords-en edukia CC BY-SA 4.0 da (kodea MIT). Hiztegi eratorria ere CC BY-SA 4.0
da: aitortza eta aldaketak `metadatuak` blokean gordetzen dira. Ez gehitu hiztegi hau bertsokit-en
biltegira (MIT); `hiztegiak/` .gitignore-n dago.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from bertsokit import __version__  # noqa: E402
from bertsokit.hiztegia import Hiztegia  # noqa: E402

URLA = "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/eu/eu_{}.txt"
# Hitz alfabetikoak bakarrik (azentuak onartuta; garbitzean kentzen dira, ñ gordeta)
_ALFABETIKOA = re.compile(r"[a-zñáéíóúüàèìòù]+")


def irakurri(lerroak) -> tuple[list[tuple[str, int]], int]:
    hitzak, baztertuak = [], 0
    for lerroa in lerroak:
        zatiak = lerroa.split()
        if len(zatiak) != 2 or not zatiak[1].isdigit():
            baztertuak += 1
            continue
        hitza = zatiak[0].lower()
        if not _ALFABETIKOA.fullmatch(hitza):
            baztertuak += 1
            continue
        hitzak.append((hitza, int(zatiak[1])))
    return hitzak, baztertuak


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--zerrenda", choices=("50k", "full"), default="50k")
    p.add_argument("--sarrera", help="fitxategi lokala (bestela GitHub-etik deskargatu)")
    p.add_argument("--irteera", default=None)
    a = p.parse_args()

    url = URLA.format(a.zerrenda)
    if a.sarrera:
        with open(a.sarrera, encoding="utf-8") as f:
            lerroak = f.read().splitlines()
    else:
        print(f"Deskargatzen: {url}", file=sys.stderr)
        with urllib.request.urlopen(url) as r:
            lerroak = r.read().decode("utf-8").splitlines()

    hitzak, baztertuak = irakurri(lerroak)
    metadatuak = {
        "izena": f"FrequencyWords eu_{a.zerrenda} (bertsokit)",
        "iturria": "FrequencyWords, Hermit Dave — https://github.com/hermitdave/FrequencyWords",
        "jatorrizko_url": url,
        "corpusa": "OpenSubtitles2018 (http://opus.nlpl.eu/OpenSubtitles2018.php)",
        "lizentzia": "CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/)",
        "aitortza": "Hermit Dave, FrequencyWords (CC BY-SA 4.0). Eratorria: bertsokit-en "
                    "tools/hiztegia_prestatu.py, CC BY-SA 4.0 lizentziapean.",
        "aldaketak": [
            "minuskulaz",
            "hitz alfabetikoak bakarrik (zenbakiak, puntuazioa eta hitz anitzeko sarrerak kanpo)",
            "azentu-markak kenduta (ñ gordeta); forma bera duten sarreretan maiztasun handiena",
            "silabak bertsokit-ekin kalkulatuta (informazioa; kargatzean berriz kalkulatzen dira)",
        ],
        "sortua": datetime.date.today().isoformat(),
        "bertsokit": __version__,
        "jatorrizko_lerroak": len(lerroak),
        "baztertuak": baztertuak,
    }
    hiztegia = Hiztegia.sortu(hitzak, iturria="FrequencyWords", metadatuak=metadatuak)
    hiztegia.metadatuak["sarrerak"] = len(hiztegia)

    irteera = a.irteera or os.path.join("hiztegiak", f"frequencywords-eu-{a.zerrenda}.json")
    os.makedirs(os.path.dirname(irteera) or ".", exist_ok=True)
    with open(irteera, "w", encoding="utf-8") as f:
        json.dump(hiztegia.datuak(), f, ensure_ascii=False)
    print(f"{len(hiztegia)} sarrera → {irteera} ({baztertuak} lerro baztertuta)", file=sys.stderr)


if __name__ == "__main__":
    main()
