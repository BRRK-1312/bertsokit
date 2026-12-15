import { expect, it } from "vitest";
import { ebaluatu, sailkatu } from "../src/index.js";
import { fixture } from "./fixtures.js";

const F = fixture("ebaluatu");

// Python-eko izenak → TypeScript-ekoak (camelCase)
const IZENAK: Record<string, string> = { poto_kopurua: "potoKopurua" };

function berdin(a: unknown, b: unknown) {
  if (typeof b === "number" && !Number.isInteger(b)) expect(a as number).toBeCloseTo(b, 9);
  else expect(a).toEqual(b);
}

it.each((F.kasuak as any[]).map((k) => [k._oharra, k]))("%s", (_, k) => {
  const e: any = ebaluatu(k.bertsoa, k.izena);
  for (const [gakoa, balioa] of Object.entries(k.espero)) {
    if (gakoa === "lerroak") continue;
    berdin(e[IZENAK[gakoa] ?? gakoa], balioa);
  }
  berdin(e.saria, k.espero.puntuazioa / 100);
  expect(e.lerroak.length).toBe(k.espero.lerroak.length);
  e.lerroak.forEach((l: any, i: number) => {
    for (const [gakoa, balioa] of Object.entries(k.espero.lerroak[i])) berdin(l[gakoa], balioa);
  });
});

const AUKERAK: Record<string, string> = { top_k: "topK", ondo_bakarrik: "ondoBakarrik", errepikatuak_kendu: "errepikatuakKendu" };

it.each((F.sailkatu.kasuak as any[]).map((k) => [JSON.stringify(k.aukerak), k]))("sailkatu %s", (_, k) => {
  const aukerak = Object.fromEntries(Object.entries(k.aukerak).map(([g, v]) => [AUKERAK[g], v]));
  const emaitza = sailkatu(F.sailkatu.hautagaiak, F.sailkatu.izena, aukerak);
  expect(emaitza.map((h) => h.indizea)).toEqual(k.ordena);
  for (const h of emaitza) expect(h.testua).toBe(F.sailkatu.hautagaiak[h.indizea]);
});
