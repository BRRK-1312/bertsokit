# Aldaketak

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
