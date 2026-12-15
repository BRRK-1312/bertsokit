/**
 * Analisi morfologiko arina eta ahaidetasun lexikoa (Python-eko `morfologia.py`-ren bertsio berdina, 0.4.0).
 *
 * Motor propioa, erregela deklaratiboekin (`arauak.json` → "morfologia") eta kanpoko lema-lexiko batekin
 * (`Lexikoa`). Atzizki bakar bat kentzen du (deklinabidea, aditz-izena, partizipioa) eta lema-hautagaiak
 * lexikoan egiaztatzen ditu; hautagaiak ordena determinista batean (lema luzeena lehenik).
 */
import { ARAUAK } from "./arauak.js";
import { garbitu, silabak as neurtu } from "./silabak.js";

const M = ARAUAK.morfologia;
const luzeenetik = (z: string[]) =>
  [...new Set(z)].sort((a, b) => b.length - a.length || (a < b ? -1 : a > b ? 1 : 0));
const IZEN = luzeenetik(M.izen_atzizkiak as string[]);
const ADITZ_IZEN = luzeenetik(M.aditz_atzizkiak.izen_formak as string[]);
const PARTIZIPIO = luzeenetik(M.aditz_atzizkiak.partizipio_formak as string[]);
const ERRO_BUKAERAK = M.erro_bukaerak as string[];
const ELKARKETA = M.elkarketa_formak as Record<string, string>;
const OSAGAIA = M.osagaia as unknown as { kategoriak: string[]; letra_min: number; silaba_min: number; aurrea_min: number };
const JOKATUAK = new Map<string, string[]>();
for (const [lema, formak] of Object.entries(M.aditz_jokatuak as Record<string, unknown>)) {
  if (lema.startsWith("_")) continue;
  for (const f of formak as string[]) {
    const z = JOKATUAK.get(f);
    if (z) z.push(lema);
    else JOKATUAK.set(f, [lema]);
  }
}
const MOTA_ORDENA: Record<string, number> = { jokatua: 0, oina: 1, izena: 2, aditza: 3, partizipioa: 4 };
const ADITZ_IZEN_BUKAERAK = ["tze", "te"];

const alderatu = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);

export type LexikoSarrera = string | [string, string | string[]] | [string] | { lema: string; kategoriak?: string[] };

export interface LexikoDatuak {
  metadatuak?: Record<string, unknown>;
  sarrerak: { lema: string; kategoriak?: string[] }[];
}

export interface Analisia {
  lema: string;
  kategoriak: string[];
  atzizkia: string; // azaleko atzizkia ("" atzizkirik gabe)
  mota: string; // jokatua | oina | izena | aditza | partizipioa
  osagaiak: string[]; // hitz elkartua bada: ["jat", "etxe"]
}

export interface Morfologia {
  hitza: string;
  analisiak: Analisia[]; // ordena determinista; lehena = hautatua
  ezaguna: boolean;
  lema: string | null;
  kategoria: string | null;
  atzizkiak: string[];
  osagaiak: string[];
  anbiguoa: boolean;
}

/** Lema-zerrenda kategoriekin (IZE, ADJ, ADI, ADB…). */
export class Lexikoa {
  readonly metadatuak: Record<string, unknown>;
  /** @internal */ readonly cache = new Map<string, Morfologia>();

  constructor(
    readonly lemak: Map<string, string[]>,
    metadatuak: Record<string, unknown> = {},
  ) {
    this.metadatuak = metadatuak;
  }

  static sortu(sarrerak: Iterable<LexikoSarrera>, metadatuak: Record<string, unknown> = {}): Lexikoa {
    const lemak = new Map<string, Set<string>>();
    for (const s of sarrerak) {
      let lema: string;
      let kat: string | string[] | undefined;
      if (typeof s === "string") [lema, kat] = [s, []];
      else if (Array.isArray(s)) [lema, kat] = [s[0], s[1] ?? []];
      else [lema, kat] = [s.lema, s.kategoriak ?? []];
      const katak = typeof kat === "string" ? [kat] : kat;
      const garbia = garbitu(lema);
      if (garbia.length !== 1) continue;
      let multzoa = lemak.get(garbia[0]);
      if (!multzoa) lemak.set(garbia[0], (multzoa = new Set()));
      for (const k of katak) multzoa.add(k);
    }
    return new Lexikoa(new Map([...lemak].map(([l, k]) => [l, [...k].sort(alderatu)])), metadatuak);
  }

  static irakurri(datuak: LexikoDatuak | string): Lexikoa {
    const d: LexikoDatuak = typeof datuak === "string" ? JSON.parse(datuak) : datuak;
    return Lexikoa.sortu(d.sarrerak, d.metadatuak ?? {});
  }

  /** Fitxategitik (Node bakarrik). */
  static async kargatu(bidea: string): Promise<Lexikoa> {
    const modulua: string = "node:fs/promises";
    const fs = (await import(modulua)) as { readFile(bidea: string, kodeketa: string): Promise<string> };
    return Lexikoa.irakurri(await fs.readFile(bidea, "utf8"));
  }

  datuak(): LexikoDatuak {
    return { metadatuak: this.metadatuak, sarrerak: [...this.lemak].map(([lema, kategoriak]) => ({ lema, kategoriak })) };
  }

  get length(): number {
    return this.lemak.size;
  }

  has(lema: string): boolean {
    return this.lemak.has(lema);
  }

  kategoriak(lema: string): string[] {
    return this.lemak.get(lema) ?? [];
  }

  aditza(lema: string): boolean {
    return this.kategoriak(lema).includes("ADI");
  }
}

const naturalakCache = new Map<string, number>();
function naturalak(hitza: string): number {
  let n = naturalakCache.get(hitza);
  if (n === undefined) naturalakCache.set(hitza, (n = neurtu(hitza).naturala));
  return n;
}

const erroak = (erroa: string) => ERRO_BUKAERAK.map((b) => erroa + b);

function aurreaOnartua(aurrea: string, lexikoa: Lexikoa): boolean {
  if (lexikoa.has(aurrea)) return true;
  if (aurrea in ELKARKETA && lexikoa.has(ELKARKETA[aurrea])) return true;
  if ([..."aeiou"].some((v) => lexikoa.has(aurrea + v))) return true; // bank-etxe (banku), land-etxe (landa)
  return erroak(aurrea).some((l) => l !== aurrea && lexikoa.aditza(l)); // hel-buru (heldu), konpon-bide
}

/** Lema elkartua bada, [aurrea, osagaia] (osagai luzeena); bestela []. */
export function osagaiak(lema: string, lexikoa: Lexikoa): string[] {
  const lemaKat = lexikoa.kategoriak(lema);
  if (lemaKat.length && !lemaKat.some((x) => OSAGAIA.kategoriak.includes(x))) return []; // elkartua izena edo izenondoa da
  for (let k = OSAGAIA.aurrea_min; k <= lema.length - OSAGAIA.letra_min; k++) {
    const [aurrea, osagaia] = [lema.slice(0, k), lema.slice(k)];
    const kat = lexikoa.kategoriak(osagaia);
    if (
      lexikoa.has(osagaia) &&
      (!kat.length || kat.some((x) => OSAGAIA.kategoriak.includes(x))) &&
      naturalak(osagaia) >= OSAGAIA.silaba_min &&
      aurreaOnartua(aurrea, lexikoa)
    )
      return [aurrea, osagaia];
  }
  return [];
}

function hautagaiak(hitza: string): [string, string, string][] {
  const emaitza: [string, string, string][] = [[hitza, "", "oina"]];
  for (const a of IZEN)
    if (hitza.endsWith(a) && hitza.length > a.length) {
      const erroa = hitza.slice(0, -a.length);
      emaitza.push([erroa, a, "izena"], [erroa + "a", a, "izena"]);
      if (erroa.endsWith("rr")) emaitza.push([erroa.slice(0, -1), a, "izena"]);
    }
  for (const a of ADITZ_IZEN)
    if (hitza.endsWith(a) && hitza.length > a.length)
      for (const lema of erroak(hitza.slice(0, -a.length))) emaitza.push([lema, a, "aditza"]);
  for (const a of PARTIZIPIO)
    if (hitza.endsWith(a) && hitza.length > a.length) emaitza.push([hitza.slice(0, -a.length), a, "partizipioa"]);
  return emaitza;
}

function aditzIzena(lema: string, lexikoa: Lexikoa): boolean {
  return ADITZ_IZEN_BUKAERAK.some((b) => lema.endsWith(b) && erroak(lema.slice(0, -b.length)).some((l) => lexikoa.aditza(l)));
}

function morfologiaSortu(hitza: string, analisiak: Analisia[]): Morfologia {
  const lehena = analisiak[0];
  return {
    hitza, analisiak, ezaguna: analisiak.length > 0, lema: lehena ? lehena.lema : null,
    kategoria: lehena && lehena.kategoriak.length ? lehena.kategoriak[0] : null,
    atzizkiak: lehena && lehena.atzizkia ? [lehena.atzizkia] : [], osagaiak: lehena ? [...lehena.osagaiak] : [],
    anbiguoa: new Set(analisiak.map((a) => a.lema)).size > 1,
  };
}

function analizatu(hitza: string, lexikoa: Lexikoa): Morfologia {
  const ikusiak = new Set<string>();
  const analisiak: Analisia[] = [];
  for (const lema of JOKATUAK.get(hitza) ?? []) {
    ikusiak.add(`${lema}\u0000`);
    const kat = lexikoa.kategoriak(lema);
    analisiak.push({ lema, kategoriak: kat.length ? [...kat] : ["ADI"], atzizkia: "", mota: "jokatua", osagaiak: [] });
  }
  for (const [lema, atzizkia, mota] of hautagaiak(hitza)) {
    const g = `${lema}\u0000${atzizkia}`;
    if (!lexikoa.has(lema) || ikusiak.has(g)) continue;
    if ((mota === "aditza" || mota === "partizipioa") && !lexikoa.aditza(lema)) continue;
    ikusiak.add(g);
    analisiak.push({ lema, kategoriak: [...lexikoa.kategoriak(lema)], atzizkia, mota, osagaiak: osagaiak(lema, lexikoa) });
  }
  const gakoa = (a: Analisia) =>
    [Number(a.mota !== "jokatua"), Number((a.mota === "oina" || a.mota === "izena") && aditzIzena(a.lema, lexikoa)),
      -a.lema.length, a.atzizkia.length, MOTA_ORDENA[a.mota]] as number[];
  analisiak.sort((x, y) => {
    const [gx, gy] = [gakoa(x), gakoa(y)];
    for (let i = 0; i < gx.length; i++) if (gx[i] !== gy[i]) return gx[i] - gy[i];
    return alderatu(x.lema, y.lema) || alderatu(x.atzizkia, y.atzizkia);
  });
  return morfologiaSortu(hitza, analisiak);
}

/** @internal */
export function morfologiaHitza(hitza: string, lexikoa: Lexikoa): Morfologia {
  let m = lexikoa.cache.get(hitza);
  if (!m) lexikoa.cache.set(hitza, (m = analizatu(hitza, lexikoa)));
  return m;
}

/** Hitz baten analisiak (lema, kategoriak, atzizkia, osagaiak). Lerro bat ematen bada, azken hitza. */
export function morfologia(hitza: string, lexikoa: Lexikoa): Morfologia {
  const hitzak = garbitu(hitza);
  return hitzak.length ? morfologiaHitza(hitzak[hitzak.length - 1], lexikoa) : morfologiaSortu(hitza, []);
}

/** `hitza` = oinarria + `atzizkia`, eta oinarria lexikoan (zuzenean, -a lemekin edo aditz-erro gisa)? */
export function oinarriaBadago(hitza: string, atzizkia: string, lexikoa: Lexikoa): boolean {
  const oinarria = hitza.endsWith(atzizkia) ? hitza.slice(0, hitza.length - atzizkia.length) : "";
  if (oinarria.length < OSAGAIA.aurrea_min) return false;
  return lexikoa.has(oinarria) || lexikoa.has(oinarria + "a") || erroak(oinarria).some((l) => l !== oinarria && lexikoa.aditza(l));
}

export interface Ahaidetasuna {
  lemaBera: boolean;
  osagaiKomuna: string | null;
  atzizkiKomuna: string | null;
  hitzElkartua: boolean;
  kointzidentziaGrafikoa: boolean;
  potoPosiblea: boolean;
  egoera: "egiaztatua" | "zehaztugabea";
  barneErrepikapena: boolean; // lema bera, edo baten lema bestearen osagaia (etxea / jatetxea)
}

function barnean(a: string, b: string): boolean {
  if (!a || !b || a === b) return false;
  const [laburra, luzea] = a.length < b.length ? [a, b] : [b, a];
  return luzea.endsWith(laburra);
}

/** Bi hitzen (edo lerro-amaieren) ahaidetasun lexikoa, morfologiaren arabera. */
export function ahaidetasuna(a: string, b: string, lexikoa: Lexikoa): Ahaidetasuna {
  const [ga, gb] = [garbitu(a), garbitu(b)];
  const [ha, hb] = [ga.length ? ga[ga.length - 1] : "", gb.length ? gb[gb.length - 1] : ""];
  const [ma, mb] = [morfologiaHitza(ha, lexikoa), morfologiaHitza(hb, lexikoa)];
  if (!ma.ezaguna || !mb.ezaguna)
    return {
      lemaBera: false, osagaiKomuna: null, atzizkiKomuna: null, hitzElkartua: false, kointzidentziaGrafikoa: false,
      potoPosiblea: false, egoera: "zehaztugabea", barneErrepikapena: false,
    };
  const [la, lb] = [ma.analisiak[0], mb.analisiak[0]];
  const lemaBera = la.lema === lb.lema;
  let osagai: string | null = null;
  let lemaOsagai = false;
  if (!lemaBera) {
    if (lb.osagaiak.length && la.lema === lb.osagaiak[lb.osagaiak.length - 1]) [osagai, lemaOsagai] = [la.lema, true];
    else if (la.osagaiak.length && lb.lema === la.osagaiak[la.osagaiak.length - 1]) [osagai, lemaOsagai] = [lb.lema, true];
    else if (la.osagaiak.length && lb.osagaiak.length && la.osagaiak[la.osagaiak.length - 1] === lb.osagaiak[lb.osagaiak.length - 1])
      osagai = la.osagaiak[la.osagaiak.length - 1];
  }
  const potoPosiblea = lemaBera && ha !== hb;
  return {
    lemaBera, osagaiKomuna: osagai, atzizkiKomuna: la.atzizkia && la.atzizkia === lb.atzizkia ? la.atzizkia : null,
    hitzElkartua: la.osagaiak.length > 0 || lb.osagaiak.length > 0,
    kointzidentziaGrafikoa: barnean(ha, hb) && !lemaBera && osagai === null, potoPosiblea, egoera: "egiaztatua",
    barneErrepikapena: potoPosiblea || lemaOsagai,
  };
}
