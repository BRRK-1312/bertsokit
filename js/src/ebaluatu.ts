/**
 * Bertsoen ebaluazio mailakatua (Python-eko `bertsokit.ebaluatu`-ren bertsio berdina, 0.2.0; 0.2.1ean zuzendua).
 *
 * `neurria()` balidatzaile formala da; `ebaluatu()`-k puntuazio azalgarria ematen du, bertso-eskolarako
 * (0–100) eta IArako (`saria`, 0–1). Pisuak eta zigorrak `arauak.json`-en ("ebaluazioa").
 * Formulak eta eragiketen ordena Python-ekoen berdinak dira, emaitza berdinak lortzeko.
 */
import { ARAUAK } from "./arauak.js";
import { aberastasuna, atzizkiKomuna, atzizkiKopurua, doitu } from "./errima.js";
import { type Diagnosia, etenaDago, lerroAkatsa, moldea, neurria } from "./neurria.js";
import type { SilabakAukerak } from "./silabak.js";

const E = ARAUAK.ebaluazioa;
const PISUAK = E.pisuak as Record<string, number>;
const ZIGORRAK = E.lizentzia_zigorrak as Record<string, number>;
const DIMENTSIOAK = ["neurria", "errima", "naturaltasuna", "aberastasuna", "etena"] as const;

export interface LerroEbaluazioa {
  testua: string;
  helburua: number;
  silabak: number; // kontaketa naturala
  lortua: boolean; // helburura irits daiteke eta lerro-akatsik ez (zenbakiak, hitz puskatua)
  kostua: number; // erabilitako lizentzien kostua (lortua bada)
  lizentziak: string[]; // erabilitako lizentzia-motak
  naturaltasuna: number | null; // 0–100 (lortua ez bada, null)
  etena: boolean | null; // 10eko lerroetan bakarrik
}

export interface Ebaluazioa {
  ondo: boolean; // neurria()-ren erabakia
  puntuazioa: number; // 0–100
  saria: number; // 0–1 (puntuazioa / 100)
  neurria: number;
  errima: number;
  naturaltasuna: number;
  aberastasuna: number;
  etena: number | null;
  akatsKopurua: number; // akats formalak, potoak kanpo
  potoKopurua: number;
  potoak: [number, number][];
  kostua: number;
  akatsak: string[];
  oharrak: string[];
  lerroak: LerroEbaluazioa[];
  diagnosia: Diagnosia;
}

function lerroNaturaltasuna(lizentziak: string[]): number {
  let zigorra = 0;
  for (const mota of lizentziak) zigorra += ZIGORRAK[mota];
  if (lizentziak.length > 1) zigorra += E.pilaketa_zigorra * (lizentziak.length - 1);
  return 100 * Math.max(0, 1 - zigorra / E.naturaltasun_eskala);
}

/** Errepikapenak, ez bikoteak: oin bera hiru aldiz = bi errepikapen (osagai bakoitzeko n − 1). */
function potoKopurua(potoak: [number, number][]): number {
  const gurasoa = new Map<number, number>();
  const bilatu = (x: number): number => {
    if (!gurasoa.has(x)) gurasoa.set(x, x);
    while (gurasoa.get(x) !== x) x = gurasoa.get(x)!;
    return x;
  };
  for (const [a, b] of potoak) gurasoa.set(bilatu(a), bilatu(b));
  const taldeak = new Map<number, number>();
  for (const x of [...gurasoa.keys()]) {
    const erroa = bilatu(x);
    taldeak.set(erroa, (taldeak.get(erroa) ?? 0) + 1);
  }
  let n = 0;
  for (const k of taldeak.values()) n += k - 1;
  return n;
}

function batezBestekoa(balioak: number[]): number {
  let guztira = 0;
  for (const b of balioak) guztira += b;
  return balioak.length ? guztira / balioak.length : 0;
}

/** Bertsoa `izena` neurrian ebaluatu: puntuazio mailakatua (0–100), dimentsioka eta lerroz lerro. */
export function ebaluatu(bertsoa: string, izena: string, aukerak: SilabakAukerak = {}): Ebaluazioa {
  const d = neurria(bertsoa, izena, aukerak);
  const [puntuak] = moldea(izena);

  const lerroak: LerroEbaluazioa[] = d.lerroak.map((l, i) => {
    let lizentziak: string[] = [];
    let naturaltasuna: number | null = null;
    let kostua = 0;
    const lortua = l.aukera !== null && !lerroAkatsa(d, i + 1);
    if (lortua && l.aukera) {
      lizentziak = [...l.aukera.batuak.map((b) => b.mota as string), ...l.aukera.hautsiak.map(() => "diptongo_haustea")];
      naturaltasuna = lerroNaturaltasuna(lizentziak);
      kostua = l.aukera.kostua;
    }
    const etena = l.helburua === 10 && lortua ? etenaDago(l.testua, 5, 5, aukerak) : null;
    return {
      testua: l.testua, helburua: l.helburua, silabak: l.neurketa.naturala, lortua,
      kostua, lizentziak, naturaltasuna, etena,
    };
  });

  // Neurria eta errima (lerro/oin kopuru okerra ere zigortzen da)
  const esperoak = 2 * puntuak;
  const neurriaP = (100 * lerroak.slice(0, esperoak).filter((l) => l.lortua).length) / Math.max(esperoak, lerroak.length);
  const e = d.errima;
  const gatazkan = new Set(e.gatazkak.flat());
  let onak = 0;
  for (let i = 0; i < e.oinak.length; i++) if (!e.okerrak.includes(i) && !gatazkan.has(i)) onak++;
  const errimaP = (100 * onak) / Math.max(e.oinak.length, puntuak);

  const naturaltasunaP = batezBestekoa(lerroak.filter((l) => l.naturaltasuna !== null).map((l) => l.naturaltasuna!));

  const potoak = new Set(e.potoak.map(([a, b]) => `${a},${b}`));
  const aberastasunak: number[] = [];
  const oinHitzak = e.oinak.map((o) => o.hitza);
  for (let i = 0; i < e.oinak.length; i++) {
    for (let j = i + 1; j < e.oinak.length; j++) {
      if (potoak.has(`${i},${j}`)) aberastasunak.push(0); // errima errepikatua ez da saritzen
      else {
        // errimatzen ez badute, 0
        const balioa = aberastasuna(e.oinak[i].lerroa, e.oinak[j].lerroa);
        // atzizki-errepikapena doituta (0.3.1); barne-errepikapena ez (bilaketan bakarrik)
        const [hi, hj] = [e.oinak[i].hitza, e.oinak[j].hitza];
        const doit = doitu(hi, hj, balioa, atzizkiKopurua(oinHitzak, atzizkiKomuna(hi, hj)), false, null, false); // potoak goian (4.11)
        aberastasunak.push(100 * Math.min(1, balioa / E.aberastasun_gehienezkoa) * doit.faktorea);
      }
    }
  }
  const aberastasunaP = batezBestekoa(aberastasunak);

  const etenak = lerroak.filter((l) => l.etena !== null).map((l) => l.etena!);
  const etenaP = etenak.length ? (100 * etenak.filter(Boolean).length) / etenak.length : null;

  const balioak: Record<string, number | null> = {
    neurria: neurriaP, errima: errimaP, naturaltasuna: naturaltasunaP, aberastasuna: aberastasunaP, etena: etenaP,
  };
  let haztatua = 0;
  let pisuak = 0;
  for (const dim of DIMENTSIOAK) {
    const b = balioak[dim];
    if (b !== null) {
      haztatua += PISUAK[dim] * b;
      pisuak += PISUAK[dim];
    }
  }
  const oinarria = haztatua / pisuak;

  const akatsak = d.akatsKopurua;
  const kopurua = potoKopurua(e.potoak);
  let puntuazioa = oinarria;
  for (let i = 0; i < akatsak; i++) puntuazioa *= E.akats_faktorea;
  for (let i = 0; i < kopurua; i++) puntuazioa *= E.poto_faktorea;
  // bermea: akats formala duen bertsoak ez du inoiz saria = 1 lortzen
  if (!d.ondo) puntuazioa = Math.min(puntuazioa, E.ondo_gabeko_muga);

  return {
    ondo: d.ondo, puntuazioa, saria: puntuazioa / 100, neurria: neurriaP, errima: errimaP,
    naturaltasuna: naturaltasunaP, aberastasuna: aberastasunaP, etena: etenaP, akatsKopurua: akatsak, potoKopurua: kopurua,
    potoak: [...e.potoak], kostua: d.kostua, akatsak: d.akatsak, oharrak: d.oharrak, lerroak, diagnosia: d,
  };
}

export interface Hautagaia {
  testua: string;
  indizea: number; // jatorrizko zerrendako posizioa
  ebaluazioa: Ebaluazioa;
}

export interface SailkatuAukerak extends SilabakAukerak {
  topK?: number;
  ondoBakarrik?: boolean;
  errepikatuakKendu?: boolean;
  /** Zuzenak lehenengo (lehenetsia: true). Ordenari bakarrik eragiten dio, ez puntuazioari. */
  ondoLehenetsi?: boolean;
}

const normalizatu = (testua: string) =>
  testua.trim().split(/\r?\n/).filter((l) => l.trim()).map((l) => l.trim().split(/\s+/).join(" ")).join("\n");

/**
 * Hautagai-bertsoak ebaluatu eta ordenatu (onenetik txarrenera), modu egonkor eta deterministan.
 * `ondoLehenetsi` (lehenetsia): bertso formalki zuzenak lehenengo; ondoren puntuazio handiagoa.
 * Berdinketan: poto gutxiago, naturaltasun handiagoa, aberastasun handiagoa, kostu txikiagoa, jatorrizko ordena.
 */
export function sailkatu(hautagaiak: string[], izena: string, aukerak: SailkatuAukerak = {}): Hautagaia[] {
  const { topK, ondoBakarrik = false, errepikatuakKendu = false, ondoLehenetsi = true, ...silabaAukerak } = aukerak;
  const emaitzak: Hautagaia[] = [];
  const ikusiak = new Set<string>();
  hautagaiak.forEach((testua, i) => {
    if (errepikatuakKendu) {
      const gakoa = normalizatu(testua);
      if (ikusiak.has(gakoa)) return;
      ikusiak.add(gakoa);
    }
    const ev = ebaluatu(testua, izena, silabaAukerak);
    if (ondoBakarrik && !ev.ondo) return;
    emaitzak.push({ testua, indizea: i, ebaluazioa: ev });
  });
  emaitzak.sort(
    (a, b) =>
      (ondoLehenetsi ? Number(!a.ebaluazioa.ondo) - Number(!b.ebaluazioa.ondo) : 0) ||
      b.ebaluazioa.puntuazioa - a.ebaluazioa.puntuazioa ||
      a.ebaluazioa.potoKopurua - b.ebaluazioa.potoKopurua ||
      b.ebaluazioa.naturaltasuna - a.ebaluazioa.naturaltasuna ||
      b.ebaluazioa.aberastasuna - a.ebaluazioa.aberastasuna ||
      a.ebaluazioa.kostua - b.ebaluazioa.kostua ||
      a.indizea - b.indizea,
  );
  return topK === undefined ? emaitzak : emaitzak.slice(0, topK);
}
