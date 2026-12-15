# bertsokit

Bertsolaritzarako neurria eta errima: silabak zenbatu, errimak aurkitu eta estrofak egiaztatu.
*Métrica y rima para bertsolaritza · Meter and rhyme for Basque improvised verse.*

> Garapen goiztiarrean (0.x): API-a alda daiteke bertsio txikien artean.
>
> [PyPI](https://pypi.org/project/bertsokit/) · [npm](https://www.npmjs.com/package/bertsokit) · [Aldaketak](CHANGELOG.md)

### Python

```bash
pip install bertsokit
```

```python
from bertsokit import silabak

n = silabak("zure etxea")
n.naturala            # 5   zu-re-e-txe-a
n.gutxienez           # 4   sinalefa batekin
n.lortu(4).batuak     # (Lotura(mota='sinalefa', kostua=1, etiketa='zure‿etxea'),)

from bertsokit import errimatzen_dute, neurria

errimatzen_dute("maiatz", "behatz")   # True
errimatzen_dute("gaztea", "gaztia")   # False
aberastasuna("hila", "bila")          # 3.0  (zenbat eta handiagoa, errima aberatsagoa)
aberastasuna("lege", "hobe")          # 1.5

d = neurria(bertsoa, "zortziko txikia")   # edo "hamarreko handia", "6 puntuko handia"…
d.ondo        # False
d.akatsak     # ['3. lerroa: 7 silaba behar, 8–10 ditu',
              #  '6. lerroa: ez du errimatzen (ninduen)',
              #  'poto posiblea: hartu (2. eta 8. lerroak)']
d.oharrak     # abisuak, ez akatsak: ['1. lerroa: ez dago etenik 5/5 (hitz baten erdian)', …]

# Ebaluazio mailakatua (0.2.0): bertso-eskolarako eta IArako
from bertsokit import ebaluatu, sailkatu

e = ebaluatu(bertsoa, "zortziko txikia")
e.puntuazioa  # 0–100, adib. 96.9
e.saria       # 0–1 (IArako saria)
e.neurria, e.errima, e.naturaltasuna, e.aberastasuna, e.etena   # dimentsioak, 0–100
e.lerroak[2].lizentziak                                          # ['sinalefa']

onenak = sailkatu(hautagaiak, "zortziko txikia", top_k=10, ondo_bakarrik=True, errepikatuak_kendu=True)
onenak[0].testua, onenak[0].ebaluazioa.puntuazioa
```

### JavaScript / TypeScript

```bash
npm install bertsokit
```

```js
import { silabak, errimatzenDute, aberastasuna, neurria } from "bertsokit";

silabak("zure etxea").naturala;          // 5
errimatzenDute("maiatz", "behatz");      // true
aberastasuna("hila", "bila");            // 3
neurria(bertsoa, "zortziko txikia", { zorrotza: false }).akatsak;
```

API bera da; izen konposatuak camelCase-n (`errimatzenDute`, `banatzeKostua`) eta aukerak objektu batean (`{ h, zorrotza }`).

## Ebaluazio mailakatua

`neurria()` balidatzaile formala da (ondo / akatsak). `ebaluatu()`-k puntuazio azalgarria ematen du, dimentsioka eta lerroz lerro:

| Dimentsioa | Pisua | Zer neurtzen du |
|---|---|---|
| neurria | 30 | helburuko silaba-kopurura irits daitezkeen lerroak |
| errima | 30 | erreferentziarekin eta elkarren artean errimatzen duten oinak |
| naturaltasuna | 20 | lizentzien zigorra lerroko (sinalefa 0,5, bokal berdinak 0,5, goranzko diptongoa 0,75, ea/oa 0,75, diptongo-haustea 2, pilaketa +0,5) |
| aberastasuna | 15 | ondoz ondoko oinen `aberastasuna()` (4 = 100); potoek 0 |
| etena | 5 | 10eko lerroetan 5/5 etena (ez badago 10eko lerrorik, pisuak berrnormalizatzen dira) |

Potoa zigor bereizia da: puntuazioa × 0,7 errepikapen bakoitzeko (oin bera hiru aldiz = bi errepikapen). Pisu eta zigor guztiak `arauak.json`-en daude ("ebaluazioa"), eta balio esperimentalak dira, bertsolariekin kalibratzeko.

`sailkatu()`-k hautagaiak ordenatzen ditu (adib. hizkuntza-eredu batek sortuak): `top_k`, `ondo_bakarrik`, `errepikatuak_kendu`. Berdinketan: poto gutxiago, naturaltasun handiagoa, aberastasun handiagoa, kostu txikiagoa, jatorrizko ordena. Ez du inongo IA-eredurik behar.

## Arauak

Bertsozale Elkartearen *Epaitzeko irizpideak* (Txapelketa Nagusia 2017) jarraitzen ditu, BDBko 300 bertsorekin doituta eta EKE eta ahozkoliteratura.eus-en arauekin osatuta:

- Hitz barruan diptongoa ez da hausten (*ga-ur*) — 3.10. BDBn agertzen denez (*ba-i-na*), lizentzia garestia da (kostua 2).
- Hitzen arteko sinalefa lizentzia da, "bere neurrian" — 3.6. Horregatik du kostua.
- `h` isila (lehenetsia) edo aspiratua: `silabak(..., h="aspiratua")` — 3.5.
- Hiatoaren ahozko laburketak lizentziak dira, kostuarekin: goranzko diptongoak (*me-dia-ti-ko*), ea/oa → ia/ua (*egunean*, *joan*), bokal berdinak (*lehen* → *len*) — 2.1 eta 3.10. `zorrotza=True`: horiek gabe.
- Estrofak: N puntu, handikoak 10/8 eta txikikoak 7/6 — 3.1. Hitza lerro-amaieran puskatzea akatsa da — 3.9.
- Errima: azken silabako kontsonanteak hoskide eta bokala bera; "a" bada, aurreko bokalak ere bai, kontsonantez bukatzen ez bada ("k" salbu) — 4.2.
  - Familiak: PTK · BDGR (+rr) · S X Z TS TX TZ · N M · L LL.
  - BDBtik: silaba itxia edo diptongoa bada, erasoak ez du axola (*lehen / hemen*); azken-aurreko diptongoak bere edozein bokalekin errimatzen du (*hitza / bakoitza*); *ta* eta *ba* aurreko hitzari itsasten zaizkio (*jota / jo ta*).
- Aberastasuna (`aberastasuna()`): amaieratik partekatutako hotsak; kontsonante berdina 1, familia hertsi berekoa 0.5, BDBko familia zabalduan bakarrik 0.25 (EKE, ahozkoliteratura.eus).
- Etena: handikoen 10eko lerroetan 5/5 — abisua (`d.oharrak`), doinuaren araberakoa baita (3.4).
- Laguntzaile monosilaboek (da, du, naiz…) errimatzen dute, baina errepikatuz gero poto dira aurreko hitzek errimatzen ez badute — 4.11.

Arauak `src/bertsokit/data/arauak.json` fitxategian daude, iturri bakarrean: JavaScript paketeak `js/scripts/sync-arauak.mjs`-ekin sortzen du `js/src/arauak.ts`. Bi paketeek `fixtures/` karpetako proba berak gainditzen dituzte.

## Garapena

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest
```

JavaScript:

```bash
cd js
npm install
npm test        # vitest, fixture berekin
npm run build   # dist/ (ESM + .d.ts)
```

## Ebaluazioa

BDBko 300 bertso independentetan: benetako ahapaldien %78,8 onartzen ditu; errima okerrak eta potoak ia %100 detektatzen ditu; silaba bat gehiago edo gutxiago duten lerroen erdia inguru lizentzia batek xurgatzen du. Xehetasunak: [docs/ebaluazioa.md](docs/ebaluazioa.md).

## Argitaratzea

1. Bertsioa igo `pyproject.toml`, `src/bertsokit/__init__.py` eta `js/package.json` fitxategietan, eta `CHANGELOG.md` eguneratu.
2. GitHub-en release bat sortu `vX.Y.Z` etiketarekin. `argitaratu` workflow-ak PyPIn argitaratzen du eta npm-n ilaran jartzen du (*staged publishing*).
3. npm-n bertsioa onartu 2FArekin: paketearen orrian edo `npm stage approve <id>`.

## Lizentzia

MIT
