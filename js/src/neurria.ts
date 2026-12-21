/**
 * Bertso batek neurri bat betetzen duen egiaztatu (Python-eko `bertsokit.neurria`-ren bertsio berdina).
 *
 * Estrofa bat N puntuz osatzen da; puntu bakoitza bi lerrok: handikoetan 10/8, txikikoetan
 * 7/6 (3.1), berdinetan 8/8. Puntu bakoitzaren amaierak errimatu behar du (4.1).
 * Handikoen 10eko lerroek etena dute 5/5; doinuaren araberakoa denez (3.4), abisua da.
 */
import { batDatoz, type ErrimaEmaitza, errimak } from "./errima.js";
import { ahaidetasuna, type Lexikoa } from "./morfologia.js";
import { type Aukera, type Neurketa, puskatuta, type SilabakAukerak, silabak, zifrakDitu } from "./silabak.js";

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

export type AkatsMota = "lerro_kopurua" | "silabak" | "zenbakiak" | "puskatuta" | "errima" | "gatazka" | "potoa";

export interface Akatsa {
  mota: AkatsMota;
  lerroak: number[]; // 1etik hasita; lerro_kopurua-n hutsik
  mezua: string;
}

const LERRO_AKATSAK: ReadonlySet<AkatsMota> = new Set(["silabak", "zenbakiak", "puskatuta"]);

export interface Diagnosia {
  neurria: string;
  ondo: boolean;
  lerroak: Lerroa[];
  errima: ErrimaEmaitza;
  kostua: number; // erabilitako lizentziak (sinalefak…)
  akatsak: string[];
  oharrak: string[]; // abisuak: ez dute `ondo` aldatzen
  akatsEgituratuak: Akatsa[];
  /** Akats formalak, potoak kanpo: lerro bakoitzak akats bakarra (mezu eratorriak ez dira bikoizten). */
  akatsKopurua: number;
}

/** i. lerroak (1etik) akats formalen bat du (silabak, zenbakiak, puskatuta)? */
export function lerroAkatsa(d: Diagnosia, i: number): boolean {
  return d.akatsEgituratuak.some((a) => LERRO_AKATSAK.has(a.mota) && a.lerroak.length === 1 && a.lerroak[0] === i);
}

function akatsKopurua(akatsak: Akatsa[]): number {
  const gakoak = new Set<string>();
  for (const a of akatsak) {
    if (a.mota === "potoa") continue;
    gakoak.add(JSON.stringify([LERRO_AKATSAK.has(a.mota) ? "lerroa" : a.mota, a.lerroak]));
  }
  return gakoak.size;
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
export interface NeurriaAukerak extends SilabakAukerak {
  /** Aukerakoa (0.4.0): abisu morfologikoak (lema bera, osagai komuna); ez du `ondo` aldatzen. */
  lexikoa?: Lexikoa | null;
}

const bukaera = (o: { hitza: string; aurrekoa?: string | null }) => (o.aurrekoa ? `${o.aurrekoa} ${o.hitza}` : o.hitza);

export function neurria(bertsoa: string, izena: string, aukerak: NeurriaAukerak = {}): Diagnosia {
  const lexikoa = aukerak.lexikoa ?? null;
  const [puntuak, [luzea, laburra]] = moldea(izena);
  const testuak = bertsoa.trim().split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  const akatsak: Akatsa[] = [];
  const oharrak: string[] = [];
  const gehitu = (mota: AkatsMota, lerroak: number[], mezua: string) => akatsak.push({ mota, lerroak, mezua });
  if (testuak.length !== 2 * puntuak)
    gehitu("lerro_kopurua", [], `${2 * puntuak} lerro behar dira, ${testuak.length} daude`);

  const lerroak: Lerroa[] = testuak.map((testua, i) => {
    const helburua = i % 2 === 0 ? luzea : laburra;
    const n = silabak(testua, aukerak);
    const aukera = n.lortu(helburua);
    const zenbakiak = zifrakDitu(testua);
    // zenbakiak: ezin da neurtu; behin-behineko kontaketak ez du akats gehigarririk sortzen
    if (zenbakiak) gehitu("zenbakiak", [i + 1], `${i + 1}. lerroa: zenbakiak letraz idatzi behar dira`);
    else if (!aukera)
      gehitu("silabak", [i + 1], `${i + 1}. lerroa: ${helburua} silaba behar, ${n.gutxienez}–${n.gehienez} ditu`);
    if (aukera && !zenbakiak && helburua === 10 && !etenaDago(testua, 5, 5, aukerak))
      oharrak.push(`${i + 1}. lerroa: ez dago etenik 5/5 (hitz baten erdian)`);
    for (const o of n.oharrak) if (!(zenbakiak && o.startsWith("zenbakiak"))) oharrak.push(`${i + 1}. lerroa: ${o}`);
    if (puskatuta(testua)) gehitu("puskatuta", [i + 1], `${i + 1}. lerroa: hitza puskatuta lerro-amaieran (3.9)`);
    return { testua, helburua, neurketa: n, aukera };
  });

  const errima = errimak(testuak.filter((_, i) => i % 2 === 1), lexikoa);
  for (const j of errima.okerrak)
    gehitu("errima", [2 * j + 2], `${2 * j + 2}. lerroa: ez du errimatzen (${errima.oinak[j].hitza})`);
  for (const [a, b] of errima.gatazkak)
    gehitu(
      "gatazka",
      [2 * a + 2, 2 * b + 2],
      `${2 * a + 2}. eta ${2 * b + 2}. lerroek ez dute elkarrekin errimatzen ` +
        `(${errima.oinak[a].hitza} / ${errima.oinak[b].hitza})`,
    );
  for (const [a, b] of errima.potoak)
    gehitu("potoa", [2 * a + 2, 2 * b + 2], `poto posiblea: ${errima.oinak[a].hitza} (${2 * a + 2}. eta ${2 * b + 2}. lerroak)`);
  // kalitate-abisua (0.3.1): ez du `ondo` aldatzen
  for (const [atzizkia, kideak] of errima.atzizkiErrepikapenak)
    oharrak.push(`atzizki bera ${kideak.length} oinetan (-${atzizkia}): ${kideak.map((k) => errima.oinak[k].hitza).join(" / ")}`);
  if (lexikoa) {
    // abisu morfologikoak (0.4.0): errimatzen duten eta poto ez diren bikoteetan
    const o = errima.oinak;
    for (let a = 0; a < o.length; a++)
      for (let b = a + 1; b < o.length; b++) {
        if (errima.potoak.some(([x, y]) => x === a && y === b) || !batDatoz(o[a].gakoa, o[b].gakoa)) continue;
        const ah = ahaidetasuna(o[a].lerroa, o[b].lerroa, lexikoa); // lerro osoa: laguntzaileak (4.11)
        const zein = `${2 * a + 2}. eta ${2 * b + 2}. lerroak`;
        const bik = `${bukaera(o[a])} / ${bukaera(o[b])}`;
        if (ah.abisua && ah.erlazioa === "lema_bera") oharrak.push(`${zein}: lema bera, ${ah.lema} (${bik})`);
        else if (ah.abisua && ah.erlazioa === "elkartu_egiaztatua") oharrak.push(`${zein}: osagai errepikatua, ${ah.lema} (${bik})`);
        else if (ah.abisua && ah.erlazioa === "aldaera") oharrak.push(`${zein}: aldaera bera, ${ah.lema} (${bik})`);
      }
  }

  const kostua = lerroak.reduce((s, l) => s + (l.aukera ? l.aukera.kostua : 0), 0);
  return {
    neurria: izena,
    ondo: akatsak.length === 0,
    lerroak,
    errima,
    kostua,
    akatsak: akatsak.map((a) => a.mezua),
    oharrak,
    akatsEgituratuak: akatsak,
    akatsKopurua: akatsKopurua(akatsak),
  };
}
