/**
 * Hiztegiak, alderantzizko errima-bilaketa eta oin-multzoak (Python-eko `hiztegia.py`-ren bertsio berdina, 0.3.0).
 *
 * Liburutegiak ez dakar hiztegirik: `Hiztegia.sortu(hitzak)`, `Hiztegia.irakurri(json)` edo (Node)
 * `await Hiztegia.kargatu(fitxategia)`. Kargatu ondoren, dena lineaz kanpo dabil.
 *
 * Indizea: errima-gakoa bere bokal-multzorik gabe. Bi hitzek errimatzen badute, sail bera dute;
 * beraz oin-multzo bat sail bakar baten barruan dago. Sail barruan bateragarritasuna bikoteka.
 */
import { aberastasuna, atzizkiKomuna, atzizkiKopurua, batDatoz, doitu, type Gakoa, oina } from "./errima.js";
import { moldea } from "./neurria.js";
import type { Lexikoa } from "./morfologia.js";
import { garbitu, type Neurketa, silabak as neurtu } from "./silabak.js";

export interface Sarrera {
  hitza: string;
  maiztasuna: number;
  silabak: number; // silaba naturalak (kargatzean motor honekin kalkulatuak)
  iturria: string;
  /** @internal */ neurketa: Neurketa;
  /** @internal */ gakoa: Gakoa;
}

export interface ErrimaHautagaia {
  hitza: string;
  maiztasuna: number;
  naturala: number;
  gutxienez: number;
  gehienez: number;
  kostua: number; // lizentzien kostua eskatutako silaba-kopurura iristeko (0 lizentziarik gabe)
  lizentziak: string[]; // erabilitako lizentzia-motak
  aberastasuna: number; // aberastasuna(bilatutakoa, hitza): fonetikoa
  aberastasunDoitua: number; // barne- eta atzizki-errepikapenak kontuan (aberastasunDoitua())
  barneErrepikapena: boolean; // etxea / jatetxea
  atzizkiKomuna: string | null; // -tzera, -arentzat…
}

export interface OinMultzoa {
  oinak: string[]; // alfabetikoki; azkenOina, emanez gero, azkena
  aberastasuna: number; // bikote guztien aberastasun fonetikoaren batez bestekoa (balio gordina)
  aberastasunMin: number; // bikoterik txarrena (fonetikoa)
  aberastasunDoitua: number; // batez bestekoa, barne- eta atzizki-errepikapenak doituta (ordena honen arabera)
  aberastasunDoituMin: number; // bikoterik txarrena (doitua)
  kostua: number; // lizentzien kostua guztira
  maiztasuna: number; // maiztasunen batura
}

export type HitzSarrera = string | [string, number] | { hitza: string; maiztasuna?: number; iturria?: string };

export interface HiztegiDatuak {
  metadatuak?: Record<string, unknown>;
  sarrerak: { hitza: string; maiztasuna?: number; silabak?: number; iturria?: string }[];
}

/** Indize-saila: gakoa bokal-multzorik gabe. Gako hutsak ez du errimatzen. */
function sailGakoa(gakoa: Gakoa): string | null {
  if (!gakoa.length) return null;
  return JSON.stringify(gakoa.length === 4 ? ["a", ...gakoa.slice(1)] : gakoa);
}

/** Kode-puntuen araberako alderaketa (Python-eko str alderaketa bezala). */
function alderatu(a: string, b: string): number {
  return a < b ? -1 : a > b ? 1 : 0;
}

/** Hitz-zerrenda indexatua. Sarrera bakoitza hitz bakar bat da (minuskulaz, azenturik gabe, ñ gordeta). */
export class Hiztegia {
  readonly metadatuak: Record<string, unknown>;
  private readonly hitzez = new Map<string, Sarrera>();
  /** @internal */ readonly sailak = new Map<string, Sarrera[]>();

  constructor(
    readonly sarrerak: Sarrera[],
    metadatuak: Record<string, unknown> = {},
  ) {
    this.metadatuak = metadatuak;
    for (const s of sarrerak) {
      this.hitzez.set(s.hitza, s);
      const g = sailGakoa(s.gakoa);
      if (g === null) continue;
      const saila = this.sailak.get(g);
      if (saila) saila.push(s);
      else this.sailak.set(g, [s]);
    }
  }

  /**
   * Hitzetatik: "etxea", ["etxea", 120] edo {hitza, maiztasuna, iturria}.
   * Hitz bakar bat ematen ez dutenak baztertzen dira; errepikatuetan maiztasun handiena.
   */
  static sortu(hitzak: Iterable<HitzSarrera>, iturria = "", metadatuak: Record<string, unknown> = {}): Hiztegia {
    const bildu = new Map<string, [number, string]>();
    for (const h of hitzak) {
      let testua: string, maiztasuna: number, it: string;
      if (typeof h === "string") [testua, maiztasuna, it] = [h, 0, iturria];
      else if (Array.isArray(h)) [testua, maiztasuna, it] = [h[0], Math.trunc(Number(h[1])), iturria];
      else [testua, maiztasuna, it] = [h.hitza, Math.trunc(Number(h.maiztasuna ?? 0)), h.iturria ?? iturria];
      const garbia = garbitu(testua);
      if (garbia.length !== 1) continue;
      const hitza = garbia[0];
      const lehena = bildu.get(hitza);
      if (!lehena) bildu.set(hitza, [maiztasuna, it]);
      else if (maiztasuna > lehena[0]) lehena[0] = maiztasuna;
    }
    const sarrerak: Sarrera[] = [];
    for (const [hitza, [maiztasuna, it]] of bildu) {
      const n = neurtu(hitza);
      sarrerak.push({ hitza, maiztasuna, silabak: n.naturala, iturria: it, neurketa: n, gakoa: oina(hitza).gakoa });
    }
    return new Hiztegia(sarrerak, metadatuak);
  }

  /** JSON formatua: {metadatuak, sarrerak: [{hitza, maiztasuna, silabak, iturria}]}. Silabak berriz kalkulatzen dira. */
  static irakurri(datuak: HiztegiDatuak | string): Hiztegia {
    const d: HiztegiDatuak = typeof datuak === "string" ? JSON.parse(datuak) : datuak;
    return Hiztegia.sortu(d.sarrerak, "", d.metadatuak ?? {});
  }

  /** Fitxategitik (Node bakarrik). */
  static async kargatu(bidea: string): Promise<Hiztegia> {
    const modulua: string = "node:fs/promises"; // @types/node behar ez izateko
    const fs = (await import(modulua)) as { readFile(bidea: string, kodeketa: string): Promise<string> };
    return Hiztegia.irakurri(await fs.readFile(bidea, "utf8"));
  }

  /** Gordetzeko formatua (irakurri-ren alderantzizkoa). */
  datuak(): HiztegiDatuak {
    return {
      metadatuak: this.metadatuak,
      sarrerak: this.sarrerak.map((s) => ({ hitza: s.hitza, maiztasuna: s.maiztasuna, silabak: s.silabak, iturria: s.iturria })),
    };
  }

  get length(): number {
    return this.sarrerak.length;
  }

  has(hitza: string): boolean {
    return this.sarrera(hitza) !== null;
  }

  sarrera(hitza: string): Sarrera | null {
    const garbia = garbitu(hitza);
    return garbia.length === 1 ? (this.hitzez.get(garbia[0]) ?? null) : null;
  }

  /** @internal */
  saila(gakoa: Gakoa): Sarrera[] {
    const g = sailGakoa(gakoa);
    return g === null ? [] : (this.sailak.get(g) ?? []);
  }
}

/** [kostua, lizentziak] silaba-baldintza betetzen bada, bestela null. */
function silabaEgokitzea(
  s: Sarrera,
  helburua: number | null,
  lizentziak: boolean,
  gehienez: number | null = null,
): [number, string[]] | null {
  const n = s.neurketa;
  if (helburua === null && gehienez !== null) {
    if (n.naturala <= gehienez) return [0, []];
    if (!lizentziak) return null;
    helburua = gehienez;
  }
  if (helburua === null) return [0, []];
  if (!lizentziak) return n.naturala === helburua ? [0, []] : null;
  const aukera = n.lortu(helburua);
  if (!aukera) return null;
  return [aukera.kostua, [...aukera.batuak.map((b) => b.mota as string), ...aukera.hautsiak.map(() => "diptongo_haustea")]];
}

export interface ErrimakBilatuAukerak {
  silabak?: number | null;
  lizentziak?: boolean;
  aberastasunaMin?: number;
  topK?: number | null;
  /** true (lehenetsia): aberastasun doituaren arabera; false: fonetikoaren arabera (alderatzeko). */
  kalitateIragazkia?: boolean;
  /** Aukerakoa (0.4.0): barne-errepikapena eta atzizkiak morfologikoki. */
  lexikoa?: Lexikoa | null;
}

/**
 * Hiztegian `hitza`-rekin errimatzen duten hitzak (hitza bera kanpo: potoa).
 * aberastasunaMin fonetikoari aplikatzen zaio. Ordena: kostu txikiena, aberastasun doitu handiena
 * (barne- eta atzizki-errepikapenak), maiztasun handiena, alfabetikoa.
 */
export function errimakBilatu(
  hitza: string,
  hiztegia: Hiztegia,
  { silabak = null, lizentziak = false, aberastasunaMin = 0, topK = null, kalitateIragazkia = true, lexikoa = null }: ErrimakBilatuAukerak = {},
): ErrimaHautagaia[] {
  const o = oina(hitza);
  const emaitzak: ErrimaHautagaia[] = [];
  for (const s of hiztegia.saila(o.gakoa)) {
    if (s.hitza === o.hitza || !batDatoz(o.gakoa, s.gakoa)) continue;
    const e = silabaEgokitzea(s, silabak, lizentziak);
    if (!e) continue;
    const ab = aberastasuna(o.hitza, s.hitza);
    if (ab < aberastasunaMin) continue;
    const n = s.neurketa;
    const dt = doitu(o.hitza, s.hitza, ab, 2, true, lexikoa);
    emaitzak.push({
      hitza: s.hitza, maiztasuna: s.maiztasuna, naturala: n.naturala, gutxienez: n.gutxienez, gehienez: n.gehienez,
      kostua: e[0], lizentziak: e[1], aberastasuna: ab, aberastasunDoitua: dt.aberastasunDoitua,
      barneErrepikapena: dt.barneErrepikapena, atzizkiKomuna: dt.atzizkiKomuna,
    });
  }
  emaitzak.sort(
    (a, b) =>
      a.kostua - b.kostua ||
      (kalitateIragazkia ? b.aberastasunDoitua - a.aberastasunDoitua : b.aberastasuna - a.aberastasuna) || b.maiztasuna - a.maiztasuna || alderatu(a.hitza, b.hitza),
  );
  return topK !== null ? emaitzak.slice(0, topK) : emaitzak;
}

export interface OinakSortuAukerak {
  azkenOina?: string | null;
  silabak?: number | null;
  lizentziak?: boolean;
  topK?: number;
  hautagaiMuga?: number | null;
  /** true (lehenetsia): aberastasun doituaren arabera; false: fonetikoaren arabera (alderatzeko). */
  kalitateIragazkia?: boolean;
  /** Aukerakoa (0.4.0): barne-errepikapena eta atzizkiak morfologikoki. */
  lexikoa?: Lexikoa | null;
}

type Gakoa5 = [number, number, number, number, string[]];

function gakoaAlderatu(a: Gakoa5, b: Gakoa5): number {
  for (let i = 0; i < 4; i++) if (a[i] !== b[i]) return (a[i] as number) < (b[i] as number) ? -1 : 1;
  const [x, y] = [a[4], b[4]];
  for (let i = 0; i < Math.min(x.length, y.length); i++) {
    const c = alderatu(x[i], y[i]);
    if (c) return c;
  }
  return x.length - y.length;
}

/**
 * Oin-multzo bateragarriak: bikote guztiek errimatzen dute, potorik gabe (Python-eko `oinak_sortu`).
 * Oin kopurua neurritik; silabak ez bada ematen, oin bakoitzak puntuaren lerro laburrean sartu behar du.
 * hautagaiMuga: 200 (lehenetsia) bilaketa bizkorra, zehatza hautatutako azpimultzoan; null: bilaketa osoa
 * hiztegi osoan (sail handietan motela). Ordena: aberastasun doituaren batez bestekoa, bikoterik txarrena
 * (doitua), kostu txikiena, maiztasun handiena, alfabetikoa.
 */
export function oinakSortu(
  hitzak: Hiztegia | Iterable<HitzSarrera>,
  neurria: string,
  { azkenOina = null, silabak = null, lizentziak = false, topK = 10, hautagaiMuga = 200, kalitateIragazkia = true, lexikoa = null }: OinakSortuAukerak = {},
): OinMultzoa[] {
  const hiztegia = hitzak instanceof Hiztegia ? hitzak : Hiztegia.sortu(hitzak);
  const [puntuak, [, laburra]] = moldea(neurria);
  if (puntuak < 2) throw new Error("oinakSortu: gutxienez bi puntu behar dira");
  const egokitu = (s: Sarrera) =>
    silabak !== null ? silabaEgokitzea(s, silabak, lizentziak) : silabaEgokitzea(s, null, lizentziak, laburra);

  let aingura: Sarrera | null = null;
  let ainguraKostua = 0;
  let sailak: Sarrera[][];
  if (azkenOina !== null) {
    aingura = hiztegia.sarrera(azkenOina);
    if (!aingura) aingura = Hiztegia.sortu([azkenOina]).sarrerak[0] ?? null; // zerrendatik kanpokoa: maiztasuna 0
    if (!aingura || !aingura.gakoa.length) throw new Error(`azkenOina ez da baliozko hitz bat: '${azkenOina}'`);
    const e = egokitu(aingura);
    if (!e) throw new Error(`azkenOina ez da sartzen eskatutako silabetan: '${azkenOina}'`);
    ainguraKostua = e[0];
    sailak = [hiztegia.saila(aingura.gakoa)];
  } else sailak = [...hiztegia.sailak.values()];

  const onenak: [Gakoa5, OinMultzoa][] = [];
  for (const saila of sailak) {
    let hautagaiak: [Sarrera, number][] = [];
    for (const s of saila) {
      if (aingura && (s.hitza === aingura.hitza || !batDatoz(aingura.gakoa, s.gakoa))) continue;
      const e = egokitu(s);
      if (e) hautagaiak.push([s, e[0]]);
    }
    hautagaiak.sort((a, b) => a[1] - b[1] || b[0].maiztasuna - a[0].maiztasuna || alderatu(a[0].hitza, b[0].hitza));
    if (hautagaiMuga !== null) hautagaiak = hautagaiak.slice(0, hautagaiMuga);
    bilatu(hautagaiak, aingura, ainguraKostua, puntuak, topK, onenak, kalitateIragazkia, lexikoa);
  }
  return onenak.map(([, m]) => m);
}

/** Adarkatu eta mugatu sail bakar batean. `onenak` lekuan eguneratzen da (topK). */
function bilatu(
  hautagaiak: [Sarrera, number][],
  aingura: Sarrera | null,
  ainguraKostua: number,
  k: number,
  topK: number,
  onenak: [Gakoa5, OinMultzoa][],
  kalitatea = true,
  lexikoa: Lexikoa | null = null,
): void {
  const behar = k - (aingura ? 1 : 0);
  if (hautagaiak.length < behar || topK <= 0) return;
  const n = hautagaiak.length;
  const hitzak = hautagaiak.map(([s]) => s.hitza);
  const w: (number | null)[][] = Array.from({ length: n }, () => new Array<number | null>(n).fill(null));
  for (let i = 0; i < n; i++)
    for (let j = i + 1; j < n; j++)
      if (batDatoz(hautagaiak[i][0].gakoa, hautagaiak[j][0].gakoa)) w[i][j] = w[j][i] = aberastasuna(hitzak[i], hitzak[j]);
  const wa = aingura ? hitzak.map((h) => aberastasuna(h, aingura.hitza)) : null;
  // Goi-muga doitua bikote bakoitzeko (edozein multzotan doitua ≤ hau): bilaketa mugatzeko
  // (kalitatea false: fonetikoa, muga = balio gordina)
  const u = kalitatea
    ? w.map((errenkada, i) => errenkada.map((x, j) => (x === null ? null : doitu(hitzak[i], hitzak[j], x, null, true, lexikoa).aberastasunDoitua)))
    : w;
  const ua = wa && aingura ? (kalitatea ? wa.map((x, i) => doitu(hitzak[i], aingura.hitza, x, null, true, lexikoa).aberastasunDoitua) : wa) : null;
  const maxw = hitzak.map((_, i) => {
    const balioak = [...(u[i].filter((x) => x !== null) as number[]), ...(ua ? [ua[i]] : [])];
    return balioak.length ? Math.max(...balioak) : -1;
  });
  // maxw beheranzko ordenan: hurrengo hautagaien bikote guztiak ≤ maxw[hurrengoa]
  const ordena = hitzak
    .map((_, i) => i)
    .sort(
      (a, b) =>
        maxw[b] - maxw[a] ||
        hautagaiak[a][1] - hautagaiak[b][1] ||
        hautagaiak[b][0].maiztasuna - hautagaiak[a][0].maiztasuna ||
        alderatu(hitzak[a], hitzak[b]),
    );
  const bikoteak = (k * (k - 1)) / 2;

  /** Aberastasun doituaren batura eta minimoa, ordena kanonikoan (alfabetikoki, azkenOina azkena). */
  const doituMultzoa = (aukeratuak: number[]): [number, number] => {
    const indizeak: (number | null)[] = [...[...aukeratuak].sort((a, b) => alderatu(hitzak[a], hitzak[b])), ...(aingura ? [null] : [])];
    const oinak = indizeak.map((i) => (i !== null ? hitzak[i] : aingura!.hitza));
    const balioak: number[] = [];
    for (let x = 0; x < oinak.length; x++)
      for (let y = x + 1; y < oinak.length; y++) {
        const ix = indizeak[x] as number;
        const iy = indizeak[y];
        const gordina = iy !== null ? (w[ix][iy] as number) : wa![ix];
        balioak.push(doitu(oinak[x], oinak[y], gordina, atzizkiKopurua(oinak, atzizkiKomuna(oinak[x], oinak[y], lexikoa), lexikoa),
          true, lexikoa).aberastasunDoitua);
      }
    return [balioak.reduce((s, v) => s + v, 0), Math.min(...balioak)];
  };

  const sakondu = (
    p: number, aukeratuak: number[], batura: number, minimoa: number, kostua: number, maiztasuna: number,
    eginak: number, muga: number,
  ) => {
    if (aukeratuak.length === behar) {
      const [dBatura, dMinimoa] = doituMultzoa(aukeratuak);
      const oinak = [...aukeratuak.map((i) => hitzak[i]).sort(alderatu), ...(aingura ? [aingura.hitza] : [])];
      const g: Gakoa5 = kalitatea
        ? [-(dBatura / bikoteak), -dMinimoa, kostua, -maiztasuna, oinak]
        : [-(batura / bikoteak), -minimoa, kostua, -maiztasuna, oinak];
      if (onenak.length < topK || gakoaAlderatu(g, onenak[onenak.length - 1][0]) < 0) {
        let lekua = onenak.findIndex(([x]) => gakoaAlderatu(g, x) < 0);
        if (lekua < 0) lekua = onenak.length;
        onenak.splice(lekua, 0, [g, {
          oinak, aberastasuna: batura / bikoteak, aberastasunMin: minimoa,
          aberastasunDoitua: dBatura / bikoteak, aberastasunDoituMin: dMinimoa, kostua, maiztasuna,
        }]);
        if (onenak.length > topK) onenak.pop();
      }
      return;
    }
    for (let q = p; q < n; q++) {
      if (n - q < behar - aukeratuak.length) return;
      const i = ordena[q];
      if (maxw[i] < 0) return;
      // muga: eginda dauden bikoteen goi-muga + falta direnak ≤ maxw[i] (ordena beheranzkoa)
      if (onenak.length === topK && (muga + (bikoteak - eginak) * maxw[i]) / bikoteak < -onenak[onenak.length - 1][0][0]) return;
      const balioak = aukeratuak.map((j) => w[i][j]);
      if (balioak.some((x) => x === null)) continue;
      const mugak = aukeratuak.map((j) => u[i][j] as number);
      if (wa && ua) {
        balioak.push(wa[i]);
        mugak.push(ua[i]);
      }
      const b = balioak as number[];
      const [s, kostuI] = hautagaiak[i];
      sakondu(q + 1, [...aukeratuak, i], batura + b.reduce((x, y) => x + y, 0), Math.min(minimoa, ...b),
        kostua + kostuI, maiztasuna + s.maiztasuna, eginak + b.length, muga + mugak.reduce((x, y) => x + y, 0));
    }
  };
  sakondu(0, [], 0, Infinity, ainguraKostua, aingura ? aingura.maiztasuna : 0, 0, 0);
}
