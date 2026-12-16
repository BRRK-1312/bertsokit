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

# Ebaluazio mailakatua (0.2.0+): bertso-eskolarako eta IArako
from bertsokit import ebaluatu, sailkatu

e = ebaluatu(bertsoa, "zortziko txikia")
e.puntuazioa  # 0–100, adib. 96.9
e.saria       # 0–1 (IArako saria)
e.neurria, e.errima, e.naturaltasuna, e.aberastasuna, e.etena   # dimentsioak, 0–100
e.lerroak[2].lizentziak                                          # ['sinalefa']
e.akats_kopurua, e.poto_kopurua                                  # akats formalak, potoak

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
| neurria | 30 | espero diren lerroetatik zuzenak (helburura irits daitezke, zifrarik eta hitz puskaturik gabe), lerro kopuru handienaren gainean (soberako lerroek ere zigortzen dute) |
| errima | 30 | erreferentziarekin eta elkarren artean errimatzen duten oinak |
| naturaltasuna | 20 | lizentzien zigorra lerroko (sinalefa 0,5, bokal berdinak 0,5, goranzko diptongoa 0,75, ea/oa 0,75, diptongo-haustea 2, pilaketa +0,5) |
| aberastasuna | 15 | oin-bikote guztien `aberastasuna()` (4 = 100), ordenarekiko independentea; potoek eta errimatzen ez dutenek 0 |
| etena | 5 | 10eko lerroetan 5/5 etena (ez badago 10eko lerrorik, pisuak berrnormalizatzen dira) |

Akats formal bakoitzak puntuazioa × 0,85 (lerro bakoitzak akats bakarra zenbatzen du; potoak ez dira akats gisa zenbatzen), eta potoak × 0,7 errepikapen bakoitzeko (oin bera hiru aldiz = bi errepikapen). **Bermea**: `ondo` ez bada, puntuazioa ≤ 99, beraz `saria` < 1; akats formala duen bertso batek ez du inoiz sari osoa lortzen. Pisu eta zigor guztiak `arauak.json`-en daude ("ebaluazioa"), eta balio esperimentalak dira, bertsolariekin kalibratzeko.

`sailkatu()`-k hautagaiak ordenatzen ditu (adib. hizkuntza-eredu batek sortuak): `top_k`, `ondo_bakarrik`, `errepikatuak_kendu`, `ondo_lehenetsi` (lehenetsia `True`: zuzenak lehenengo; ordenari bakarrik eragiten dio, ez puntuazioari). Ondoren puntuazio handiagoa; berdinketan: poto gutxiago, naturaltasun handiagoa, aberastasun handiagoa, kostu txikiagoa, jatorrizko ordena. Ez du inongo IA-eredurik behar.

## Hiztegiak eta errima-bilaketa (0.3.0)

bertsokit-ek ez dakar hiztegirik (paketea MIT eta arina da). Hiztegi bat kargatu edo sortu, eta dena lineaz kanpo dabil:

```python
from bertsokit import Hiztegia, errimak_bilatu, oinak_sortu

hiztegia = Hiztegia.kargatu("hiztegiak/frequencywords-eu-50k.json")  # edo Hiztegia.sortu(["etxea", ("hartu", 950), ...])

errimak_bilatu("bakoitza", hiztegia, silabak=3, aberastasuna_min=2, top_k=20)
# [ErrimaHautagaia(hitza='bikoitza', maiztasuna=…, naturala=3, gutxienez=3, gehienez=3,
#                  kostua=0, lizentziak=[], aberastasuna=5.0), …]

oinak_sortu(hiztegia, "zortziko txikia", azken_oina="bizitza", top_k=10)  # amaieratik planifikatu
oinak_sortu(["hartu", "sartu", "lortu", ...], "zortziko txikia", top_k=10)  # esplorazio librea
# [OinMultzoa(oinak=[…, 'bizitza'], aberastasuna=…, aberastasun_min=…, kostua=0, maiztasuna=…), …]
```

- **`errimak_bilatu(hitza, hiztegia, silabak=None, lizentziak=False, aberastasuna_min=0, top_k=None)`**: hitza bera kanpo (potoa). `silabak` silaba naturalak dira; `lizentziak=True` bada, lizentziekin iristen direnak ere bai, kostu eta lizentzia-motekin. Ordena: kostu txikiena, aberastasun handiena, maiztasun handiena, alfabetikoa.
- **`oinak_sortu(hitzak, neurria, azken_oina=None, silabak=None, lizentziak=False, top_k=10, hautagai_muga=200)`**: oin kopurua neurritik; bikote guztiek errimatzen dute (bateragarritasuna ez da iragankorra) eta potorik ez. `silabak` eman ezean, oin bakoitzak puntuaren lerro laburrean sartu behar du. `azken_oina` zerrendatik kanpokoa izan daiteke. Ordena: aberastasun-batezbestekoa, bikoterik txarrena, kostua, maiztasuna, alfabetoa. Bilaketa zehatza (adarkatu eta mugatu); `hautagai_muga` errima-sail bakoitzeko hautagai kopurua mugatzen du: **200 (lehenetsia) bilaketa bizkorra** da, zehatza hautatutako azpimultzoan baina ez nahitaez hiztegi osoan; **`None` bilaketa osoa** da hiztegi osoan (sail handietan motela).
- Indizea kargatzean sortzen da (errima-sailak). 50.000 hitz: Python ~1,3 s kargatzeko, bilaketa 10–60 ms, `oinak_sortu` azken oinarekin 0,1–0,3 s; TS ~3 aldiz azkarrago.
- Hiztegi-formatua (JSON): `{"metadatuak": {…}, "sarrerak": [{"hitza", "maiztasuna", "silabak", "iturria"}]}`. Silabak kargatzean berriz kalkulatzen dira.

**FrequencyWords** (OpenSubtitles2018-tik ateratako 50.000 forma, deklinatuak barne) prestatzeko:

```bash
python tools/hiztegia_prestatu.py   # → hiztegiak/frequencywords-eu-50k.json
```

### Errimaren kalitatea (0.3.1, esperimentala)

Irizpideek (4.3) atzizkiak eta hitz-elkarketa errima-baliabide gisa onartzen dituzte; beraz hauek **ez dira akatsak** (`ondo` ez da aldatzen), aberastasunaren doikuntza eta abisuak baizik:

| Bikotea | Tratamendua |
|---|---|
| etxea / etxea | potoa (× 0,7 puntuazioan, lehen bezala) |
| etxea / jatetxea, apurtu / lapurtu | **barne-errepikapena**: hitz bat bestearen amaieran osorik (laburrak ≥ 4 letra eta ≥ 2 silaba) → aberastasuna × 0,6, **bilaketan bakarrik** (`errimak_bilatu`, `oinak_sortu`, `aberastasun_doitua`) |
| hartzera / sartzera / jotzera | **atzizki bera** (-tzera, -tzea, -arentzat, -aritza, -etaraino…): atzizkiaren zatia × 0,85 (2 oin), 0,6 (3), 0,4 (4+); atzizki komun luzeena bakarrik; aurreko bat-etortzeak bere balioa gordetzen du |
| pilotaleku / topaleku, hartu / sartu | doikuntzarik ez |

```python
from bertsokit import aberastasun_doitua
aberastasun_doitua("etxea", "jatetxea")
# AberastasunDoitua(aberastasuna=4.0, aberastasun_doitua=2.4, barne_errepikapena=True,
#                   atzizki_komuna=None, potoa=False, faktorea=0.6)
```

`aberastasuna()` fonetikoa ez da aldatzen. Atzizki-errepikapena: `errimak()`-ek `atzizki_errepikapenak` ematen ditu, `neurria()`-k abisu gisa (`oharrak`), eta `ebaluatu()`-ren aberastasuna (15 %) faktorearekin doitzen da. Barne-errepikapena testu-katean oinarritzen da, eta BDBn ahapaldien ~%19an agertzen da, gehienak kasualitatez (*antza / konfiantza*, *atean / batean*); beraz **ez du abisurik ematen ezta `ebaluatu()` zigortzen** analisi morfologikoa izan arte. `errimak_bilatu()`-k eta `oinak_sortu()`-k aberastasun doituaren arabera ordenatzen dute; `kalitate_iragazkia=False` aukerarekin, fonetikoaren arabera (bi ordenak alderatzeko). Faktoreak eta atzizki-zerrenda `arauak.json`-en daude (`errima_kalitatea`).

Datuen lizentzia **CC BY-SA 4.0** da (Hermit Dave, FrequencyWords); hiztegi eratorriak aitortza, iturria eta aldaketak `metadatuak`-en gordetzen ditu, eta ez da bertsokit-en paketeetan banatzen. Hiztegi propioak eta pribatuak ere erabil daitezke formatu berarekin.

## Morfologia (0.4.0, esperimentala)

Motor propio arina (MIT, lineaz kanpo, Python eta TS emaitza berdinekin): atzizki bat kendu (deklinabidea, aditz-izena, partizipioa, forma jokatu ohikoenak) eta lema-hautagaiak lema-lexiko batean egiaztatu. Arauak `arauak.json`-en ("morfologia"). Lexikoa kanpokoa da:

```bash
python tools/lexikoa_prestatu.py   # Open Data Euskadi (CC BY 4.0) → hiztegiak/opendata-euskadi-lexikoa.json (46.889 lema)
```

```python
from bertsokit import Lexikoa, morfologia, ahaidetasuna, neurria, errimak_bilatu

lexikoa = Lexikoa.kargatu("hiztegiak/opendata-euskadi-lexikoa.json")
m = morfologia("etxeetatik", lexikoa)
m.lema, m.kategoria, m.atzizkiak, m.osagaiak, m.anbiguoa      # 'etxe', 'IZE', ['etatik'], [], False
morfologia("jatetxea", lexikoa).osagaiak                      # ['jan', 'etxe'] (egiaztatua)

ah = ahaidetasuna("etxea", "jatetxea", lexikoa)
ah.erlazioa, ah.egoera, ah.abisua, ah.zigorra, ah.lema           # 'elkartu_egiaztatua', 'egiaztatua', True, True, 'etxe'
ah.arrazoia, ah.analisia_a, ah.analisia_b                      # 'elkartu_egiaztatuak:jatetxe' + erabilitako analisiak
ahaidetasuna("hartu", "hartzera", lexikoa).egoera              # 'posiblea' (hartzera: hartz / hartu / hartze)
ahaidetasuna("estrategia", "egia", lexikoa).zigorra            # False: elkartu ondorioztatua, ez egiaztatua
```

`ahaidetasuna()` (0.4.1) analisi guztiak kontuan hartzen ditu, simetrikoa da, eta **ahaidetasuna eta zigorra bereizten ditu**:

| Erlazioa | Abisua (`neurria`) | Zigorra (bilaketa) |
|---|---|---|
| Potoa zehatza | bai | bai |
| Elkartu egiaztatua (`elkartu_egiaztatuak.json`), bi hitzen lehen analisian | bai | bai |
| Lema bera, lema bakarrarekin (*nabil / dabil*) | bai | ez |
| Lema bera posiblea (beste lema-hautagai batzuk: *bada*, *hartzera*) | ez (informazioa) | ez |
| Erregelaz ondorioztatutako elkartua, osagai komuna | ez (informazioa) | ez |
| Kointzidentzia grafikoa (*antza / konfiantza*), erlaziorik ez, zehaztugabea | ez | ez |

- `egoera`: `egiaztatua`, `posiblea`, `ez` edo `zehaztugabea` (bietako bat lexikoan ez dago).
- **Egiaztatutako elkartuak** fitxategi deklaratibo batean daude, iturriarekin (`src/bertsokit/data/elkartu_egiaztatuak.json`: *jatetxe*, *konponbide*, *putakume*); zerrenda propioa ere eman daiteke: `Lexikoa.kargatu(bidea, elkartuak={...})`.
- **`lexikoa=` aukerakoa** `neurria()`, `errimak()`, `aberastasun_doitua()`, `errimak_bilatu()` eta `oinak_sortu()`-n: bilaketan `zigorra` duten bikoteak bakarrik zigortzen dira; atzizkiak oinarria lexikoan badago bakarrik (*hartzera* bai, *atzera* ez); `neurria()`-k abisuak ematen ditu ("lema bera", "osagai errepikatua"). `ebaluatu()` ez da aldatzen.
- Ebaluazioa (UD Basque-BDT test, 12.229 izen/izenondo/aditz/adberbio; Open Data Euskadi lexikoa): lema zuzena hautagaien artean **%90,9**, lehena **%86,4** (Apertium: %85,3). Eskuz epaitutako 74 bikote (`docs/datuak/`, `tools/morfologia_berrikuspena.py`): 74/74 ados. BDBn, abisuak ahapaldien %1,1ean, eta 2 bikote zigortuak bakarrik. Xehetasunak: [docs/ebaluazioa.md](docs/ebaluazioa.md).
- `tools/apertium_konparatu.py`: Apertium-ekin alderatzeko (GPL, kanpoko tresna; ez da paketean sartzen).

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
