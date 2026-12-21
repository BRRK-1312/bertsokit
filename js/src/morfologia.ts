/**
 * Analisi morfologiko arina eta ahaidetasun lexikoa (Python-eko `morfologia.py`-ren bertsio berdina, 0.4.0).
 *
 * Motor propioa, erregela deklaratiboekin (`arauak.json` → "morfologia") eta kanpoko lema-lexiko batekin
 * (`Lexikoa`). Atzizki bakar bat kentzen du (deklinabidea, aditz-izena, partizipioa) eta lema-hautagaiak
 * lexikoan egiaztatzen ditu; hautagaiak ordena determinista batean (lema luzeena lehenik).
 */
import { ARAUAK } from "./arauak.js";
import { ALDAERAK_DATUAK } from "./aldaerak.js";
import { ELKARTU_EGIAZTATUAK } from "./elkartuak.js";
import { oina, potoa } from "./errima.js";
import { garbitu, silabak as neurtu } from "./silabak.js";

const M = ARAUAK.morfologia;
const luzeenetik = (z: string[]) =>
  [...new Set(z)].sort((a, b) => b.length - a.length || (a < b ? -1 : a > b ? 1 : 0));
const IZEN = luzeenetik(M.izen_atzizkiak as string[]);
const ADITZ_IZEN = luzeenetik(M.aditz_atzizkiak.izen_formak as string[]);
const PARTIZIPIO = luzeenetik(M.aditz_atzizkiak.partizipio_formak as string[]);
const ERRO_BUKAERAK = M.erro_bukaerak as string[];
const ELKARKETA = M.elkarketa_formak as Record<string, string>;
const OSAGAIA = M.osagaia as unknown as {
  kategoriak: string[]; atzizki_buruak: string[]; osagai_gardenak?: string[]; letra_min: number; silaba_min: number;
  aurrea_min: number;
};
const GARDENAK = new Set(OSAGAIA.osagai_gardenak ?? []);
const AFIXUAK = M.jokatu_afixuak as unknown as { aurrizkiak: [string, string][]; atzizkiak: string[] };

/** Egiaztatutako elkartu bat: osagaiak (lemak), errepikatua (zein lemaren errepikapena den) eta iturria. */
export interface ElkartuEgiaztatua {
  osagaiak: string[];
  errepikatua: string;
  iturria: string;
}
// Egiaztatutako elkartuak (0.4.1): zigortzen diren bakarrak. Fitxategi deklaratibo bereizia.
const ELKARTUAK = ELKARTU_EGIAZTATUAK.elkartuak as Record<string, ElkartuEgiaztatua>;

/** Aldaera grafiko edo dialektalak (0.4.2): lema nagusiaren aldaerak eta iturria. */
export interface Aldaera {
  aldaerak: string[];
  iturria: string;
}
const ALDAERAK = ALDAERAK_DATUAK.aldaerak as Record<string, Aldaera>;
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
  osagaiak: readonly string[]; // hitz elkartua bada: ["jan", "etxe"] edo ["pilota", "leku"]
  elkarketa: string; // "egiaztatua" (elkartu_egiaztatuak.json) | "ondorioztatua" (erregelaz) | ""
}

/** Aldaezina (Object.freeze): cachean gordetzen da. */
export interface Morfologia {
  readonly hitza: string;
  readonly analisiak: readonly Readonly<Analisia>[]; // ordena determinista; lehena = hautatua
  readonly ezaguna: boolean;
  readonly lema: string | null;
  readonly kategoria: string | null;
  readonly atzizkiak: readonly string[];
  readonly osagaiak: readonly string[];
  readonly anbiguoa: boolean;
}

/**
 * Lema-zerrenda kategoriekin (IZE, ADJ, ADI, ADB…). `elkartuak`: egiaztatutako elkartuak;
 * lehenetsia, paketeko `elkartu_egiaztatuak.json`. `aldaerak` (0.4.2): lema nagusia → aldaerak;
 * lehenetsia, paketeko `aldaerak.json`.
 */
export class Lexikoa {
  readonly metadatuak: Record<string, unknown>;
  readonly elkartuak: Record<string, ElkartuEgiaztatua>;
  readonly aldaerak: Record<string, Aldaera>;
  /** @internal */ readonly nagusia = new Map<string, string>();
  /** @internal */ readonly cache = new Map<string, Morfologia>();

  constructor(
    readonly lemak: Map<string, string[]>,
    metadatuak: Record<string, unknown> = {},
    elkartuak: Record<string, ElkartuEgiaztatua> | null = null,
    aldaerak: Record<string, Aldaera> | null = null,
  ) {
    this.metadatuak = metadatuak;
    // kopia sakona instantzia bakoitzeko: lexiko baten aldaketak ez dio besteei eragiten
    this.elkartuak = structuredClone(elkartuak ?? ELKARTUAK);
    this.aldaerak = structuredClone(aldaerak ?? ALDAERAK);
    for (const l of Object.keys(this.aldaerak).sort(alderatu))
      for (const v of this.aldaerak[l].aldaerak) this.nagusia.set(v, l);
  }

  /** Hitz anitzeko lemak eta zenbakidunak (MP3, 80/20) baztertzen dira, garbitu aurretik. */
  static sortu(
    sarrerak: Iterable<LexikoSarrera>,
    metadatuak: Record<string, unknown> = {},
    elkartuak: Record<string, ElkartuEgiaztatua> | null = null,
    aldaerak: Record<string, Aldaera> | null = null,
  ): Lexikoa {
    const lemak = new Map<string, Set<string>>();
    for (const s of sarrerak) {
      let lema: string;
      let kat: string | string[] | undefined;
      if (typeof s === "string") [lema, kat] = [s, []];
      else if (Array.isArray(s)) [lema, kat] = [s[0], s[1] ?? []];
      else [lema, kat] = [s.lema, s.kategoriak ?? []];
      const katak = typeof kat === "string" ? [kat] : kat;
      if (/\p{N}/u.test(lema)) continue; // garbitzeak zifrak kenduko lituzke: MP3 → mp
      const garbia = garbitu(lema);
      if (garbia.length !== 1) continue;
      let multzoa = lemak.get(garbia[0]);
      if (!multzoa) lemak.set(garbia[0], (multzoa = new Set()));
      for (const k of katak) multzoa.add(k);
    }
    return new Lexikoa(new Map([...lemak].map(([l, k]) => [l, [...k].sort(alderatu)])), metadatuak, elkartuak, aldaerak);
  }

  static irakurri(
    datuak: LexikoDatuak | string,
    elkartuak: Record<string, ElkartuEgiaztatua> | null = null,
    aldaerak: Record<string, Aldaera> | null = null,
  ): Lexikoa {
    const d: LexikoDatuak = typeof datuak === "string" ? JSON.parse(datuak) : datuak;
    return Lexikoa.sortu(d.sarrerak, d.metadatuak ?? {}, elkartuak, aldaerak);
  }

  /** Fitxategitik (Node bakarrik). */
  static async kargatu(
    bidea: string,
    elkartuak: Record<string, ElkartuEgiaztatua> | null = null,
    aldaerak: Record<string, Aldaera> | null = null,
  ): Promise<Lexikoa> {
    const modulua: string = "node:fs/promises";
    const fs = (await import(modulua)) as { readFile(bidea: string, kodeketa: string): Promise<string> };
    return Lexikoa.irakurri(await fs.readFile(bidea, "utf8"), elkartuak, aldaerak);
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
  if (Object.hasOwn(ELKARKETA, aurrea) && lexikoa.has(ELKARKETA[aurrea])) return true;
  if ([..."aeiou"].some((v) => lexikoa.has(aurrea + v))) return true; // bank-etxe (banku), land-etxe (landa)
  return erroak(aurrea).some((l) => l !== aurrea && lexikoa.aditza(l)); // hel-buru (heldu), konpon-bide
}

/**
 * Lema elkartua bada, haren osagaiak: egiaztatua bada, fitxategikoak (["jan", "etxe"]); bestela erregelaz,
 * [aurrea, osagaia] (osagai luzeena; atzizki eratorleak ez). Bestela [].
 */
export function osagaiak(lema: string, lexikoa: Lexikoa): string[] {
  return Object.hasOwn(lexikoa.elkartuak, lema) ? [...lexikoa.elkartuak[lema].osagaiak] : ondorioztatu(lema, lexikoa);
}

function ondorioztatu(lema: string, lexikoa: Lexikoa): string[] {
  if (OSAGAIA.atzizki_buruak.some((a) => lema.endsWith(a))) return []; // eratorria (mai-tasun), ez elkartua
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

/** `lema` = `oinarria` bera edo haren aditz-izena (abiatze → abiatu, egite → egin). */
function familiakoa(lema: string, oinarria: string): boolean {
  return lema === oinarria ||
    ADITZ_IZEN_BUKAERAK.some((b) => lema.endsWith(b) && erroak(lema.slice(0, -b.length)).includes(oinarria));
}

function aditzIzena(lema: string, lexikoa: Lexikoa): boolean {
  return ADITZ_IZEN_BUKAERAK.some((b) => lema.endsWith(b) && erroak(lema.slice(0, -b.length)).some((l) => lexikoa.aditza(l)));
}

function morfologiaSortu(hitza: string, analisiak: Analisia[]): Morfologia {
  for (const a of analisiak) {
    Object.freeze(a.kategoriak);
    Object.freeze(a.osagaiak);
    Object.freeze(a);
  }
  Object.freeze(analisiak);
  const lehena = analisiak[0];
  return Object.freeze({
    hitza, analisiak, ezaguna: analisiak.length > 0, lema: lehena ? lehena.lema : null,
    kategoria: lehena && lehena.kategoriak.length ? lehena.kategoriak[0] : null,
    atzizkiak: Object.freeze(lehena && lehena.atzizkia ? [lehena.atzizkia] : []),
    osagaiak: Object.freeze(lehena ? [...lehena.osagaiak] : []),
    anbiguoa: new Set(analisiak.map((a) => a.lema)).size > 1,
  });
}

/** (lema, afixua) mendeko forma jokatuetarako (0.4.2): bait-du, ba-lira, zuen-ak, zue-la (zuen).
 * Afixuak kenduta, oinarria zerrenda itxian egon behar da. */
function jokatuEratorriak(hitza: string): [string, string][] {
  const emaitza: [string, string][] = [];
  for (const [kendu, gehitu] of [["", ""] as [string, string], ...AFIXUAK.aurrizkiak]) {
    if (!hitza.startsWith(kendu)) continue;
    const gorputza = gehitu + hitza.slice(kendu.length);
    for (const atz of ["", ...AFIXUAK.atzizkiak]) {
      if ((!kendu && !atz) || !gorputza.endsWith(atz) || gorputza.length <= atz.length) continue;
      const oinarria = gorputza.slice(0, gorputza.length - atz.length);
      for (const o of [oinarria, oinarria + "n"])
        for (const lema of JOKATUAK.get(o) ?? []) emaitza.push([lema, kendu ? `${kendu}-${atz}` : atz]);
    }
  }
  return emaitza;
}

function analizatu(hitza: string, lexikoa: Lexikoa): Morfologia {
  const ikusiak = new Set<string>();
  const analisiak: Analisia[] = [];
  for (const lema of JOKATUAK.get(hitza) ?? []) {
    ikusiak.add(`${lema}\u0000`);
    const kat = lexikoa.kategoriak(lema);
    analisiak.push({ lema, kategoriak: kat.length ? [...kat] : ["ADI"], atzizkia: "", mota: "jokatua", osagaiak: [], elkarketa: "" });
  }
  for (const [hautagaia, atzizkia, mota] of hautagaiak(hitza)) {
    const lema = lexikoa.nagusia.get(hautagaia) ?? hautagaia; // aldaera → lema nagusia (0.4.2)
    const g = `${lema}\u0000${atzizkia}`;
    if (!lexikoa.has(lema) || ikusiak.has(g)) continue;
    if ((mota === "aditza" || mota === "partizipioa") && !lexikoa.aditza(lema)) continue;
    ikusiak.add(g);
    const osag = osagaiak(lema, lexikoa);
    const elkarketa = Object.hasOwn(lexikoa.elkartuak, lema) ? "egiaztatua" : osag.length ? "ondorioztatua" : "";
    analisiak.push({ lema, kategoriak: [...lexikoa.kategoriak(lema)], atzizkia, mota, osagaiak: osag, elkarketa });
  }
  for (const [lema, afixua] of jokatuEratorriak(hitza)) { // mendeko formak: lexikokoen ondoren
    const g = `${lema}\u0000${afixua}`;
    if (ikusiak.has(g) || analisiak.some((a) => a.lema === lema && a.mota === "jokatua")) continue;
    ikusiak.add(g);
    const kat = lexikoa.kategoriak(lema);
    analisiak.push({ lema, kategoriak: kat.length ? [...kat] : ["ADI"], atzizkia: afixua, mota: "jokatua", osagaiak: [], elkarketa: "" });
  }
  const gakoa = (a: Analisia) =>
    [a.mota === "jokatua" && !a.atzizkia ? 0 : a.mota === "jokatua" ? 2 : 1, Number((a.mota === "oina" || a.mota === "izena") && aditzIzena(a.lema, lexikoa)),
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

/**
 * Bi hitzen ahaidetasuna (0.4.1). Ahaidetasuna eta zigorra bereizita: osagai bat partekatzea eta errima pobrea
 * izatea erabaki desberdinak dira. Ikus Python-eko `Ahaidetasuna`-ren dokumentazioa.
 */
export interface Ahaidetasuna {
  erlazioa: string; // potoa | aldaera | elkartu_egiaztatua | lema_bera | elkartu_ondorioztatua | osagai_komuna | kointzidentzia | ez | zehaztugabea
  egoera: "egiaztatua" | "posiblea" | "ez" | "zehaztugabea";
  abisua: boolean;
  zigorra: boolean;
  lema: string | null;
  osagaiKomuna: string | null;
  atzizkiKomuna: string | null;
  arrazoia: string;
  analisiaA: Readonly<Analisia> | null;
  analisiaB: Readonly<Analisia> | null;
}

function barnean(a: string, b: string): boolean {
  if (!a || !b || a === b) return false;
  const [laburra, luzea] = a.length < b.length ? [a, b] : [b, a];
  return luzea.endsWith(laburra);
}

/** Analisi-bikoterik lehenetsiena (simetrikoa): indize-batura, txikiena, handiena, lema. */
function bikoteOnena(bikoteak: [number, number, string][]): [number, number, string] | null {
  let onena: [number, number, string] | null = null;
  const gakoa = (b: [number, number, string]) => [b[0] + b[1], Math.min(b[0], b[1]), Math.max(b[0], b[1])];
  for (const b of bikoteak) {
    if (!onena) { onena = b; continue; }
    const [x, y] = [gakoa(b), gakoa(onena)];
    const c = x[0] - y[0] || x[1] - y[1] || x[2] - y[2] || alderatu(b[2], onena[2]);
    if (c < 0) onena = b;
  }
  return onena;
}

/**
 * Bi hitzen (edo lerro-amaieren) ahaidetasun lexikoa, analisi guztiak kontuan hartuta. Simetrikoa.
 * Potoa errimak()-en irizpide berarekin (4.11): laguntzaile bera ("hitza da" / "bakoitza da") ez da potoa
 * aurreko hitzek errimatzen badute; orduan aurreko hitzen ahaidetasuna ematen da.
 */
export function ahaidetasuna(a: string, b: string, lexikoa: Lexikoa): Ahaidetasuna {
  const [oa, ob] = [oina(a), oina(b)];
  const [ha, hb] = [oa.hitza, ob.hitza];
  const ezer = (erlazioa: string, egoera: Ahaidetasuna["egoera"], abisua: boolean, zigorra: boolean, lema: string | null,
    arrazoia: string, x: Readonly<Analisia> | null, y: Readonly<Analisia> | null): Ahaidetasuna => ({
    erlazioa, egoera, abisua, zigorra, lema, osagaiKomuna: null, atzizkiKomuna: null, arrazoia, analisiaA: x, analisiaB: y,
  });
  if (!ha || !hb) return ezer("zehaztugabea", "zehaztugabea", false, false, null, "hitzik_ez", null, null);
  if (ha === hb && !potoa(oa, ob)) {
    const r = ahaidetasuna(oa.aurrekoa ?? "", ob.aurrekoa ?? "", lexikoa);
    return { ...r, arrazoia: `laguntzailea:${ha}:${r.arrazoia}` };
  }
  const [A, B] = [morfologiaHitza(ha, lexikoa).analisiak, morfologiaHitza(hb, lexikoa).analisiak];
  if (ha === hb) return ezer("potoa", "egiaztatua", true, true, A.length ? A[0].lema : null, "forma_berdina", A[0] ?? null, B[0] ?? null);
  if (!A.length || !B.length) return ezer("zehaztugabea", "zehaztugabea", false, false, null, "analisirik_ez", A[0] ?? null, B[0] ?? null);

  const emaitza = (erlazioa: string, egoera: Ahaidetasuna["egoera"], abisua: boolean, zigorra: boolean,
    lema: string | null, osagaia: string | null, arrazoia: string, i: number, j: number): Ahaidetasuna => {
    const [x, y] = [A[i], B[j]];
    return {
      erlazioa, egoera, abisua, zigorra, lema, osagaiKomuna: osagaia,
      atzizkiKomuna: x.atzizkia && x.atzizkia === y.atzizkia ? x.atzizkia : null, arrazoia, analisiaA: x, analisiaB: y,
    };
  };

  // 1. Elkartu egiaztatua: baten lema fitxategian, eta bestearen lema haren `errepikatua`
  const elk = lexikoa.elkartuak;
  let bik: [number, number, string][] = [];
  // (justifikatzen duen lema: bere `errepikatua` bestearen lema dena; biak badira, txikiena → simetrikoa)
  A.forEach((x, i) => B.forEach((y, j) => {
    const just = ([[x.lema, y.lema], [y.lema, x.lema]] as [string, string][])
      .filter(([l, besta]) => Object.hasOwn(elk, l) && elk[l].errepikatua === besta).map(([l]) => l).sort(alderatu);
    if (just.length) bik.push([i, j, just[0]]);
  }));
  let o = bikoteOnena(bik);
  if (o) {
    const [i, j, lema] = o;
    const lehena = i === 0 && j === 0; // bigarren mailako analisiek ez dute inoiz zigortzen
    return emaitza("elkartu_egiaztatua", lehena ? "egiaztatua" : "posiblea", lehena, lehena,
      elk[lema].errepikatua, elk[lema].errepikatua, `elkartu_egiaztatuak:${lema}`, i, j);
  }

  // 2. Lema bera, edozein analisitan; egiaztatua bi hitzek lema bakarra badute edo (0.4.2) lema hori
  // bien lehen analisia bada eta beste hautagaiak haren aditz-izenak badira bakarrik
  bik = [];
  A.forEach((x, i) => B.forEach((y, j) => { if (x.lema === y.lema) bik.push([i, j, x.lema]); }));
  o = bikoteOnena(bik);
  if (o) {
    const [i, j, lema] = o;
    // aldaera (0.4.2): lema bera aldaera baten bidez eta atzizki bera (jokurik / jokorik): ia potoa
    const aldaerak = Object.hasOwn(lexikoa.aldaerak, lema) ? lexikoa.aldaerak[lema].aldaerak : [];
    if (A[i].atzizkia === B[j].atzizkia && A[i].mota === B[j].mota &&
      [ha, hb].some((h) => aldaerak.some((v) => h.startsWith(v)))) {
      const lehena = i === 0 && j === 0;
      return emaitza("aldaera", lehena ? "egiaztatua" : "posiblea", lehena, lehena, lema, null, `aldaera:${lema}`, i, j);
    }
    const bakarra = new Set(A.map((x) => x.lema)).size === 1 && new Set(B.map((y) => y.lema)).size === 1;
    const lehena = i === 0 && j === 0 && [...A, ...B].every((z) => familiakoa(z.lema, lema));
    const arrazoia = bakarra ? "lema_bakarra" : lehena ? "lehen_analisiak" : "lema_hautagaietan";
    return emaitza("lema_bera", bakarra || lehena ? "egiaztatua" : "posiblea", bakarra || lehena, false, lema, null,
      arrazoia, i, j);
  }

  // 3. Erregelaz ondorioztatutako elkartuak (lehen analisiak): informazioa, zigorrik ez; osagai nagusi
  // gardenekin (0.4.2: leku, toki, ontzi…) egiaztatutzat: abisua eta zigorra
  const [x, y] = [A[0], B[0]];
  const azkena = (z: readonly string[]) => z[z.length - 1];
  for (const [luzea, laburra] of [[y, x], [x, y]])
    if (luzea.osagaiak.length && laburra.lema === azkena(luzea.osagaiak)) {
      if (GARDENAK.has(laburra.lema))
        return emaitza("elkartu_egiaztatua", "egiaztatua", true, true, laburra.lema, laburra.lema,
          `osagai_gardena:${laburra.lema}`, 0, 0);
      return emaitza("elkartu_ondorioztatua", "posiblea", false, false, laburra.lema, laburra.lema, "elkartu_erregela", 0, 0);
    }
  if (x.osagaiak.length && y.osagaiak.length && azkena(x.osagaiak) === azkena(y.osagaiak))
    return emaitza("osagai_komuna", "posiblea", false, false, null, azkena(x.osagaiak), "osagai_komuna", 0, 0);
  if (barnean(ha, hb)) return emaitza("kointzidentzia", "ez", false, false, null, null, "kointzidentzia_grafikoa", 0, 0);
  return emaitza("ez", "ez", false, false, null, null, "erlaziorik_ez", 0, 0);
}
