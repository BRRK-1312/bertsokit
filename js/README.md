# bertsokit

Bertsolaritzarako neurria eta errima: silabak zenbatu, errimak aurkitu eta estrofak egiaztatu.
*Métrica y rima para bertsolaritza · Meter and rhyme for Basque improvised verse.*

```bash
npm install bertsokit
```

```js
import { silabak, errimatzenDute, aberastasuna, neurria } from "bertsokit";

const n = silabak("zure etxea");
n.naturala;                              // 5   zu-re-e-txe-a
n.lortu(4).batuak;                       // [{ mota: "sinalefa", etiketa: "zure‿etxea", … }]

errimatzenDute("maiatz", "behatz");      // true
errimatzenDute("gaztea", "gaztia");      // false
aberastasuna("hila", "bila");            // 3

const d = neurria(bertsoa, "zortziko txikia");   // edo "hamarreko handia", "6 puntuko handia"…
d.ondo;      // true / false
d.akatsak;   // ["3. lerroa: 7 silaba behar, 8–10 ditu", …]
d.oharrak;   // abisuak (adib. etena 5/5)

// Ebaluazio mailakatua (0.2.0+)
import { ebaluatu, sailkatu } from "bertsokit";
const e = ebaluatu(bertsoa, "zortziko txikia");
e.puntuazioa;   // 0–100
e.saria;        // 0–1 (IArako); ondo ez bada, beti < 1
const onenak = sailkatu(hautagaiak, "zortziko txikia", { topK: 10, errepikatuakKendu: true }); // zuzenak lehenengo (ondoLehenetsi: true)
// edo { ondoBakarrik: true }
```

Aukerak: `{ h: "isila" | "aspiratua", zorrotza: boolean }`.

Arauak (Bertsozaleren *Epaitzeko irizpideak*, BDBko bertsoekin doituta), Python bertsioa eta xehetasun guztiak: <https://github.com/BRRK-1312/bertsokit>

Lizentzia: MIT
