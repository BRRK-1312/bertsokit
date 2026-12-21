"""Garapen-multzoaren neurketa (0.4.2): abisuak, zigorrak, atzizkiak eta lema bera, eskuzko epaien aurka.

    python tools/multzo_independentea/neurtu.py hiztegiak/lexikoa.json [epaiak.json]

Abisua: epaia laranja edo gorria; zigorra: gorria; atzizkia eta lema bera: erlazio linguistikoa.
Lehentasuna: positibo faltsurik ez (P = 1,00), estaldura ahalik eta handiena.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
from bertsokit import Lexikoa, ahaidetasuna  # noqa: E402
from bertsokit.errima import aberastasun_doitua  # noqa: E402

LEHENETSIA = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "datuak",
                          "multzo-independentea-garapena-2026-12-21.json")


def main(lexikoa: str, epaiak: str = LEHENETSIA) -> None:
    L = Lexikoa.kargatu(lexikoa)
    R = []
    for k in json.load(open(epaiak, encoding="utf-8"))["bikoteak"]:
        R.append((k, ahaidetasuna(k["a"], k["b"], L), aberastasun_doitua(k["a"], k["b"], L)))

    def neurtu(izena, giza, iragarri):
        tp = sum(giza(r) and iragarri(r) for r in R)
        fp = sum(iragarri(r) and not giza(r) for r in R)
        fn = sum(giza(r) and not iragarri(r) for r in R)
        p = tp / (tp + fp) if tp + fp else 0.0
        e = tp / (tp + fn) if tp + fn else 0.0
        print(f"| {izena} | {p:.2f} | {e:.2f} | {tp} | {fp} | {fn} |")
        for k, ah, _ in R:
            if iragarri((k, ah, _)) and not giza((k, ah, _)):
                print(f"|   PF: {k['id']} {k['a']} / {k['b']} ({ah.arrazoia}) | | | | | |")

    print("| Neurria | Zehaztasuna | Estaldura | EP | PF | NF |\n|---|---|---|---|---|---|")
    neurtu("Abisuak (🟠 + 🔴)", lambda r: r[0]["balorazioa"] in ("laranja", "gorria"), lambda r: r[1].abisua)
    neurtu("Zigorrak (🔴)", lambda r: r[0]["balorazioa"] == "gorria", lambda r: r[1].zigorra)
    neurtu("Atzizki komuna", lambda r: r[0]["erlazioa"] == "atzizki_komuna", lambda r: bool(r[2].atzizki_komuna))
    neurtu("Lema bera", lambda r: r[0]["erlazioa"] == "lema_bera", lambda r: r[1].erlazioa == "lema_bera")


if __name__ == "__main__":
    main(*sys.argv[1:])
