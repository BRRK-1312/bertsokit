# Aldaketak

## 0.4.2 — garapenean

500 bikoteko multzo independentearen garapen-zatiaren (300) arabera. Lehentasuna berbera: positibo faltsurik ez. `ebaluatu()` ez da aldatzen (8.238 ebaluazio, 0 aldaketa).

- **Forma jokatuak**: zerrenda itxia zabalduta (izan, edin, ukan NOR-NORK / NOR-NORI-NORK, egon, eduki, jakin, joan, etorri, ibili, eraman) eta mendeko formak (`jokatu_afixuak`): *bait-du*, *ba-lira*, *bai-legoen*, *zuen-ak*, *dute-la*, *zue-la* (zuen), *dagoen-aren*. Afixuak kenduta oinarria zerrendan egon behar da; analisi hauek lexikokoen ondoren. *hau* (erakuslea) ez da *ukan* gisa hartzen.
- **Lema bera egiaztatua** lema hori bien lehen analisia denean ere, beste hautagaiak haren aditz-izenak badira bakarrik (*abiatzeko / abiatuko*; *bada / gara* posiblea jarraitzen du: *gar*). `arrazoia`: `lehen_analisiak`.
- **Izen-atzizki berriak**: -rekiko, -arekiko, -ekiko, -zko, -ezko, -engan, -rengan, -arengan, -engandik, -etarik, -tarik, -entzako, -rentzako, -arentzako, -otan, -oetan, -enean, -enetan.
- **Osagai gardenak** (`osagaia.osagai_gardenak`: leku, toki, ontzi, gailu, behar): osagai horiekin erregelaz ondorioztatutako elkartua egiaztatutzat (abisua eta zigorra): *lekua / bizilekua*, *tokia / geltokia*. *gabe* atzizki eratorle gisa (*errugabe* ez da elkartua).
- **Aldaerak** (`aldaerak.json`, iturriarekin; `Lexikoa(..., aldaerak=...)`): aldaera grafiko edo dialektala lema nagusiarekin lematizatzen da (eskubi → eskuin, joku → joko, aurrikusi → aurreikusi, hilabe → hilabete, haundi → handi; garapen-multzotik bakarrik). Lema bera aldaeraren bidez eta atzizki bera (*jokurik / jokorik*, *aurreikusitako / aurrikusitako*) → `aldaera` erlazio berria: abisua eta zigorra, lehen analisietan (`neurria()`: "aldaera bera"). Atzizki desberdinarekin (*eskuinean / eskubian*, *handiengatik / haundirik*) → lema bera, abisua.
- **Elkartu egiaztatu berriak** (garapen-multzotik, iturriarekin): edalontzi, itsasontzi, bizileku, igerileku, eserleku, geltoki, kilometro, ordenagailu, eginbehar, betebehar, etxekoandre.
- **Atzizki-errepikapena**: -tasun, -tasunak, -garri, -garria, -garriak, -keta, -tsu, -dura, -tuta, -tzen, -mena, **lexikoarekin bakarrik** (`lexikoarekin_bakarrik`: lexikorik gabe *nintzen / sentitzen* ez da -tzen; horregatik `ebaluatu()` ez da aldatzen). Eratorleak (`eratorleak`) oinarria lexikoan egon gabe ere, oinarria ≥ 3 letra bada (*xarman-garri*).
- Neurketa (garapena, `tools/multzo_independentea/neurtu.py`): abisuak estaldura 0,31 → 0,77, zigorrak 0 → 0,81, atzizki komuna 0,08 → 0,79, lema bera 0,46 → 0,86; zehaztasuna 1,00 guztietan (positibo faltsurik ez). UD Basque-BDT (test): lema hautagaietan %90,9 → %92,4, lehena %86,4 → %87,7.
- `docs/datuak/multzo-independentea-garapena-2026-12-21.json`: garapen-zatiaren epaiak (hitzak eta epaiak, bertso-lerrorik gabe).
- **Ebaluazioa** (200, erregelak izoztuta, behin): abisuak 0,31 → 0,50, zigorrak 0,17 → 0,17, atzizkiak 0,09 → 0,57, lema bera 0,45 → 0,67; abisu eta zigorretan positibo faltsurik ez. Zigorren hobekuntza ez da orokortzen (`docs/ebaluazioa.md`). `docs/datuak/multzo-independentea-ebaluazioa-2026-12-21.json`.

## 0.4.1 — 2026-12-16

Morfologiaren fidagarritasuna (laugarren berrikuspena eta 74 bikoteren eskuzko epaiak). Lehentasuna: positibo faltsuak murriztea, errepikapen gutxiago detektatzearen kostuan ere. `ebaluatu()` ez da aldatzen.

- `ahaidetasuna()` berria: `erlazioa`, `egoera` (egiaztatua / posiblea / ez / zehaztugabea), **`abisua` eta `zigorra` bereizita**, `lema`, `osagai_komuna`, `atzizki_komuna`, `arrazoia` eta erabilitako analisiak (`analisia_a`, `analisia_b`). Analisi guztiak kontuan hartzen ditu eta simetrikoa da.
- Erregelaz ondorioztatutako elkartuek ez dute zigortzen (eskuzko berrikuspenean 13tik 1 bakarrik zen errepikapena): `posiblea`. Zigortzen dutenak: potoa zehatza eta **egiaztatutako elkartuak**, fitxategi deklaratibo bereizi batean iturriarekin (`elkartu_egiaztatuak.json`: jatetxe, konponbide, putakume), bi hitzen lehen analisian bakarrik. `Lexikoa(..., elkartuak=...)` zerrenda propioa onartzen du.
- Lema bera: `egiaztatua` (abisua) bi hitzek lema bakarra dutenean (*nabil / dabil*); `posiblea` (informazioa) beste hautagai batzuk daudenean (*bada / gara*, *hartu / hartzera*).
- Atzizki eratorleak (*-tasun*, *-keta*, *-kizun*, *-keria*, *-garri*, *-tzaile*, *-kuntza*) ez dira elkartu-osagaiak.
- `Morfologia` aldaezina (cachea ezin da kanpotik aldatu; TSn `Object.freeze`).
- `Lexikoa.sortu()` eta `tools/lexikoa_prestatu.py`: zenbakidun sarrerak garbitu aurretik baztertzen dira (MP3 ez da *mp* bihurtzen): 46.889 lema.
- `Analisia.elkarketa`: egiaztatua / ondorioztatua.
- `docs/datuak/morfologia-berrikuspena-2026-12-15.json` (74 bikote, hitzak eta epaiak) eta `tools/morfologia_berrikuspena.py`: 74/74 ados (portaera-proba; 70 bikote bakar).
- Bosgarren berrikuspena:
  - **Laguntzaileen potoa toki bakarrean** (4.11 irizpidea, `errimak()`-en berbera): `ahaidetasuna()` eta `aberastasun_doitua()` lerro-bukaera osoekin ("hitza da / bakoitza da", "egin du / berdin du", "hartu du / sartu du") ez dute potoa ematen aurreko hitzek errimatzen dutenean; orduan aurreko hitzak alderatzen dira (`arrazoia`: `laguntzailea:da:…`).
  - **`ebaluatu()` akatsa 0.3.1etik**: poto ez diren laguntzaile berdineko bikoteek 0 aberastasun jasotzen zuten; orain aberastasun fonetikoa (adib. aberastasuna 0 → 50, puntuazioa 84,21 → 92,11). Potoak lehen bezala `errimak()`-etik zigortzen dira. BDBn ez du ebaluaziorik aldatzen (8.238).
  - **Simetria elkartu kateatuekin** (*itsasontzi → ontzi*, *itsasontzigintza → itsasontzi*): justifikatzen duen lema ordenaren menpekoa zen; orain bi ordenetan eremu guztiak berdinak.
  - **Laguntzailea + elkartu egiaztatua** (seigarren berrikuspena): "etxea da / jatetxea da", "bidea da / konponbidea da", "umea da / putakumea da" — `aberastasun_doitua()`-k barne-errepikapena aurreko hitzetan epaitzen du (× 0,6) eta `neurria()`-k lerro osoa ematen dio `ahaidetasuna()`-ri (abisua; testuan lerro-bukaera: "hartuko dut"). Laguntzaile bisilabikoak (*dira*) ez dira 4.11koak: potoa. `ebaluatu()` zigor morfologikorik gabe jarraitzen du.
  - **Elkartu egiaztatuak instantzia bakoitzeko kopia sakona** (`copy.deepcopy` / `structuredClone`): `Lexikoa` batean aldatzeak ez ditu besteak edo lehenetsiak ukitzen. TSn `Object.hasOwn` (prototipoko gakorik ez).

## 0.4.0 — 2026-12-16 (0.4.1ekin argitaratua)

Analisi morfologikoa (motor propioa, Python eta TS emaitza berdinekin, lineaz kanpo). `ebaluatu()` ez da aldatzen.

- `Lexikoa` (`kargatu`, `irakurri`, `sortu`, `datuak`): lemak eta kategoriak (IZE, ADJ, ADI, ADB…).
- `morfologia(hitza, lexikoa)`: analisiak (lema, kategoriak, atzizkia, mota, osagaiak), ordena deterministan; `lema`, `kategoria`, `atzizkiak`, `osagaiak`, `anbiguoa`, `ezaguna`. Arauak `arauak.json`-en ("morfologia"): izen-atzizkiak, aditz-izenak (*-tzea*, *-tea*…), partizipioak (*-ko*, *-go*, *-ta*, *-dako*), aditz-erroak eta forma jokatu ohikoenak (zerrenda itxia).
- `osagaiak(lema, lexikoa)`: hitz elkartuak (aurrea + osagai nagusia; izena edo izenondoa).
- `ahaidetasuna(a, b, lexikoa)`: lema bera, osagai komuna, atzizki komuna, kointzidentzia grafikoa, poto posiblea, `barne_errepikapena` eta `egoera` (egiaztatua / zehaztugabea).
- `lexikoa=` aukerakoa `neurria()`, `errimak()`, `aberastasun_doitua()`, `errimak_bilatu()` eta `oinak_sortu()`-n: barne-errepikapena morfologikoa, atzizkiak oinarria lexikoan badago, eta `neurria()`-n abisuak (lema bera, osagai komuna).
- `tools/lexikoa_prestatu.py`: Open Data Euskadi-ko lexikoak (CC BY 4.0) → 46.890 lema, aitortzarekin; biltegitik kanpo.
- `tools/apertium_konparatu.py`: Apertium-ekin alderaketa (GPL, kanpoko tresna).
- Ebaluazioa (UD Basque-BDT): lema hautagaietan %90,9, lehena %86,4; Apertium %85,3; biak %95,3. BDBn barne-errepikapen abisuak %18,6 → %2,3.

## 0.3.1 — 2026-12-16 (0.4.1ekin argitaratua)

Errimaren kalitatea (esperimentala, `arauak.json` → `errima_kalitatea`). Irizpideak 4.3: atzizkiak eta hitz-elkarketa errima-baliabide onartuak dira, beraz ez dira akatsak: `ondo` ez da aldatzen.

- `aberastasun_doitua(a, b)` / `aberastasunDoitua`: aberastasun fonetikoa, doitua, `barne_errepikapena`, `atzizki_komuna`, `potoa` eta `faktorea`. `aberastasuna()` ez da aldatzen.
- Barne-errepikapena: hitz bat bestearen amaieran osorik (etxea / jatetxea), laburrak ≥ 4 letra eta ≥ 2 silaba → × 0,6. **Bilaketan bakarrik** (`errimak_bilatu`, `oinak_sortu`, `aberastasun_doitua`): BDBn ahapaldien ~%19an agertzen da, gehienak kasualitatez; abisurik ez `neurria()`-n eta zigorrik ez `ebaluatu()`-n, analisi morfologikoa arte.
- Atzizki-errepikapena (-arentzat, -entzat, -arekin, -etatik, -etara, -etaraino, -tzera, -tzeko, -tzea, -tasuna, -keria, -karitza, -aritza, -laritza, -gatik): atzizki komun luzeenaren zatia × 0,85 / 0,6 / 0,4 (2 / 3 / 4+ oin), aurreko bat-etortzea gordeta, zigor metatu gabe.
- `errimak()`: `atzizki_errepikapenak`; `neurria()`: abisua `oharrak`-en.
- `ebaluatu()`: aberastasun-bikote bakoitza × atzizki-faktorea (atzizki-kopurua ahapaldian).
- `errimak_bilatu()`: aberastasun doituaren arabera ordenatuta; emaitzan `aberastasun_doitua`, `barne_errepikapena`, `atzizki_komuna`. `kalitate_iragazkia=False`: fonetikoaren arabera (alderatzeko), `oinak_sortu()`-n ere bai.
- `oinak_sortu()`: aberastasun doituaren arabera (multzo bakoitzean atzizki-kopurua); `aberastasun_doitua` eta `aberastasun_doitu_min` eremuak; muga doituarekin bilaketa azkarragoa. `hautagai_muga`: 200 bizkorra / `None` osoa, dokumentatuta.
- Paritatea: `sum()` ordez ezkerretik eskuinerako batuketa (`hiztegia.py`); Python 3.12tik `sum()` konpentsatua da, eta bit-desberdintasunak sortzen zituen faktore ez-zehatzekin (0,6, 0,85).
- `tools/ebaluatu.py`: hitz puskatuaren mutazioa marratxoa azken letraren ondoren (`gorri-.`); lehen `gorri.-` sortzen zuen, eta 0.2.1eko Unicode irizpidearekin hori ez da hitz puskatua.

## 0.3.0 — 2026-12-16 (0.4.1ekin argitaratua)

Hiztegiak eta alderantzizko errima-bilaketa (Python eta TypeScript, emaitza berdinak). Paketeak ez dakar hiztegirik: MIT eta arina jarraitzen du.

- `Hiztegia`: `kargatu(fitxategia)` (TSn asinkronoa, Node), `irakurri(json)`, `sortu(hitzak)`, `datuak()`. Sarrerak: `hitza`, `maiztasuna`, `silabak`, `iturria`; metadatuak (iturria, lizentzia, aitortza, aldaketak) gordetzen dira. Indizea errima-sailka, kargatzean.
- `errimak_bilatu(hitza, hiztegia, silabak, lizentziak, aberastasuna_min, top_k)`: errimatzen duten hitzak, silaba natural zehatzekin edo lizentziekin (kostua eta lizentzia-motak), aberastasunarekin eta maiztasunarekin.
- `oinak_sortu(hitzak, neurria, azken_oina, silabak, lizentziak, top_k, hautagai_muga)`: oin-multzo bateragarriak (bikote guztiak, potorik gabe), azken oin finkoarekin edo gabe; bilaketa zehatza adarkatu eta mugatuz.
- `tools/hiztegia_prestatu.py`: FrequencyWords deskargatu, garbitu eta aitortzarekin gorde (CC BY-SA 4.0, biltegitik kanpo: `hiztegiak/`).
- `fixtures/hiztegia.json`: proba-hiztegi propioa (MIT, hitzak eta maiztasunak eskuz).

## 0.2.1 — 2026-12-15

Hirugarren eta laugarren kanpo-berrikuspenen zuzenketak (Python eta TypeScript, emaitza berdinak). Helburua: akats formala duen bertso batek ez du inoiz sari osoa lortzen (*reward hacking*-a saihesteko).

- `ebaluatu()`: akats formal bakoitzak × 0,85 (`akats_faktorea`); lerro bakoitzak akats bakarra zenbatzen du, eta potoak ez dira berriz zenbatzen. `ondo` ez bada, puntuazioa ≤ 99 (`ondo_gabeko_muga`), beraz `saria` < 1. Eremu berria: `akats_kopurua`.
- `ebaluatu()`: neurriak egitura ere kontuan hartzen du (espero diren lerroak / max(espero, jasoak)): lerro bat soberan izateak zigortzen du. Hitz puskatua edo zifrak dituen lerroa ez da zuzentzat hartzen.
- `ebaluatu()`: aberastasuna oin-bikote **guztien** gainean, ordenarekiko independentea; potoa diren edo errimatzen ez duten bikoteek 0 (lehen, ez-ondoz ondoko potoak aberastasuna 100ean uzten zuen).
- `neurria()`: zifrak dituen lerroa **akatsa** da ("N. lerroa: zenbakiak letraz idatzi behar dira"), lerro bakoitzeko bat, silaba-akats eratorririk gabe. `silabak()`-ek abisua ematen jarraitzen du.
- `neurria()`: akats egituratuak (`akats_egituratuak`: mota, lerroak, mezua) eta `akats_kopurua`; `Akatsa` esportatuta.
- `sailkatu()`: `ondo_lehenetsi=True` (lehenetsia): zuzenak lehenengo; ordenari bakarrik eragiten dio, ez puntuazioari.
- `silabak()`: kostu bereko aukeren artean, naturalena hautatzen da (naturaltasun-zigor txikiena, gero lizentzia gutxien, gero ordena): *bidea eta gero ni* → *bidea‿eta* (sinalefa), ez *bide‿a*. Kopuruak eta kostuak ez dira aldatzen.
- `arauak.json`: `akats_faktorea` 0,85 eta `ondo_gabeko_muga` 99.
- Unicode (laugarren berrikuspena): zenbakiak Unicode-ko N kategoria osoa dira (2, ２, ٢, ², ½…); hitz puskatua = letrari itsatsitako edozein marratxo (Pd kategoria eta marratxo biguna), amaierako puntuazioa eta zuriuneak kenduta (`hartu-,`, `hartu‑`, `hartu-»`); `hartu —` (zuriunearekin) ez. Testua NFC-ra normalizatzen da garbitu aurretik: ñ deskonposatua (n + ◌̃) ñ da (lehen n bihurtzen zen).
- `docs/ebaluazioa.md`: zifra eguneratuak, 6. atala (puntuazioen banaketa eta bermea), eta zehaztapenak: "akats argiak beti detektatzen dira" definizioz gertatzen da, eta metrikak mutazio sintetikoen gainekoak dira.

## 0.2.0 — 2026-12-15

Ebaluazio mailakatua (Python eta TypeScript, emaitza berdinak):

- `ebaluatu()`: puntuazioa 0–100 eta `saria` 0–1, bost dimentsiorekin (neurria, errima, naturaltasuna, aberastasuna, etena), lerroz lerroko xehetasunarekin (silabak, lizentziak, kostua, naturaltasuna, etena).
- Potoa zigor bereizia: × 0,7 errepikapen bakoitzeko (oin bera hiru aldiz = bi errepikapen); errima errepikatuaren aberastasuna ez da saritzen.
- `sailkatu()`: hautagaiak ordenatu (`top_k`, `ondo_bakarrik`, `errepikatuak_kendu`), berdinketa-irizpide deterministekin.
- Pisuak eta zigorrak `arauak.json`-en ("ebaluazioa"), balio esperimentalak.
- Ebaluazio-tresna (`tools/ebaluatu.py`): multzo independentea, akats txertatuak, ñ aldaerak, lizentzien atalasea eta silaba-mutazioen sailkapena (`docs/ebaluazioa.md`).

## 0.1.2 — 2026-12-15

Kanpoko berrikuspen batean aurkitutako akatsak zuzenduta (Python eta TypeScript):

- Errimak: bikote guztiak egiaztatzen dira. Azken-aurreko diptongoaren arauak errima ez-iragankorra egiten du (hitza / bakoitza / hotza), eta orain elkarrekin errimatzen ez duten bikoteak `gatazkak` gisa itzultzen dira eta `neurria()`-k akats gisa ematen ditu.
- Potoa: errepikapen osoa laguntzailearekin ("hartu du" / "hartu du") potoa da.
- Potoa: laguntzailearen aurreko hitzak errimarako irizpide berarekin alderatzen dira ("hitza da" / "bakoitza da" ez da potoa).
- Bokalik gabeko oinek ("…", "123") ez dute errimatzen.
- ñ gordetzen da (lehen n bihurtzen zen) eta kontsonante independentea da, Xabier Amurizaren sailkapen tradizionalean bezala: mina / miña ez dute errimatzen eta ez dira poto; andereño / txikiño bai.
- Lerroen abisuak (adib. zenbakiak letraz idatzi gabe) `neurria()`-ren `oharrak`-era igotzen dira.

## 0.1.1 — 2026-12-15

- README: bertsio-oharra zuzenduta (0.x), PyPI eta npm estekak, argitaratzeko urratsak.
- npm-n argitalpena *staged publishing*-ekin (trusted publisher-ak `npm stage publish` bakarrik du baimenduta; bertsio bakoitza 2FArekin onartzen da).
- Kodean ez dago aldaketarik.

## 0.1.0 — 2026-12-14

Lehen argitalpena, Python (PyPI) eta JavaScript/TypeScript (npm).

- `silabak()`: silabak zenbatu lizentzien kostuarekin (sinalefa, hiato-laburketak, diptongo-haustea), `h` isila edo aspiratua, `zorrotza` modua.
- `oina()`, `errimak()`, `errimatzen_dute()` / `errimatzenDute()`: errimak eta potoak (epaitzeko irizpideak 4.2 eta 4.11, BDBarekin doituta).
- `aberastasuna()`: errimaren aberastasuna.
- `neurria()`: N puntuko estrofak (handia 10/8, txikia 7/6, berdina 8/8), akatsak eta abisuak (etena 5/5).
- BDBko 300 bertsorekin kalibratua: ahapaldien %77 ondo; Python eta TypeScript berdin 2.277 kasutan.
