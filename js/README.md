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

// Hiztegiak eta errima-bilaketa (0.3.0). bertsokit-ek ez dakar hiztegirik.
import { Hiztegia, errimakBilatu, oinakSortu } from "bertsokit";
const hiztegia = await Hiztegia.kargatu("frequencywords-eu-50k.json"); // Node; nabigatzailean: Hiztegia.irakurri(json)
errimakBilatu("bakoitza", hiztegia, { silabak: 3, aberastasunaMin: 2, topK: 20 });
oinakSortu(hiztegia, "zortziko txikia", { azkenOina: "bizitza", topK: 10 }); // amaieratik planifikatu
oinakSortu(["hartu", "sartu", "lortu", "sortu"], "kopla txikia");          // esplorazio librea

// Morfologia (0.4.0). Lexikoa: tools/lexikoa_prestatu.py (Open Data Euskadi, CC BY 4.0)
import { Lexikoa, morfologia, ahaidetasuna } from "bertsokit";
const lexikoa = await Lexikoa.kargatu("opendata-euskadi-lexikoa.json");
morfologia("etxeetatik", lexikoa).lema;                 // "etxe"
const ah = ahaidetasuna("etxea", "jatetxea", lexikoa);
ah.erlazioa, ah.egoera, ah.zigorra;                      // "elkartu_egiaztatua", "egiaztatua", true
neurria(bertsoa, "zortziko txikia", { lexikoa });       // abisu morfologikoak
```

Hiztegiak prestatzeko (FrequencyWords, CC BY-SA 4.0; Open Data Euskadi, CC BY 4.0): `tools/` biltegian.

Aukerak: `{ h: "isila" | "aspiratua", zorrotza: boolean }`.

Arauak (Bertsozaleren *Epaitzeko irizpideak*, BDBko bertsoekin doituta), Python bertsioa eta xehetasun guztiak: <https://github.com/BRRK-1312/bertsokit>

Lizentzia: MIT
