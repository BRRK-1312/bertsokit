# Ebaluazioa — bertsokit 0.4.1

2026-12-15. Script-a: `tools/ebaluatu.py`. Corpusa ez dago biltegian (BDB, Bertsozaleren baimenarekin); erreproduzitzeko, jaitsi bi lagin `tools/bdb_bildu.py`-rekin (ikus beherago).

## Multzoak

| Multzoa | Iturria | Bertso-orriak | Ahapaldiak | Erabilera |
|---|---|---|---|---|
| Kalibrazioa | BDB, ausaz | 300 | 737 | Arauak doitzeko erabilia |
| Independentea | BDB, ausaz, kalibrazioko URLak kanpo | 300 | 636 | Ebaluaziorako bakarrik (0 gainjartze) |
| Akats txertatuak | Independenteko 500 ahapaldi onartuetatik | — | 1.621 | Detekzioa neurtzeko (mutazio sintetikoak) |

Muga garrantzitsuak:

- BDBko jatorrizko bertsoak **zuzentzat** hartzen dira; ez daude eskuz etiketatuta. Bertsolariek berrikusitako multzo bat falta da.
- 2.–5. ataletako zehaztasuna, estaldura eta F1 **mutazio sintetikoen gainean** neurtuta daude, ez bertsolarien benetako akatsen gainean.

0.2.1ean zenbakiak dituen lerroa akatsa da (letraz idatzi behar da). Multzo independenteko ahapaldi bat (transkripzioko oin-ohar bat, "Orandak1") baztertzen da orain; horregatik aldatu dira zifrak apur bat 0.1.2tik.

## 1. Orokortzea

| Aldaera | Kalibrazioa | Independentea |
|---|---|---|
| Lehenetsia (ñ bakarrik) | 78,6% | **78,6%** |
| `zorrotza=True` | 50,5% | 50,6% |

Onarpen-tasa ia berdina da bi multzoetan: arauak ez daude kalibrazio-laginera gehiegi egokituta.

## 2. Akats txertatuak (lehenetsia)

Multzo independenteko ahapaldi onartu bakoitzean, mota bakoitzeko akats bat:

- **silaba +1**: "bat" hitza txertatu hitz-muga batean, sinalefarik sortu gabe.
- **silaba −1**: silaba bakarreko hitz bat kendu (ez oina), bokal berririk elkartu gabe.
- **errima okerra**: puntu-amaierako oina ordeztu silaba-kopuru bereko eta azken bokal desberdineko hitz batekin.
- **potoa**: puntu-amaierako oin bat beste baten oinarekin ordeztu (silaba-kopuru bera).

| Akats mota | Kasuak | Detektatuak | Arrazoi zuzenarekin | Zehaztasuna | Estaldura | F1 | PF | NF |
|---|---|---|---|---|---|---|---|---|
| silaba +1 | 500 | 45,6% | 45,6% | 0,626 | 0,456 | 0,528 | 136 | 272 |
| silaba −1 | 471 | 48,2% | 48,2% | 0,625 | 0,482 | 0,544 | 136 | 244 |
| errima okerra | 314 | 100,0% | 99,4% | 0,698 | 1,000 | 0,822 | 136 | 0 |
| potoa | 336 | 99,7% | 99,7% | 0,711 | 0,997 | 0,830 | 136 | 1 |
| **guztira** | 1.621 | 68,1% | | 0,890 | 0,681 | 0,772 | 136 | 517 |

PF (positibo faltsuak) = jatorrizko ahapaldi independente baztertuak (636tik 136). NF = detektatu gabeko akatsak. Zehaztasuna eta F1 klase-orekaren menpe daude (akats mota bakoitzeko kasuak vs. 636 jatorrizko).

Oharrak:

- Detektatu gabeko "potoa" bakarra ("egin du" / "berdin du") ez da benetako huts bat: irizpideen 4.11aren arabera, laguntzailea errepikatzea ez da poto aurreko hitzek errimatzen badute.
- **Silaba-akatsak dira ahulgunea**: erdia inguru lizentzia batek "xurgatzen" du (sinalefa, hiato-laburketa edo diptongo-haustea). Lerro batek 8 silaba baditu eta sinalefa batekin 7ra irits badaiteke, testutik bakarrik ezin da jakin bertsolariak akats bat egin duen ala lizentzia erabili duen. 5. atalak erakusten du silaba-mutazio guztiak ez direla benetako akatsak.

## 3. Errima-aldaerak (ñ)

| Aldaera | Kalibrazioa | Independentea | Aldaketak independentean |
|---|---|---|---|
| ñ bakarrik (lehenetsia, Amuriza) | 78,6% | 78,6% | — |
| N-M-Ñ familia | 79,1% | 78,6% | 0 |
| Bustidura (i + n + bokala → iñ) | 79,1% | 78,1% | −3 |

- Kalibrazio-laginean, n~ñ errimak dituzten 4 ahapaldi (beasaina / egaña, laino / empeño…) bi aldaerek onartzen dituzte.
- Multzo independentean ez dago n~ñ errimarik; N-M-Ñ familiak ez du ezer aldatzen.
- Bustidura orokorrak 3 ahapaldi galtzen ditu: bertsolariek *arima / adina / izkina / egina* eta *zeini / komeni / premi* errimatzen dituzte, n gisa (M-N familia), ez ñ gisa.
- **Ondorioa**: ez dago ebidentziarik ñ N-M familian sartzeko ezta bustidura orokor bat aplikatzeko. ñ bakarrik mantentzen da; bustidura motor fonetikoan aztertzeko geratzen da (euskalkien profilekin, ez arau orokor gisa).

## 4. Lizentzien atalasea

Ahapaldia onartzen da `ondo` bada eta lerro bakoitzaren lizentzia-kostua ≤ atalasea bada (multzo independentea). Detekzioa atalase horretan **onartutako jatorrizkoetatik** sortutako mutazioetan bakarrik neurtzen da (bestela, jatorrizkoa jada baztertzen zuten ahapaldiak "detektatu" gisa kontatuko lirateke):

| Kostu max. lerroko | Jatorrizkoen onarpena | Oinarri onartuak | silaba +1 detektatua | silaba −1 detektatua |
|---|---|---|---|---|
| 0 | 23,4% | 149 | 100,0% | 100,0% |
| 1 | 68,6% | 436 | 50,9% | 84,7% |
| 2 | 77,7% | 494 | 46,2% | 48,5% |
| 3 | 78,5% | 499 | 45,5% | 48,2% |
| mugarik ez (lehenetsia) | 78,6% | 500 | 45,6% | 48,2% |

Atalasea 1ean jarrita, silaba −1 akatsen detekzioa %48tik %85era igotzen da, baina benetako bertsoen onarpena %79tik %69ra jaisten da. Ez dago erabaki "zuzen" bakar bat: lizentzien kostua informazio baliagarria da, eta horregatik `ebaluatu()` puntuazio mailakatuaren oinarri izan behar du (naturaltasuna), ez onartu/baztertu muga zurrun bat.

## 5. Silaba-mutazioen sailkapena

Aldatutako lerroa jatorrizkoarekin alderatuta (helburuko silaba-kopururako kostua):

| Mutazioa | Kasuak | Akats argia (lizentziarekin ere ez) | Lizentzia gehiago behar | Kostu bera edo txikiagoa |
|---|---|---|---|---|
| silaba +1 | 500 | 228 (45,6%) | 272 (54,4%) | 0 (0,0%) |
| silaba −1 | 471 | 227 (48,2%) | 169 (35,9%) | 75 (15,9%) |

- **Akats argiak**: 2. ataleko "silaba" detekzio-tasak akats argien proportzioa dira. Hori **definizioz** gertatzen da: akats argia da motorrak berak inolako lizentziarekin neurtu ezin duena, eta motor berak baztertzen du. Ez da gaitasun horren balidazio independentea; horretarako bertsolariek etiketatutako akatsak behar dira.
- **Lizentzia gehiago behar dutenak** onartu egiten dira, kostu handiagoarekin: testutik ezin dira benetako lizentzietatik bereizi. Hemen da `ebaluatu()`-ren naturaltasun-puntuazioaren balioa.
- **Kostu bera edo txikiagoa**: mutazioak ez du lerroa okertzen (adib. *kalera irten naiz eta* → *kalera irten eta*: jatorrizkoak sinalefa behar zuen, berriak ez). Ez dira benetako akatsak; silaba −1 mutazioen %15,9 dira.

## 6. `ebaluatu()`: puntuazioen banaketa eta bermea

0.2.1etik aurrera: akats formal bakoitzak × 0,85 (lerro bakoitzak akats bakarra; potoak ez dira berriz zenbatzen), potoak × 0,7 errepikapen bakoitzeko, eta `ondo` ez bada puntuazioa ≤ 99 (saria < 1). Lerro kopurua ere zigortzen da (espero direnak / max(espero, jasoak)).

| Multzoa | Kasuak | ondo | Batez bestekoa | Min. | Max. | ondo ez eta saria = 1 |
|---|---|---|---|---|---|---|
| Jatorrizkoak, ondo | 500 | 500 | 95,5 | 88,5 | 100,0 | 0 |
| Jatorrizkoak, ez ondo | 136 | 0 | 64,5 | 3,5 | 81,8 | 0 |
| Akats txertatuak (2. atala) | 1.621 | 517 | 79,2 | 51,5 | 100,0 | 0 |
| Egiturazkoak (lerro bat soberan, hitz puskatua, zifrak) | 1.500 | 0 | 78,2 | 70,9 | 83,3 | 0 |

0.3.1: aberastasuna atzizki-errepikapenarekin doituta (7. atala; barne-errepikapenak ez dio `ebaluatu()`-ri eragiten); ondo diren ahapaldien batez bestekoa 95,5 mantentzen da (min 88,6 → 88,5). Hitz puskatuaren mutazioa zuzenduta: marratxoa azken letraren ondoren (`gorri-.`); lehen lerroaren amaieran jartzen zen (`gorri.-`), eta 0.2.1eko Unicode irizpidearekin hori ez da hitz puskatua (ez dago hitzik zatituta).

- Multzo independentean ez dago gainjartzerik: ez-ondo onenak 81,8 du, ondo txarrenak 88,6 (0.2.0n, ez-ondoen maximoa 96,8 zen).
- Akats txertatuetako 517 "ondo" lizentziek xurgatutako silaba-mutazioak dira (2. eta 5. atalak); ez da bermearen hutsa.
- Hiru egiturazko mutazioak (hirugarren berrikuspena) beti baztertzen dira, eta ez dira 83,3tik pasatzen.

## 7. Errimaren kalitatea BDBn (0.3.1)

Kalibrazioko eta multzo independenteko ahapaldietan (737 + 636):

| Abisua | Kalibrazioa | Independentea |
|---|---|---|
| Barne-errepikapena (≥ 4 letra, ≥ 2 silaba) | 138 (%18,7) | 118 (%18,6) |
| Atzizki bera (zerrendako 15 atzizkiak) | 24 (%3,3) | 18 (%2,8) |

Barne-errepikapen gehienak **kasualitatezko testu-katea** dira, ez errepikapena: *kondena / dena*, *ditu / aditu*, *dagona / gona*, *gordea / ordea*, *antza / konfiantza*, *atean / batean*. Atalaseekin (798 bikote hautagai bi multzoetan):

| Atalasea (hitz laburra) | Bikoteak |
|---|---|
| ≥ 4 letra, ≥ 2 silaba (lehenetsia) | 391 |
| ≥ 5 letra, ≥ 2 silaba | 158 |
| ≥ 4 letra, ≥ 3 silaba | 124 |
| ≥ 5 letra, ≥ 3 silaba | 100 |

Atalase zorrotzenarekin ere, gehienak kasualitatezkoak dira. Ondorioa: testutik bakarrik ezin da *etxea / jatetxea* (errepikapena) eta *antza / konfiantza* (kasualitatea) bereizi; analisi morfologikoa (lemak, osagaiak) behar da. **Erabakia (2026-12-15)**: barne-errepikapena bilaketan bakarrik (`errimak_bilatu`, `oinak_sortu`, `aberastasun_doitua`), abisurik eta `ebaluatu()`-n eraginik gabe, 0.4.0ko analisi morfologikoa arte.

Atzizki-zerrenda zabaldu da FrequencyWords-en ohikoenak zirenekin: *-tzea*, *-aritza*, *-laritza*, *-etaraino* (*-alak* atzeratuta). BDBn *-tzea* da orain ohikoena (12 ahapaldi). Taulako zifrak zerrenda berriarekin daude.

## 8. Morfologia (0.4.0)

Erreferentzia: UD Basque-BDT (IXA, UPV/EHU; CC BY-NC-SA 3.0, ebaluaziorako bakarrik). Izen, izenondo, aditz eta adberbio alfabetikoak. Lexikoa: Open Data Euskadi (46.889 lema 0.4.1ean, UDtik independentea). "Hautagaietan": erreferentziako lema analisien artean dago; "lehena": hautatutako analisiarena da.

| Kategoria (test) | Kasuak | bertsokit hautagaietan | bertsokit lehena | Apertium hautagaietan | Biak batera |
|---|---|---|---|---|---|
| Izena | 5.923 | 93,6% | 88,2% | 82,0% | 95,3% |
| Izenondoa | 1.369 | 86,8% | 82,1% | 80,9% | 94,3% |
| Aditza | 3.836 | 87,8% | 84,3% | 91,8% | 95,2% |
| Adberbioa | 1.101 | 91,9% | 89,3% | 86,3% | 96,9% |
| **Guztira** | 12.229 | **90,9%** | **86,4%** | 85,3% | 95,3% |

Dev multzoan (11.889): %90,8 / %86,2 / Apertium %85,1 / biak %95,1. Forma jokatuen zerrenda itxia test-eko akatsak ikusita osatu zen; horregatik dev-ean ere neurtu da (emaitza berdina). Lema lexikotik kanpo: %3,3.

### Ahaidetasuna: eskuzko epaiak (0.4.1)

0.4.0ren 74 bikote (BDBko errimak eta berrikuslearen kasuak) eskuz epaitu ziren (`docs/datuak/morfologia-berrikuspena-2026-12-15.json`). 0.4.0n zigortzen ziren 13 elkartu ondorioztatuetatik, **1 bakarra** zen errepikapen erreala (*konponbide / bide*); 3 elkartu beste adiera batekin (*gizarte*, *helburu*) eta 9 erlaziorik gabe. Lema bera (aditz jokatuak barne): 16/16 abisu zuzena. Horregatik 0.4.1ean ondorioztatutako elkartuek ez dute zigortzen, eta egiaztatutakoek bakarrik bai.

| Epaia (0.4.1, `tools/morfologia_berrikuspena.py`) | Bikoteak | Ados |
|---|---|---|
| Errepikapena (zigortu behar da) | 3 | 3 |
| Lema bera (abisua edo informazioa) | 18 | 18 |
| Elkartua beste adiera batekin (ez zigortu) | 5 | 5 |
| Erlaziorik ez (ez abisurik, ez zigorrik) | 48 | 48 |
| **Guztira** | 74 | **74** |

Kontuz, 74/74 **portaera-proba** bat da, ez doitasun morfologikoaren neurria:

- 74 errenkada dira baina 70 bikote bakar (batzuk bi ordenetan daude); "erlaziorik ez" taldeko 48ak hainbat erlaziotan sailkatzen dira (14 ez, 12 kointzidentzia, 10 zehaztugabea, 9 elkartu ondorioztatua, 2 osagai komuna, 1 lema bera posiblea): epaiak abisurik eta zigorrik ez dagoela bakarrik egiaztatzen du, ez sailkapena zuzena denik.
- Egiaztatutako hiru elkartuak (*jatetxe*, *konponbide*, *putakume*) multzo honetatik atera dira: erregresio-multzoa da, ez neurketa independentea.

Etorkizunean hiru neurri bereizi: (1) erlazioaren sailkapena (bikote bakoitzaren `erlazioa` eskuzko etiketaren aurka), (2) abisuak (doitasuna eta estaldura) eta (3) zigorrak (positibo faltsuak batez ere). Horretarako 500 bikoteko multzo independentea prestatuko da 0.4.2 aurretik (300 garapenerako, 200 ebaluaziorako, familia lexikalak bereizita).

### BDBn (0.4.1, Open Data Euskadi lexikoa)

| Irizpidea | Abisua duten ahapaldiak (1.373tik) | Zigortutako bikoteak |
|---|---|---|
| Testu-katea (0.3.1) | 256 (%18,6) | 327 |
| Morfologia 0.4.0 | 31 (%2,3) | 14 |
| Morfologia 0.4.1 | **15 (%1,1)**: 13 lema bera egiaztatua, 2 elkartu egiaztatua | **2** (*bidea / konponbidea*, *umea / putakumea*) |

Errimatzen duten bikoteetan (10.243): erlaziorik ez 5.758, zehaztugabea 4.004, kointzidentzia 443, lema bera 21 (15 egiaztatua, 6 posiblea), elkartu ondorioztatua 13 eta osagai komuna 2 (posiblea, informazioa), elkartu egiaztatua 2. Simetria (eremu guztiak, `analisia_a` / `analisia_b` bakarrik trukatuta): 6.769 bikotetan (169 lerro-bukaera laguntzailedun barne), 0 desberdintasun.

### Multzo independentea: garapena (0.4.2)

500 bikote (7 geruza; BDB, UD-ren lemak hautaketa-seinale gisa, FrequencyWords, ODE lexikoa), 300 garapenerako eta 200 ebaluaziorako, familia lexikalak bereizita, 2026-12-15eko 70 bikoteak kanpo (`tools/multzo_independentea/`). Epaile batek hiru erabaki independente: erlazio linguistikoa, bertsolaritza-balorazioa (🟢 / 🟡 / 🟠 / 🔴 / ⚪) eta ziurtasuna. **Ebaluazio-zatia (200) erreserbatuta dago erregelak izoztu arte**: ez da erabili 0.4.2rako.

| Neurria (garapena, 300) | 0.4.1 | 0.4.2 | Zehaztasuna (biak) |
|---|---|---|---|
| Abisuak (🟠 + 🔴) | 0,31 | **0,77** | 1,00 |
| Zigorrak (🔴) | 0,00 | **0,81** | 1,00 |
| Atzizki komuna (🟡) | 0,08 | **0,79** | 1,00 |
| Lema bera | 0,46 | **0,86** | 1,00 |

Estaldura da balioa; zehaztasuna 1,00 da bi bertsioetan (positibo faltsurik ez). Zigorretako 17 asmatzeetatik 13 osagai gardenen erregelatik datoz (zerrenda zehatzik gabe ere), 2 aldaeretatik (*jokurik / jokorik*, *aurreikusitako / aurrikusitako*) eta 2 garapen-multzotik ateratako zerrendatik (*kilometro*, *etxekoandre*). Aldaerak garapen-multzotik bakarrik atera dira (ebaluazio-multzoan dauden aldaerak nahita kanpo). *hilabetetan / hilabeetan* (🔴 epaian) abisua da, ez zigorra: atzizkiak (-tan / -etan) desberdinak dira, eta berdintzeak *eskuinetik / eskubitik* (🟠 epaian) zigortuko luke. Falta direnak: adiera anitzeko osagaiak (*betez / urtebetez*, *akzioa / erreakzioa*) eta errima pobre fonetikoak (morfologikoak ez direnak).

### Multzo independentea: ebaluazioa (0.4.2, erregelak izoztuta ea682c1)

Behin bakarrik neurtua, erregelak izoztu ondoren (`docs/datuak/multzo-independentea-ebaluazioa-2026-12-21.json`):

| Neurria (ebaluazioa, 200) | 0.4.1 | 0.4.2 | Zehaztasuna 0.4.2 | Garapena 0.4.2 (alderatzeko) |
|---|---|---|---|---|
| Abisuak (🟠 + 🔴) | 0,31 | **0,50** | 1,00 | 0,77 |
| Zigorrak (🔴) | 0,17 | **0,17** | 1,00 | 0,81 |
| Atzizki komuna (🟡) | 0,09 | **0,57** | 0,95 (PF 1: *espabilatzen / bilatzen*) | 0,79 |
| Lema bera (erlazioa) | 0,45 | **0,67** | 0,98 (PF 1: *denak / direnak*, posiblea, abisurik gabe) | 0,86 |

Ondorioak:

- **Lehentasuna betetzen da**: abisuetan eta zigorretan positibo faltsurik ez (zehaztasuna 1,00).
- **Abisuak orokortzen dira, neurri batean** (0,31 → 0,50), baina garapenean baino gutxiago (0,77). Galduen gehiengoa: lema bera forma ezezagunekin (17; analisirik ez) eta elkartuak (12).
- **Zigorrak ez dira orokortzen** (0,17, 0.4.1en berdina): garapeneko 0,81 ia osorik multzo horretako osagaiei zor zaie (osagai gardenen zerrenda motzegia da; ebaluazioko elkartuek beste osagai batzuk dituzte). Ebaluazioko 12 zigorretatik 7 erregelaz ondorioztatutako elkartuak dira.
- Garapen / ebaluazio aldea handia da: garapeneko zifrak gainestimazioak dira. Ebaluazio-zati hau erabilita dago: hurrengo bertsioetarako multzo berri bat behar da.

BDBn (1.373 ahapaldi): abisu morfologikodun ahapaldiak 15 → 43 (berri guztiak laguntzaile eta aditz trinkoen lema bera: *dute / naute*, *nuen / genituen*); atzizki-abisu berriak 34 (-tzen, -tuta, -mena…, lexikoarekin); `ebaluatu()` 0 aldaketa.

## Erreproduzitzeko

```bash
python tools/bdb_bildu.py --muga 300 --ausaz --irteera corpus/lagina.jsonl
python tools/bdb_bildu.py --muga 300 --ausaz --baztertu corpus/lagina.jsonl --irteera corpus/independentea.jsonl
python tools/ebaluatu.py corpus/lagina.jsonl corpus/independentea.jsonl
python tools/lexikoa_prestatu.py
python tools/apertium_konparatu.py eu_bdt-ud-test.conllu hiztegiak/opendata-euskadi-lexikoa.json
python tools/morfologia_berrikuspena.py hiztegiak/opendata-euskadi-lexikoa.json
```

Ausazko hazia finkoa da (1312), baina BDBko sitemap-a aldatzen bada laginak ere alda daitezke.
