"""Ahaidetasun morfologikoa eskuzko epaien aurka (erregresio-multzoa).

    python tools/morfologia_berrikuspena.py hiztegiak/opendata-euskadi-lexikoa.json [docs/datuak/morfologia-berrikuspena-2026-12-15.json]

Itxaropenak epai bakoitzeko:
- errepikapena: zigorra = True
- lema_bera: erlazioa = lema_bera eta zigorra = False (abisua egiaztatua denean bakarrik)
- elkartua_beste_adiera: zigorra = False
- erlaziorik_ez: zigorra = False eta abisua = False (erlazio "posiblea" informazioa da, eta bereiz zerrendatzen da)
"""

from __future__ import annotations

import collections
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from bertsokit import Lexikoa, ahaidetasuna  # noqa: E402

MULTZOA = os.path.join(os.path.dirname(__file__), "..", "docs", "datuak", "morfologia-berrikuspena-2026-12-15.json")


def ados(epaia: str, ah) -> bool:
    if epaia == "errepikapena":
        return ah.zigorra
    if epaia == "lema_bera":
        return ah.erlazioa == "lema_bera" and not ah.zigorra
    if epaia == "elkartua_beste_adiera":
        return not ah.zigorra
    return not ah.zigorra and not ah.abisua


def main(lexikoa_bidea: str, multzoa: str = MULTZOA) -> int:
    lexikoa = Lexikoa.kargatu(lexikoa_bidea)
    bikoteak = json.load(open(multzoa, encoding="utf-8"))["bikoteak"]
    guztira, onak, hutsak, info = collections.Counter(), collections.Counter(), [], []
    for b in bikoteak:
        ah = ahaidetasuna(b["a"], b["b"], lexikoa)
        guztira[b["epaia"]] += 1
        if ados(b["epaia"], ah):
            onak[b["epaia"]] += 1
            if b["epaia"] == "erlaziorik_ez" and ah.egoera == "posiblea":
                info.append(f"{b['a']} / {b['b']}: {ah.erlazioa} posiblea ({ah.arrazoia}), abisurik eta zigorrik gabe")
        else:
            hutsak.append(f"{b['a']} / {b['b']}: epaia {b['epaia']}, bertsokit {ah.erlazioa} ({ah.egoera}, "
                          f"zigorra={ah.zigorra}, abisua={ah.abisua})")
    print("| Epaia | Bikoteak | Ados |")
    print("|---|---|---|")
    for e in ("errepikapena", "lema_bera", "elkartua_beste_adiera", "erlaziorik_ez"):
        print(f"| {e} | {guztira[e]} | {onak[e]} |")
    print(f"| **guztira** | {sum(guztira.values())} | {sum(onak.values())} |")
    for h in hutsak:
        print("- hutsa:", h)
    for i in info:
        print("- informazioa:", i)
    return len(hutsak)


if __name__ == "__main__":
    sys.exit(1 if main(*sys.argv[1:]) else 0)
