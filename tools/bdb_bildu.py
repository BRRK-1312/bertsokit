"""BDBko (bdb.bertsozale.eus) bertsoak JSONL fitxategi batera bildu.

Bertsozale Elkartearen baimenarekin erabiltzeko. Ez du ezer instalatu behar (Python 3.10+).
Webgunearen robots.txt errespetatzen du: sitemap-a erabiltzen du, ez bilatzailea.

Erabilera:
    python bdb_bildu.py --proba                 # orrialde bat: HTML gorde eta emaitza erakutsi
    python bdb_bildu.py --muga 50               # lehen 50 bertsoak
    python bdb_bildu.py --muga 200 --ausaz      # 200 bertso ausaz (lagina)
    python bdb_bildu.py --muga 300 --ausaz --baztertu corpus/lagina.jsonl --irteera corpus/independentea.jsonl
    python bdb_bildu.py                         # dena (berriz abiaraz daiteke: lehendik dauden URLak saltatzen ditu)
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
import urllib.request
import html as htmllib
from pathlib import Path

SITEMAP = "https://bdb.bertsozale.eus/web/sitemap/view/bertso"
PROBA_URL = "https://bdb.bertsozale.eus/web/bertsoa/view/11s98g"
USER_AGENT = "bertsokit-bilduma/0.1 (github.com/BRRK-1312; Bertsozaleren baimenarekin)"
def eskuratu(url: str) -> str:
    eskaera = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(eskaera, timeout=30) as erantzuna:
        return erantzuna.read().decode("utf-8", errors="replace")


def _garbitu(zatia: str) -> str:
    zatia = re.sub(r"<br\s*/?>", "\n", zatia)
    zatia = htmllib.unescape(re.sub(r"<[^>]+>", " ", zatia))
    return "\n".join(re.sub(r"[ \t\xa0]+", " ", l).strip() for l in zatia.split("\n"))


def aztertu(html: str, url: str) -> dict:
    """Metadatuak (<dt>/<dd> bikoteak) eta bertsoaren testua (#transkripzioa, <hr>-ren ondoren)."""
    emaitza: dict = {"url": url}
    for etiketa, balioa in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", html, re.S):
        emaitza[_garbitu(etiketa).strip()] = " ".join(_garbitu(balioa).split())
    m = re.search(r'id="transkripzioa".*?<hr>(.*?)</div>', html, re.S)
    testua = _garbitu(m.group(1)).strip() if m else ""
    emaitza["testua"] = re.sub(r"\n{3,}", "\n\n", testua)  # lerro huts batek ahapaldiak bereizten ditu
    return emaitza


def sitemap_urlak(url: str = SITEMAP) -> list[str]:
    xml = eskuratu(url)
    urlak = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml)
    if "<sitemapindex" in xml:  # sitemap azpi-indizeak badaude
        return [u for azpi in urlak for u in sitemap_urlak(azpi)]
    return urlak


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--irteera", default="corpus/bdb.jsonl")
    ap.add_argument("--muga", type=int, default=0, help="gehienez zenbat bertso (0 = denak)")
    ap.add_argument("--ausaz", action="store_true", help="URLak nahastu (hazi finkoa) lagin bat hartzeko")
    ap.add_argument("--baztertu", action="append", default=[],
                    help="JSONL fitxategi bateko URLak saltatu (adib. kalibrazio-lagina, multzo independentea sortzeko)")
    ap.add_argument("--atsedena", type=float, default=2.0, help="segundoak eskaeren artean")
    ap.add_argument("--proba", action="store_true", help="orrialde bakarra probatu")
    args = ap.parse_args()

    if args.proba:
        html = eskuratu(PROBA_URL)
        Path("proba.html").write_text(html, "utf-8")
        print(json.dumps(aztertu(html, PROBA_URL), ensure_ascii=False, indent=2))
        print("\nHTMLa proba.html fitxategian gorde da.", file=sys.stderr)
        return 0

    irteera = Path(args.irteera)
    irteera.parent.mkdir(parents=True, exist_ok=True)
    eginak = set()
    if irteera.exists():
        eginak = {json.loads(l)["url"] for l in irteera.read_text("utf-8").splitlines() if l.strip()}
    for bidea in args.baztertu:
        eginak |= {json.loads(l)["url"] for l in Path(bidea).read_text("utf-8").splitlines() if l.strip()}

    urlak = [u for u in sitemap_urlak() if u not in eginak]
    if args.ausaz:
        random.Random(1312).shuffle(urlak)
    if args.muga:
        urlak = urlak[: args.muga]
    print(f"{len(eginak)} lehendik, {len(urlak)} jaisteko", file=sys.stderr)

    with irteera.open("a", encoding="utf-8") as f:
        for i, url in enumerate(urlak, 1):
            try:
                f.write(json.dumps(aztertu(eskuratu(url), url), ensure_ascii=False) + "\n")
                f.flush()
            except Exception as e:  # sareko akatsak: jarraitu eta hurrengoan berriz saiatu
                print(f"AKATSA {url}: {e}", file=sys.stderr)
            if i % 50 == 0:
                print(f"{i}/{len(urlak)}", file=sys.stderr)
            time.sleep(args.atsedena)
    return 0


if __name__ == "__main__":
    sys.exit(main())
