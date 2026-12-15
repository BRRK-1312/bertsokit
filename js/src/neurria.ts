/**
 * Bertso batek neurri bat betetzen duen egiaztatu (Python-eko `bertsokit.neurria`-ren bertsio berdina).
 *
 * Estrofa bat N puntuz osatzen da; puntu bakoitza bi lerrok: handikoetan 10/8, txikikoetan
 * 7/6 (3.1), berdinetan 8/8. Puntu bakoitzaren amaierak errimatu behar du (4.1).
 * Handikoen 10eko lerroek etena dute 5/5; doinuaren araberakoa denez (3.4), abisua da.
 */
import { type ErrimaEmaitza, errimak } from "./errima.js";
import { type Aukera, type Neurketa, type SilabakAukerak, silabak } from "./silabak.js";

const MOLDEAK: Record<string, [number, number]> = { handia: [10, 8], txikia: [7, 6], berdina: [8, 8] };
const IZENAK: Record<string, number> = {
  kopla: 2, lauko: 2, zortziko: 4, hamarreko: 5, hamabiko: 6, hamalauko: 7, hamaseiko: 8,
};
const ZENBAKIAK: Record<string, number> = {
  bi: 2, hiru: 3, lau: 4, bost: 5, sei: 6, zazpi: 7, zortzi: 8, bederatzi: 9, hamar: 10, hamaika: 11, hamabi: 12,
};

export interface Lerroa {
  testua: string;
  helburua: number;
  neurketa: Neurketa;
  aukera: Aukera | null; // null = ezin da helburura iritsi
}

export interface Diagnosia {
  neurria: string;
  ondo: boolean;
  lerroak: Lerroa[];
  errima: ErrimaEmaitza;
  kostua: number; // erabilitako lizentziak (sinalefak…)
  akatsak: string[];
  oharrak: string[]; // abisuak: ez dute `ondo` aldatzen
}

/** 'zortziko txikia', 'hamarreko handia', '6 puntuko handia'… → [puntuak, [luzea, laburra]]. */
export function moldea(izena: string): [number, [number, number]] {
  const hitzak = izena.toLowerCase().trim().split(/\s+/);
  const azkena = hitzak[hitzak.length - 1];
  if (hitzak.length < 2 || !(azkena in MOLDEAK)) throw new Error(`Neurri ezezaguna: '${izena}'`);
  const hasiera = hitzak.slice(0, -1).join(" ");
  const m = /^(\w+) puntuko$/.exec(hasiera);
  const puntuak = m ? (/^\d+$/.test(m[1]) ? Number(m[1]) : ZENBAKIAK[m[1]]) : IZENAK[hasiera];
  if (!puntuak) throw new Error(`Neurri ezezaguna: '${izena}'`);
  return [puntuak, MOLDEAK[azkena]];
}

/** @internal Lerroa hitz-muga batean bana daiteke ezkerra/eskuina silabatan? */
export function etenaDago(testua: string, ezkerra: number, eskuina: number, aukerak: SilabakAukerak = {}): boolean {
  const hitzak = testua.trim().split(/\s+/).filter(Boolean);
  for (let k = 1; k < hitzak.length; k++) {
    if (
      silabak(hitzak.slice(0, k).join(" "), aukerak).lortu(ezkerra) &&
      silabak(hitzak.slice(k).join(" "), aukerak).lortu(eskuina)
    )
      return true;
  }
  return false;
}

/** Bertsoa (lerro bat lerro-erdi bakoitzeko) `izena` neurrian dagoen egiaztatu. */
export function neurria(bertsoa: string, izena: string, aukerak: SilabakAukerak = {}): Diagnosia {
  const [puntuak, [luzea, laburra]] = moldea(izena);
  const testuak = bertsoa.trim().split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  const akatsak: string[] = [];
  const oharrak: string[] = [];
  if (testuak.length !== 2 * puntuak) akatsak.push(`${2 * puntuak} lerro behar dira, ${testuak.length} daude`);

  const lerroak: Lerroa[] = testuak.map((testua, i) => {
    const helburua = i % 2 === 0 ? luzea : laburra;
    const n = silabak(testua, aukerak);
    const aukera = n.lortu(helburua);
    if (!aukera) akatsak.push(`${i + 1}. lerroa: ${helburua} silaba behar, ${n.gutxienez}–${n.gehienez} ditu`);
    if (aukera && helburua === 10 && !etenaDago(testua, 5, 5, aukerak))
      oharrak.push(`${i + 1}. lerroa: ez dago etenik 5/5 (hitz baten erdian)`);
    for (const o of n.oharrak) oharrak.push(`${i + 1}. lerroa: ${o}`); // adib. zenbakiak
    if (testua.endsWith("-")) akatsak.push(`${i + 1}. lerroa: hitza puskatuta lerro-amaieran (3.9)`);
    return { testua, helburua, neurketa: n, aukera };
  });

  const errima = errimak(testuak.filter((_, i) => i % 2 === 1));
  for (const j of errima.okerrak) akatsak.push(`${2 * j + 2}. lerroa: ez du errimatzen (${errima.oinak[j].hitza})`);
  for (const [a, b] of errima.gatazkak)
    akatsak.push(
      `${2 * a + 2}. eta ${2 * b + 2}. lerroek ez dute elkarrekin errimatzen ` +
        `(${errima.oinak[a].hitza} / ${errima.oinak[b].hitza})`,
    );
  for (const [a, b] of errima.potoak)
    akatsak.push(`poto posiblea: ${errima.oinak[a].hitza} (${2 * a + 2}. eta ${2 * b + 2}. lerroak)`);

  const kostua = lerroak.reduce((s, l) => s + (l.aukera ? l.aukera.kostua : 0), 0);
  return { neurria: izena, ondo: akatsak.length === 0, lerroak, errima, kostua, akatsak, oharrak };
}
