# Ebaluazioa — bertsokit 0.1.2

2026-12-15. Script-a: `tools/ebaluatu.py`. Corpusa ez dago biltegian (BDB, Bertsozaleren baimenarekin); erreproduzitzeko, jaitsi bi lagin `tools/bdb_bildu.py`-rekin (ikus beherago).

## Multzoak

| Multzoa | Iturria | Bertso-orriak | Ahapaldiak | Erabilera |
|---|---|---|---|---|
| Kalibrazioa | BDB, ausaz | 300 | 737 | Arauak doitzeko erabilia |
| Independentea | BDB, ausaz, kalibrazioko URLak kanpo | 300 | 636 | Ebaluaziorako bakarrik (0 gainjartze) |
| Akats txertatuak | Independenteko 501 ahapaldi onartuetatik | — | 1.626 | Detekzioa neurtzeko |

Muga garrantzitsua: BDBko jatorrizko bertsoak **zuzentzat** hartzen dira; ez daude eskuz etiketatuta. Bertsolariek berrikusitako multzo bat falta da.

## 1. Orokortzea

| Aldaera | Kalibrazioa | Independentea |
|---|---|---|
| Lehenetsia (ñ bakarrik) | 78,6% | **78,8%** |
| `zorrotza=True` | 50,5% | 50,8% |

Onarpen-tasa ia berdina da bi multzoetan: arauak ez daude kalibrazio-laginera gehiegi egokituta.

## 2. Akats txertatuak (lehenetsia)

Multzo independenteko ahapaldi onartu bakoitzean, mota bakoitzeko akats bat:

- **silaba +1**: "bat" hitza txertatu hitz-muga batean, sinalefarik sortu gabe.
- **silaba −1**: silaba bakarreko hitz bat kendu (ez oina), bokal berririk elkartu gabe.
- **errima okerra**: puntu-amaierako oina ordeztu silaba-kopuru bereko eta azken bokal desberdineko hitz batekin.
- **potoa**: puntu-amaierako oin bat beste baten oinarekin ordeztu (silaba-kopuru bera).

| Akats mota | Kasuak | Detektatuak | Arrazoi zuzenarekin | Zehaztasuna | Estaldura | F1 | PF | NF |
|---|---|---|---|---|---|---|---|---|
| silaba +1 | 501 | 45,5% | 45,5% | 0,628 | 0,455 | 0,528 | 135 | 273 |
| silaba −1 | 472 | 49,2% | 49,2% | 0,632 | 0,492 | 0,553 | 135 | 240 |
| errima okerra | 316 | 100,0% | 99,4% | 0,701 | 1,000 | 0,824 | 135 | 0 |
| potoa | 337 | 99,7% | 99,7% | 0,713 | 0,997 | 0,832 | 135 | 1 |
| **guztira** | 1.626 | 68,4% | | 0,892 | 0,684 | 0,774 | 135 | 514 |

PF (positibo faltsuak) = jatorrizko ahapaldi independente baztertuak (636tik 135). NF = detektatu gabeko akatsak. Zehaztasuna eta F1 klase-orekaren menpe daude (akats mota bakoitzeko kasuak vs. 636 jatorrizko).

Oharrak:

- Detektatu gabeko "potoa" bakarra ("egin du" / "berdin du") ez da benetako huts bat: irizpideen 4.11aren arabera, laguntzailea errepikatzea ez da poto aurreko hitzek errimatzen badute.
- **Silaba-akatsak dira ahulgunea**: erdia inguru lizentzia batek "xurgatzen" du (sinalefa, hiato-laburketa edo diptongo-haustea). Lerro batek 8 silaba baditu eta sinalefa batekin 7ra irits badaiteke, testutik bakarrik ezin da jakin bertsolariak akats bat egin duen ala lizentzia erabili duen. 5. atalak erakusten du silaba-mutazio guztiak ez direla benetako akatsak.

## 3. Errima-aldaerak (ñ)

| Aldaera | Kalibrazioa | Independentea | Aldaketak independentean |
|---|---|---|---|
| ñ bakarrik (lehenetsia, Amuriza) | 78,6% | 78,8% | — |
| N-M-Ñ familia | 79,1% | 78,8% | 0 |
| Bustidura (i + n + bokala → iñ) | 79,1% | 78,3% | −3 |

- Kalibrazio-laginean, n~ñ errimak dituzten 4 ahapaldi (beasaina / egaña, laino / empeño…) bi aldaerek onartzen dituzte.
- Multzo independentean ez dago n~ñ errimarik; N-M-Ñ familiak ez du ezer aldatzen.
- Bustidura orokorrak 3 ahapaldi galtzen ditu: bertsolariek *arima / adina / izkina / egina* eta *zeini / komeni / premi* errimatzen dituzte, n gisa (M-N familia), ez ñ gisa.
- **Ondorioa**: ez dago ebidentziarik ñ N-M familian sartzeko ezta bustidura orokor bat aplikatzeko. ñ bakarrik mantentzen da; bustidura motor fonetikoan aztertzeko geratzen da (euskalkien profilekin, ez arau orokor gisa).

## 4. Lizentzien atalasea

Ahapaldia onartzen da `ondo` bada eta lerro bakoitzaren lizentzia-kostua ≤ atalasea bada (multzo independentea). Detekzioa atalase horretan **onartutako jatorrizkoetatik** sortutako mutazioetan bakarrik neurtzen da (bestela, jatorrizkoa jada baztertzen zuten ahapaldiak "detektatu" gisa kontatuko lirateke):

| Kostu max. lerroko | Jatorrizkoen onarpena | Oinarri onartuak | silaba +1 detektatua | silaba −1 detektatua |
|---|---|---|---|---|
| 0 | 23,6% | 150 | 100,0% | 100,0% |
| 1 | 68,7% | 437 | 50,8% | 85,2% |
| 2 | 77,8% | 495 | 45,9% | 49,5% |
| mugarik ez (lehenetsia) | 78,8% | 501 | 45,5% | 49,2% |

Atalasea 1ean jarrita, silaba −1 akatsen detekzioa %49tik %85era igotzen da, baina benetako bertsoen onarpena %79tik %69ra jaisten da. Ez dago erabaki "zuzen" bakar bat: lizentzien kostua informazio baliagarria da, eta horregatik `ebaluatu()` puntuazio mailakatuaren oinarri izan behar du (naturaltasuna), ez onartu/baztertu muga zurrun bat.

## 5. Silaba-mutazioen sailkapena

Aldatutako lerroa jatorrizkoarekin alderatuta (helburuko silaba-kopururako kostua):

| Mutazioa | Kasuak | Akats argia (lizentziarekin ere ez) | Lizentzia gehiago behar | Kostu bera edo txikiagoa |
|---|---|---|---|---|
| silaba +1 | 501 | 228 (45,5%) | 273 (54,5%) | 0 (0,0%) |
| silaba −1 | 472 | 232 (49,2%) | 168 (35,6%) | 72 (15,3%) |

- **Akats argiak beti detektatzen dira**: 2. ataleko "silaba" detekzio-tasak, hain zuzen, akats argien proportzioa dira.
- **Lizentzia gehiago behar dutenak** onartu egiten dira, kostu handiagoarekin: testutik ezin dira benetako lizentzietatik bereizi. Hemen da `ebaluatu()`-ren naturaltasun-puntuazioaren balioa.
- **Kostu bera edo txikiagoa**: mutazioak ez du lerroa okertzen (adib. *kalera irten naiz eta* → *kalera irten eta*: jatorrizkoak sinalefa behar zuen, berriak ez). Ez dira benetako akatsak; silaba −1 mutazioen %15,3 dira.

## Erreproduzitzeko

```bash
python tools/bdb_bildu.py --muga 300 --ausaz --irteera corpus/lagina.jsonl
python tools/bdb_bildu.py --muga 300 --ausaz --baztertu corpus/lagina.jsonl --irteera corpus/independentea.jsonl
python tools/ebaluatu.py corpus/lagina.jsonl corpus/independentea.jsonl
```

Ausazko hazia finkoa da (1312), baina BDBko sitemap-a aldatzen bada laginak ere alda daitezke.
