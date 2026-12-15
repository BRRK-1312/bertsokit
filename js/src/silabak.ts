/**
 * Bertso-lerroen silabak zenbatu (Python-eko `bertsokit.silabak`-en bertsio berdina).
 *
 * Arauak (Bertsozaleren epaitzeko irizpideak, 3. atala):
 * - Hitz barruan diptongoa ez da hausten (3.10, "ga-ur"); BDBn agertzen denez
 *   (ba-i-na), lizentzia garestia da (diptongo_haustea). `zorrotza: true`: debekatua.
 * - Hiatoa ahozko lizentzia gisa labur daiteke, kostu batekin (2.1 eta 3.10):
 *   goranzko diptongoak, ea/oa → ia/ua, bokal berdinak (lehen → len).
 * - Hitzen artean sinalefa lizentzia da, "bere neurrian" (3.6): kostua du.
 * - 'h' isila edo aspiratua izan daiteke (3.5); aspiratua bada, sinalefa eragozten du.
 */
import { ARAUAK } from "./arauak.js";

const BOKALAK = new Set(ARAUAK.bokalak);
const DIPTONGOAK = new Set<string>(ARAUAK.diptongoak);
const GORANZKOAK = new Set<string>(ARAUAK.goranzko_diptongoak);
const IGOERAK = new Set<string>(ARAUAK.ahozko_igoerak);
const KOSTUAK = ARAUAK.kostuak as unknown as Record<string, number>;
// Lizentzia bakoitzaren naturaltasun-zigorra, pilaketa barne (berdinketak hausteko)
const ZIGORRA: Record<string, number> = Object.fromEntries(
  Object.entries(ARAUAK.ebaluazioa.lizentzia_zigorrak as Record<string, number>).map(([mota, z]) => [
    mota,
    z + ARAUAK.ebaluazioa.pilaketa_zigorra,
  ]),
);

export type LoturaMota = "sinalefa" | "goranzko_diptongoa" | "ahozko_igoera" | "bokal_berdinak" | "diptongoa";

/** Bi bokalen arteko gune bat, non bertsolariak silabak batu edo bereizi ditzakeen. */
export interface Lotura {
  mota: LoturaMota;
  kostua: number; // batzeko kostua
  etiketa: string; // adib. "zure‿etxea", "jainko‿a"
  banatzeKostua: number; // bereizteko kostua (diptongoa: diptongo_haustea)
}

export interface Aukera {
  silabak: number;
  kostua: number;
  batuak: Lotura[]; // erabilitako batze-lizentziak
  hautsiak: Lotura[]; // hautsitako diptongoak
}

export interface SilabakAukerak {
  h?: "isila" | "aspiratua";
  zorrotza?: boolean;
}

export class Neurketa {
  constructor(
    public testua: string,
    public loturak: Lotura[],
    public aukerak: Map<number, Aukera>, // silaba-kopurua → aukerarik merkeena
    public oharrak: string[] = [],
  ) {}

  /** Aukerarik merkeena (berdinketan, silaba gehien dituena): lizentziarik gabekoa. */
  get naturala(): number {
    let onena: Aukera | undefined;
    for (const a of this.aukerak.values()) {
      if (!onena || a.kostua < onena.kostua || (a.kostua === onena.kostua && a.silabak > onena.silabak)) onena = a;
    }
    return onena!.silabak;
  }

  get gutxienez(): number {
    return Math.min(...this.aukerak.keys());
  }

  get gehienez(): number {
    return Math.max(...this.aukerak.keys());
  }

  /** Helburuko silaba-kopurura iristeko modurik merkeena, edo null. */
  lortu(helburua: number): Aukera | null {
    return this.aukerak.get(helburua) ?? null;
  }
}

/** @internal Unicode-ko edozein zenbaki-karaktere (N kategoria): 2, ２, ٢, ², ½… */
export function zifrakDitu(testua: string): boolean {
  return /\p{N}/u.test(testua);
}

/**
 * @internal Lerroa letra bati itsatsitako marratxoz amaitzen da (azkeneko puntuazioa eta zuriuneak kenduta)?
 * Marratxoak: Pd kategoria osoa (-, ‐, ‑, –, —…) eta marratxo biguna (U+00AD). "hartu —" ez da puskatua.
 */
export function puskatuta(testua: string): boolean {
  const k = Array.from(testua.normalize("NFC"));
  while (k.length && (/\s/u.test(k[k.length - 1]) || (/\p{P}/u.test(k[k.length - 1]) && !/\p{Pd}/u.test(k[k.length - 1]))))
    k.pop();
  return k.length >= 2 && (/\p{Pd}/u.test(k[k.length - 1]) || k[k.length - 1] === "\u00ad") && /\p{L}/u.test(k[k.length - 2]);
}

/** @internal Hitzak: minuskulaz, azentu-markarik gabe (ñ gordeta), letrak bakarrik. */
export function garbitu(testua: string): string[] {
  const t = testua.normalize("NFC").toLowerCase().replaceAll("ñ", "\0").normalize("NFD").replace(/\p{M}/gu, "").replaceAll("\0", "ñ");
  return t.match(/[a-zñ]+/g) ?? []; // ñ kontsonante propioa da (andereño, Iñaki)
}

function hiatoMota(bikotea: string): LoturaMota | null {
  if (bikotea[0] === bikotea[1]) return "bokal_berdinak";
  if (GORANZKOAK.has(bikotea)) return "goranzko_diptongoa";
  if (IGOERAK.has(bikotea)) return "ahozko_igoera";
  return null;
}

function lotura(mota: LoturaMota, kostua: number, etiketa: string, banatzeKostua = 0): Lotura {
  return { mota, kostua, etiketa, banatzeKostua };
}

/**
 * Bertso-lerro baten silabak neurtu: kontaketa naturala, lortu daitezkeen kopuruak
 * eta bakoitzerako behar diren lizentziak.
 */
export function silabak(lerroa: string, { h = "isila", zorrotza = false }: SilabakAukerak = {}): Neurketa {
  if (h !== "isila" && h !== "aspiratua") throw new Error("h: 'isila' edo 'aspiratua'");
  const hitzak = garbitu(lerroa);
  const oharrak = zifrakDitu(lerroa) ? ["zenbakiak: letraz idatzi neurtzeko"] : [];

  let oinarria = 0; // silaba finkoak
  const loturak: Lotura[] = [];
  hitzak.forEach((hitza, i) => {
    // Hitz barruko bokal-segidak ('h' isilak ez ditu bereizten)
    for (const m of hitza.matchAll(/[aeiou](?:h?[aeiou])*/g)) {
      const segida = m[0];
      oinarria += 1;
      for (let j = 1; j < segida.length; j++) {
        if (segida[j] === "h") continue;
        const hTartean = segida[j - 1] === "h";
        const bikotea = hTartean ? segida[j - 2] + segida[j] : segida[j - 1] + segida[j];
        const hEten = hTartean && h === "aspiratua"; // h isila: nahi = "nai" (3.5)
        const posizioa = m.index! + j;
        const etiketa = hitza.slice(0, posizioa) + "‿" + hitza.slice(posizioa);
        if (DIPTONGOAK.has(bikotea) && !hEten) {
          if (zorrotza) continue; // diptongoa: beti silaba bat (3.10)
          oinarria += 1; // diptongoa: silaba bat, edo hautsi kostu handiz
          loturak.push(lotura("diptongoa", 0, etiketa, KOSTUAK.diptongo_haustea));
          continue;
        }
        oinarria += 1; // hiatoa: bi silaba, edo laburtu lizentziaz
        const mota = hiatoMota(bikotea);
        if (mota && !zorrotza && !hEten) loturak.push(lotura(mota, KOSTUAK[mota], etiketa));
      }
    }
    // Hitzen arteko sinalefa
    if (i + 1 < hitzak.length) {
      const hurrengoa = hitzak[i + 1];
      const hasiera = h === "isila" && hurrengoa[0] === "h" ? hurrengoa.slice(1) : hurrengoa;
      if (BOKALAK.has(hitza[hitza.length - 1]) && hasiera && BOKALAK.has(hasiera[0])) {
        loturak.push(lotura("sinalefa", KOSTUAK.sinalefa, `${hitza}‿${hurrengoa}`));
      }
    }
  });

  // Batze-kopuru bakoitzerako aukerarik onena: lotura bakoitza batu ala bereizi.
  // Irizpideak: (1) kostu metriko txikiena, (2) naturaltasun-zigor txikiena (ebaluazioaren pisuak;
  // lizentzia bakoitzak bere zigorra + pilaketa-zigorra, gehigarria), (3) lizentzia gutxien,
  // (4) ordena determinista (lehenengoa).
  type Egoera = [kostua: number, zigorra: number, kop: number, batuak: Lotura[], hautsiak: Lotura[]];
  const hobea = (a: Egoera, b: Egoera) =>
    a[0] !== b[0] ? a[0] < b[0] : a[1] !== b[1] ? a[1] < b[1] : a[2] < b[2];
  let onenak = new Map<number, Egoera>([[0, [0, 0, 0, [], []]]]);
  for (const l of loturak) {
    const berriak = new Map<number, Egoera>();
    for (const [batuak, [kostua, zigorra, kop, zein, hautsiak]] of onenak) {
      let batu: Egoera, bereizi: Egoera;
      if (l.mota === "diptongoa") {
        batu = [kostua + l.kostua, zigorra, kop, zein, hautsiak];
        bereizi = [kostua + l.banatzeKostua, zigorra + ZIGORRA.diptongo_haustea, kop + 1, zein, [...hautsiak, l]];
      } else {
        batu = [kostua + l.kostua, zigorra + ZIGORRA[l.mota], kop + 1, [...zein, l], hautsiak];
        bereizi = [kostua + l.banatzeKostua, zigorra, kop, zein, hautsiak];
      }
      for (const [n, hautagaia] of [[batuak + 1, batu], [batuak, bereizi]] as [number, Egoera][]) {
        const oraingoa = berriak.get(n);
        if (!oraingoa || hobea(hautagaia, oraingoa)) berriak.set(n, hautagaia);
      }
    }
    onenak = berriak;
  }

  const aukerak = new Map<number, Aukera>();
  for (const [n, [kostua, , , batuak, hautsiak]] of onenak) {
    aukerak.set(oinarria - n, { silabak: oinarria - n, kostua, batuak, hautsiak });
  }
  return new Neurketa(lerroa, loturak, aukerak, oharrak);
}
