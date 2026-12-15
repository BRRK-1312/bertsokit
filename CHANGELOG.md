# Aldaketak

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
