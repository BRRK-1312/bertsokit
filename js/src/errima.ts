/**
 * Oinak eta errimak (Python-eko `bertsokit.errima`-ren bertsio berdina).
 *
 * Gutxieneko arauak (epaitzeko irizpideak, 4.2):
 * - Azken silabako kontsonanteak hoskide eta bokala bera: lege / hobe / pare / daude.
 * - Azken silabako bokala "a" bada, azken aurrekoaren bokalak ere errimatu behar du:
 *   gogoa / aroa / hegoa. "a" + kontsonantea ("k" salbu): "a" nahikoa (maiatz / latz).
 * - BDBn ikusia: silaba itxia edo diptongoa bada, erasoak ez du axola (lehen / hemen);
 *   azken-aurreko diptongoak bere edozein bokalekin (hitza / bakoitza); ta/ba itsatsita.
 * Laguntzaile monosilaboek errimatzen dute, baina errepikatuz gero poto dira aurreko
 * hitzek errimatzen ez badute (4.11).
 */
import { ARAUAK } from "./arauak.js";
import { ahaidetasuna, type Lexikoa, oinarriaBadago } from "./morfologia.js";
import { garbitu, silabak as neurtu } from "./silabak.js";

const E = ARAUAK.errima;
const DIGRAFOAK = new Set<string>(E.digrafoak);
const ERASO_BIKOITZAK = new Set<string>(E.eraso_bikoitzak);
const DIPTONGOAK = new Set<string>(ARAUAK.diptongoak);
const LAGUNTZAILEAK = new Set<string>(E.laguntzaile_monosilaboak);
const KLITIKOAK = new Set<string>(E.klitikoak);

function familiak(sailak: Record<string, unknown>): Map<string, string> {
  const m = new Map<string, string>();
  for (const [saila, kideak] of Object.entries(sailak)) {
    if (saila.startsWith("_")) continue;
    for (const k of kideak as string[]) m.set(k, saila);
  }
  return m;
}
const SAILA = familiak(E.kontsonante_sailak);
const HERTSIA = familiak(E.familia_hertsiak);

/** Azken-aurreko gunearen bokalak (Python-en frozenset): bokal bat partekatzea nahikoa errimarako. */
export class BokalMultzoa {
  constructor(public bokalak: ReadonlySet<string>) {}
}

export type Gakoa = readonly unknown[]; // gako bateragarriak = errimatzen dute

export interface Oina {
  lerroa: string;
  hitza: string; // lerroaren azken hitza (errima hemendik)
  aurrekoa: string | null; // oina laguntzaile monosilaboa bada, aurreko hitza (potoa epaitzeko)
  gakoa: Gakoa;
}

export interface ErrimaEmaitza {
  oinak: Oina[];
  ondo: boolean;
  gakoa: Gakoa | null; // erreferentziako gakoa
  okerrak: number[]; // erreferentziarekin errimatzen ez duten oinen indizeak
  potoak: [number, number][]; // oin bera duten lerro-bikoteak (poto posibleak)
  gatazkak: [number, number][]; // erreferentziarekin bai, baina elkarrekin errimatzen ez duten bikoteak
  // Kalitate-abisua (0.3.1; ez du `ondo` aldatzen):
  atzizkiErrepikapenak: [string, number[]][]; // ["tzera", [0, 2, 3]]
}

export interface AberastasunDoitua {
  aberastasuna: number; // fonetikoa (aberastasuna())
  aberastasunDoitua: number;
  barneErrepikapena: boolean;
  atzizkiKomuna: string | null; // bi hitzek partekatzen duten zerrendako atzizkirik luzeena
  potoa: boolean;
  faktorea: number; // doitua / fonetikoa (1 doikuntzarik gabe; 0 potoa)
}

/** @internal */
export function unitateak(hitza: string): string[] {
  const u: string[] = [];
  for (let i = 0; i < hitza.length; ) {
    const bi = hitza.slice(i, i + 2);
    if (DIGRAFOAK.has(bi)) {
      u.push(bi);
      i += 2;
    } else {
      u.push(hitza[i]);
      i += 1;
    }
  }
  return u;
}

/** @internal (erasoa, gunea, koda, azken-aurreko gunea) azken silabarentzat. */
export function silabakAmaieratik(hitza: string): [string[], string, string[], string | null] {
  const u = unitateak(hitza.replaceAll("h", "")); // h isila: nahi = "nai", lehen = "leen"
  const guneak: [number, number][] = []; // [hasiera, bukaera+1) unitateetan
  u.forEach((x, i) => {
    if (!"aeiou".includes(x)) return;
    const azkena = guneak[guneak.length - 1];
    if (azkena && azkena[1] === i && azkena[1] - azkena[0] === 1 && DIPTONGOAK.has(u[i - 1] + x)) {
      azkena[1] = i + 1;
    } else {
      guneak.push([i, i + 1]);
    }
  });
  if (!guneak.length) return [[], "", u, null];
  const [h, b] = guneak[guneak.length - 1];
  const gunea = u.slice(h, b).join("");
  const koda = u.slice(b);
  const aurrekoa = guneak.length > 1 ? guneak[guneak.length - 2] : null;
  const tartea = u.slice(aurrekoa ? aurrekoa[1] : 0, h);
  let erasoa =
    tartea.length >= 2 && ERASO_BIKOITZAK.has(tartea[tartea.length - 2] + tartea[tartea.length - 1])
      ? tartea.slice(-2)
      : tartea.slice(-1);
  erasoa = erasoa.filter((x) => x !== "h");
  const aurrekoGunea = aurrekoa ? u.slice(aurrekoa[0], aurrekoa[1]).join("") : null;
  return [erasoa, gunea, koda, aurrekoGunea];
}

const saila = (u: string[]) => u.map((x) => SAILA.get(x) ?? x);

function hitzarenGakoa(hitza: string): Gakoa {
  const [erasoa, gunea, koda, aurrekoGunea] = silabakAmaieratik(hitza);
  if (!gunea) return []; // bokalik gabe ez dago errimarik
  if (gunea === "a" && (koda.length === 0 || (koda.length === 1 && koda[0] === "k"))) {
    // gogoa / aroa / hegoa (4.2); azken-aurreko diptongoak bere edozein bokalekin: hitza / bakoitza
    const aurrekoa = aurrekoGunea ? new BokalMultzoa(new Set(aurrekoGunea)) : null;
    return [aurrekoa, saila(erasoa), gunea, saila(koda)];
  }
  if (koda.length || gunea.length > 1) {
    // Silaba itxia edo diptongoa: erasoak ez du axola (maiatz / latz; lehen / hemen; hamalau / hau)
    return [gunea, saila(koda)];
  }
  return [saila(erasoa), gunea, saila(koda)]; // lege / hobe / pare / daude
}

/** Berdintasun zehatza (Python-eko ==). */
function berdinak(a: unknown, b: unknown): boolean {
  if (a instanceof BokalMultzoa && b instanceof BokalMultzoa) {
    return a.bokalak.size === b.bokalak.size && [...a.bokalak].every((x) => b.bokalak.has(x));
  }
  if (Array.isArray(a) && Array.isArray(b)) return a.length === b.length && a.every((x, i) => berdinak(x, b[i]));
  return a === b;
}

/** @internal Gakoak alderatu; bokal-multzoek bokal bat partekatzea nahikoa dute. */
export function batDatoz(a: Gakoa, b: Gakoa): boolean {
  if (!a.length || !b.length || a.length !== b.length) return false; // bokalik gabeko oinak ("…", "123")
  return a.every((x, i) => {
    const y = b[i];
    if (x instanceof BokalMultzoa && y instanceof BokalMultzoa) return [...x.bokalak].some((v) => y.bokalak.has(v));
    return berdinak(x, y);
  });
}

/** Lerro baten oina eta haren errima-gakoa. */
export function oina(lerroa: string): Oina {
  const hitzak = garbitu(lerroa);
  const n = hitzak.length;
  if (!n) return { lerroa, hitza: "", aurrekoa: null, gakoa: [] };
  if (KLITIKOAK.has(hitzak[n - 1]) && n > 1) {
    // "jo ta" → "jota" (jota / jo ta)
    const hitza = hitzak[n - 2] + hitzak[n - 1];
    return { lerroa, hitza, aurrekoa: null, gakoa: hitzarenGakoa(hitza) };
  }
  const aurrekoa = LAGUNTZAILEAK.has(hitzak[n - 1]) && n > 1 ? hitzak[n - 2] : null;
  return { lerroa, hitza: hitzak[n - 1], aurrekoa, gakoa: hitzarenGakoa(hitzak[n - 1]) };
}

/** Oin bera; laguntzaile monosilaboa bada, aurreko hitzek errimatzen ez badute bakarrik (4.11). */
/** @internal Potoa (4.11): oin bera; laguntzaile monosilaboa bada, aurreko hitzek errimatzen ez badute bakarrik. */
export function potoa(a: Oina, b: Oina): boolean {
  if (!a.hitza || a.hitza !== b.hitza) return false;
  if (a.aurrekoa && b.aurrekoa) {
    if (a.aurrekoa === b.aurrekoa) return true; // "hartu du" / "hartu du": errepikapen osoa
    return !batDatoz(hitzarenGakoa(a.aurrekoa), hitzarenGakoa(b.aurrekoa));
  }
  return true;
}

export function errimatzenDute(a: string, b: string): boolean {
  return batDatoz(oina(a).gakoa, oina(b).gakoa);
}

/**
 * Puntu-amaierako lerroek elkarrekin errimatzen duten eta potorik dagoen egiaztatu.
 * `lexikoa` (aukerakoa, 0.4.0): atzizki-errepikapena morfologikoki egiaztatzeko.
 */
export function errimak(lerroak: string[], lexikoa: Lexikoa | null = null): ErrimaEmaitza {
  const oinak = lerroak.map(oina);
  // Erreferentzia: beste oin gehienekin errimatzen duena (lehena, berdinketan)
  let aingura: Oina | null = null;
  let onena = -1;
  for (const o of oinak) {
    const n = oinak.filter((x) => batDatoz(o.gakoa, x.gakoa)).length;
    if (n > onena) {
      aingura = o;
      onena = n;
    }
  }
  const gakoa = aingura ? aingura.gakoa : null;
  const okerrak = oinak.flatMap((o, i) => (gakoa && batDatoz(o.gakoa, gakoa) ? [] : [i]));
  const potoak: [number, number][] = [];
  for (let i = 0; i < oinak.length; i++)
    for (let j = i + 1; j < oinak.length; j++) if (potoa(oinak[i], oinak[j])) potoak.push([i, j]);
  const gatazkak: [number, number][] = [];
  for (let i = 0; i < oinak.length; i++)
    for (let j = i + 1; j < oinak.length; j++)
      if (!okerrak.includes(i) && !okerrak.includes(j) && !batDatoz(oinak[i].gakoa, oinak[j].gakoa))
        gatazkak.push([i, j]);
  return {
    oinak, ondo: okerrak.length === 0 && gatazkak.length === 0, gakoa, okerrak, potoak, gatazkak,
    atzizkiErrepikapenak: atzizkiTaldeak(oinak.map((o) => o.hitza), lexikoa),
  };
}

/**
 * Bi lerro-amaieren errimaren aberastasuna (EKE eta ahozkoliteratura.eus). 0 ez badute errimatzen.
 * Amaieratik atzera, hots bakoitzeko: berdina 1; familia hertsi berekoa 0.5; BDBko familia
 * zabalduan bakarrik (s~ts, r~rr, l~ll) 0.25. hila / bila → 3; lege / hobe → 1.5.
 */
export function aberastasuna(a: string, b: string): number {
  const oa = oina(a);
  const ob = oina(b);
  if (!oa.hitza || !ob.hitza || !batDatoz(oa.gakoa, ob.gakoa)) return 0;
  const ua = unitateak(oa.hitza.replaceAll("h", "")).reverse();
  const ub = unitateak(ob.hitza.replaceAll("h", "")).reverse();
  let puntuak = 0;
  for (let i = 0; i < Math.min(ua.length, ub.length); i++) {
    const [x, y] = [ua[i], ub[i]];
    if (x === y) puntuak += 1;
    else if ("aeiou".includes(x) || "aeiou".includes(y)) break;
    else if ((HERTSIA.get(x) ?? x) === (HERTSIA.get(y) ?? y)) puntuak += 0.5;
    else if ((SAILA.get(x) ?? x) === (SAILA.get(y) ?? y)) puntuak += 0.25;
    else break;
  }
  return puntuak;
}

// --- Errimaren kalitatea (0.3.1): barne-errepikapena eta atzizki-errepikapena -------------------
// Irizpideak 4.3: atzizkiak eta hitz-elkarketa errima-baliabide onartuak dira; beraz hauek ez dira
// akatsak, aberastasunaren doikuntza eta abisuak baizik. Faktoreak arauak.json-en ("errima_kalitatea").
const K = ARAUAK.errima_kalitatea;
const BARNE = K.barne_errepikapena;
const ATZIZKIAK = [...(K.atzizki_errepikapena.atzizkiak as string[])].sort((a, b) =>
  b.length - a.length || (a < b ? -1 : a > b ? 1 : 0));
const ATZ_FAKTOREAK = K.atzizki_errepikapena.faktoreak as number[];
const AE = K.atzizki_errepikapena as unknown as { eratorleak?: string[]; eratorle_oinarri_min?: number; lexikoarekin_bakarrik?: string[] };
const ERATORLEAK = new Set(AE.eratorleak ?? []);
const ERATORLE_MIN = AE.eratorle_oinarri_min ?? 3;
const LEXIKOAREKIN = new Set(AE.lexikoarekin_bakarrik ?? []);

const naturalakCache = new Map<string, number>();
function naturalak(hitza: string): number {
  let n = naturalakCache.get(hitza);
  if (n === undefined) naturalakCache.set(hitza, (n = neurtu(hitza).naturala));
  return n;
}

function barneErrepikapena(a: string, b: string): boolean {
  if (!a || !b || a === b) return false;
  const [laburra, luzea] = a.length < b.length ? [a, b] : [b, a];
  return luzea.endsWith(laburra) && [...laburra].length >= BARNE.letra_min && naturalak(laburra) >= BARNE.silaba_min;
}

const atzizkiCache = new Map<string, string[]>();
/** @internal Hitzak (erroa hutsik utzi gabe) amaieran dituen zerrendako atzizkiak, luzeenetik. */
export function atzizkiak(hitza: string): string[] {
  let r = atzizkiCache.get(hitza);
  if (!r) atzizkiCache.set(hitza, (r = ATZIZKIAK.filter((a) => hitza.length > a.length && hitza.endsWith(a))));
  return r;
}

/** Zerrendako atzizkiak; lexikoarekin, oinarria lexikoan dagoenean bakarrik (hartzera bai, atzera ez).
 * Eratorleak (0.4.2): oinarria lexikoan egon gabe ere, oinarria ≥ 3 letra bada (xarman-garri);
 * lexikorik gabe, 0.4.2ko atzizkiak ez (nintzen / sentitzen ez da -tzen). */
function atzizkiakLex(hitza: string, lexikoa: Lexikoa | null): string[] {
  if (lexikoa === null) return atzizkiak(hitza).filter((a) => !LEXIKOAREKIN.has(a));
  return atzizkiak(hitza).filter((a) => oinarriaBadago(hitza, a, lexikoa) ||
    (ERATORLEAK.has(a) && hitza.length - a.length >= ERATORLE_MIN));
}

/** @internal */
export function atzizkiKomuna(a: string, b: string, lexikoa: Lexikoa | null = null): string | null {
  const bb = new Set(atzizkiakLex(b, lexikoa));
  return atzizkiakLex(a, lexikoa).find((x) => bb.has(x)) ?? null;
}

/** @internal Atzizki bera duten oinak multzoan. */
export function atzizkiKopurua(hitzak: string[], atzizkia: string | null, lexikoa: Lexikoa | null = null): number {
  return atzizkia ? hitzak.filter((h) => atzizkiakLex(h, lexikoa).includes(atzizkia)).length : 0;
}

// Goi-muga (bilaketarako): atzizki komuna duen bikote bat multzo batean ≥ 2 oinetan dago beti
const ATZ_FAKTORE_MAX = Math.max(...(ATZ_FAKTOREAK.length > 2 ? ATZ_FAKTOREAK.slice(2) : ATZ_FAKTOREAK.slice(-1)));

/**
 * @internal a, b: oin-hitzak (garbituak); balioa: fonetikoa; kopurua: atzizki komuna duten oinak (bikotean 2).
 * null: goi-muga, edozein multzotan (bilaketa mugatzeko). barnea=false: barne-errepikapena ez da aplikatzen
 * (ebaluatu(): analisi morfologikoa arte).
 */
export function doitu(
  a: string, b: string, balioa: number, kopurua: number | null, barnea = true, lexikoa: Lexikoa | null = null,
  potoaDa: boolean | null = null, aurrekoak: [string | null, string | null] | null = null,
): AberastasunDoitua {
  // hitz soilak: forma bera = potoa. Lerroekin, deitzaileak potoa() (4.11) ematen du
  if (potoaDa ?? (Boolean(a) && a === b))
    return { aberastasuna: balioa, aberastasunDoitua: 0, barneErrepikapena: false, atzizkiKomuna: null, potoa: true, faktorea: 0 };
  // lexikoarekin: ahaidetasuna().zigorra (elkartu egiaztatuak bakarrik, 0.4.1); laguntzaile bera ez da barne-errepikapena
  // aurrekoak (0.4.1): laguntzaile bera poto gabe → barne-errepikapena aurreko hitzetan (etxea da / jatetxea da)
  const [ba, bb] = a === b && aurrekoak && aurrekoak[0] && aurrekoak[1] ? [aurrekoak[0], aurrekoak[1]] : [a, b];
  const barne = !barnea || ba === bb ? false : lexikoa !== null ? ahaidetasuna(ba, bb, lexikoa).zigorra : barneErrepikapena(ba, bb);
  const atzizkia = atzizkiKomuna(a, b, lexikoa);
  let doitua = balioa;
  if (balioa > 0 && barne) doitua = balioa * BARNE.faktorea;
  else if (balioa > 0 && atzizkia) {
    const luzera = unitateak(atzizkia).length;
    const faktorea = kopurua === null ? ATZ_FAKTORE_MAX : ATZ_FAKTOREAK[Math.min(kopurua, ATZ_FAKTOREAK.length - 1)];
    doitua = balioa - luzera + luzera * faktorea;
  }
  return {
    aberastasuna: balioa, aberastasunDoitua: doitua, barneErrepikapena: barne, atzizkiKomuna: atzizkia,
    potoa: false, faktorea: balioa > 0 ? doitua / balioa : 1,
  };
}

/**
 * Aberastasuna, barne-errepikapena eta atzizki-errepikapena kontuan hartuta (esperimentala).
 * `aberastasuna()` fonetikoa aldatu gabe. Barne-errepikapena (etxea / jatetxea): guztia × 0,6.
 * Atzizki komuna (-tzera, -arentzat…): atzizkiaren zatia bakarrik × faktorea (bikotean 0,85). Potoa: 0.
 * `lexikoa` (0.4.0): barne-errepikapena morfologikoki (etxea / jatetxea bai; antza / konfiantza ez).
 */
export function aberastasunDoitua(a: string, b: string, lexikoa: Lexikoa | null = null): AberastasunDoitua {
  const [oa, ob] = [oina(a), oina(b)];
  return doitu(oa.hitza, ob.hitza, aberastasuna(a, b), 2, true, lexikoa, potoa(oa, ob), [oa.aurrekoa ?? null, ob.aurrekoa ?? null]);
}

/** Atzizki bera duten oinak (≥2), atzizki luzeenetik; multzo bera behin bakarrik. */
function atzizkiTaldeak(hitzak: string[], lexikoa: Lexikoa | null): [string, number[]][] {
  const taldeak: [string, number[]][] = [];
  const ikusiak = new Set<string>();
  for (const a of ATZIZKIAK) {
    const kideak = hitzak.flatMap((h, i) => (atzizkiakLex(h, lexikoa).includes(a) ? [i] : []));
    const g = kideak.join(",");
    if (kideak.length >= 2 && !ikusiak.has(g)) {
      taldeak.push([a, kideak]);
      ikusiak.add(g);
    }
  }
  return taldeak;
}
