"""Open Data Euskadi-ko lexikoak (Eusko Jaurlaritzaren itzultzaile automatikoa) deskargatu eta bertsokit
lema-lexiko gisa gorde (`Lexikoa.kargatu`).

    python tools/lexikoa_prestatu.py                             # eu-es eta eu-en deskargatu → hiztegiak/
    python tools/lexikoa_prestatu.py --sarrera eu-es.tbx eu-en.tbx   # fitxategi lokaletatik

Lizentzia: CC BY 4.0 (Eusko Jaurlaritza, Open Data Euskadi). Lexiko eratorriak aitortza, lizentziaren
esteka eta aldaketak `metadatuak` blokean gordetzen ditu. Ez gehitu biltegira: `hiztegiak/` .gitignore-n.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from bertsokit import __version__  # noqa: E402
from bertsokit.morfologia import Lexikoa  # noqa: E402

URLA = ("https://opendata.euskadi.eus/contenidos/ds_recursos_linguisticos/"
        "itzultzaile_automatikoa_lexiko/opendata/{}.tbx")
KATALOGOA = ("https://opendata.euskadi.eus/catalogo/-/"
             "lexicos-bilingues-del-traductor-automatico-del-gobierno-vasco/")
KATEGORIAK = {"noun": "IZE", "adjective": "ADJ", "verb": "ADI", "adverb": "ADB", "determiner": "DET"}
_XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"


def irakurri_tbx(iturria) -> tuple[list[tuple[str, str]], int]:
    """(lema, kategoria) euskarazko langSet guztietatik; sarrera kopurua ere bai."""
    sarrerak, n = [], 0
    for _, el in ET.iterparse(iturria, events=("end",)):
        if el.tag != "langSet":
            continue
        if el.get(_XML_LANG, "").lower() == "eu":
            for tig in el.iter("tig"):
                terma = tig.findtext("term")
                pos = next((t.text for t in tig.iter("termNote") if t.get("type") == "partOfSpeech"), None)
                if terma:
                    n += 1
                    sarrerak.append((terma.strip(), KATEGORIAK.get((pos or "").strip(), (pos or "").strip().upper())))
        el.clear()
    return sarrerak, n


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--sarrera", nargs="*", help="TBX fitxategi lokalak (bestela eu-es eta eu-en deskargatu)")
    p.add_argument("--irteera", default=os.path.join("hiztegiak", "opendata-euskadi-lexikoa.json"))
    a = p.parse_args()

    iturriak = a.sarrera or [URLA.format(z) for z in ("eu-es", "eu-en")]
    guztiak, jatorrizkoak = [], 0
    for it in iturriak:
        print(f"Irakurtzen: {it}", file=sys.stderr)
        if it.startswith("http"):
            with urllib.request.urlopen(it) as r:
                sarrerak, n = irakurri_tbx(r)
        else:
            with open(it, "rb") as f:
                sarrerak, n = irakurri_tbx(f)
        guztiak += sarrerak
        jatorrizkoak += n

    metadatuak = {
        "izena": "Open Data Euskadi lema-lexikoa (bertsokit)",
        "iturria": "Eusko Jaurlaritza — Itzultzaile automatikoaren lexiko elebidunak (Open Data Euskadi)",
        "katalogoa": KATALOGOA,
        "jatorrizko_fitxategiak": [os.path.basename(i) for i in iturriak],
        "lizentzia": "CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)",
        "aitortza": "Eusko Jaurlaritza / Gobierno Vasco, Open Data Euskadi (CC BY 4.0). Eratorria: bertsokit-en "
                    "tools/lexikoa_prestatu.py.",
        "aldaketak": [
            "euskarazko terminoak bakarrik (langSet xml:lang=eu); itzulpenak eta gai-arloak kenduta",
            "hitz bakarreko terminoak bakarrik (hitz anitzekoak eta zenbakidunak kanpo)",
            "minuskulaz eta azentu-markarik gabe (ñ gordeta); forma bera duten sarrerak batuta",
            "kategoriak: noun→IZE, adjective→ADJ, verb→ADI, adverb→ADB, determiner→DET",
        ],
        "sortua": datetime.date.today().isoformat(),
        "bertsokit": __version__,
        "jatorrizko_sarrerak": jatorrizkoak,
    }
    lexikoa = Lexikoa.sortu(guztiak, metadatuak)
    lexikoa.metadatuak["lemak"] = len(lexikoa)
    os.makedirs(os.path.dirname(a.irteera) or ".", exist_ok=True)
    with open(a.irteera, "w", encoding="utf-8") as f:
        json.dump(lexikoa.datuak(), f, ensure_ascii=False)
    print(f"{jatorrizkoak} sarrera → {len(lexikoa)} lema → {a.irteera}", file=sys.stderr)


if __name__ == "__main__":
    main()
