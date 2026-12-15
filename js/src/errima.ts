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
import { garbitu } from "./silabak.js";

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
function potoa(a: Oina, b: Oina): boolean {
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

/** Puntu-amaierako lerroek elkarrekin errimatzen duten eta potorik dagoen egiaztatu. */
export function errimak(lerroak: string[]): ErrimaEmaitza {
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
  return { oinak, ondo: okerrak.length === 0 && gatazkak.length === 0, gakoa, okerrak, potoak, gatazkak };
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
