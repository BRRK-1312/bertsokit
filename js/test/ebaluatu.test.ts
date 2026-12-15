import { expect, it } from "vitest";
import { ebaluatu, sailkatu } from "../src/index.js";
import { fixture } from "./fixtures.js";

const F = fixture("ebaluatu");

// Python-eko izenak → TypeScript-ekoak (camelCase)
const IZENAK: Record<string, string> = { poto_kopurua: "potoKopurua", akats_kopurua: "akatsKopurua" };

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

const AUKERAK: Record<string, string> = {
  top_k: "topK", ondo_bakarrik: "ondoBakarrik", errepikatuak_kendu: "errepikatuakKendu", ondo_lehenetsi: "ondoLehenetsi",
};

const SAILKATU = [F.sailkatu, F.sailkatu_ondo].flatMap((s: any) =>
  (s.kasuak as any[]).map((k) => [`${s.izena} ${JSON.stringify(k.aukerak)}`, s, k]),
);

it.each(SAILKATU)("sailkatu %s", (_, s: any, k: any) => {
  const aukerak = Object.fromEntries(Object.entries(k.aukerak).map(([g, v]) => [AUKERAK[g], v]));
  const emaitza = sailkatu(s.hautagaiak, s.izena, aukerak);
  expect(emaitza.map((h) => h.indizea)).toEqual(k.ordena);
  for (const h of emaitza) expect(h.testua).toBe(s.hautagaiak[h.indizea]);
});

// Bermeak (berrikuslea 3): akats formala duen bertsoak ez du inoiz saria = 1 lortzen
const OINARRIA = "Goizean goiz jaiki naiz\nkafea dut hartu\nkalera irten eta\nlanera naiz sartu";
const ALDAERAK = [
  OINARRIA,
  OINARRIA + "\ngoizean goiz jaiki naiz", // lerro bat soberan
  OINARRIA.replace("kafea dut hartu", "kafea dut hartu-"), // hitza puskatuta
  OINARRIA.replace("kafea dut hartu", "kafea dut 2 hartu"), // zenbakiak
  OINARRIA.replace("Goizean goiz jaiki naiz", "gaur"), // silabak
  OINARRIA.replace("sartu", "hartu"), // potoa
  OINARRIA.split("\n").slice(0, 3).join("\n"), // lerro bat falta
];

it.each([...(F.kasuak as any[]).map((k) => [k.bertsoa, k.izena]), ...ALDAERAK.map((b) => [b, "kopla txikia"])])(
  "saria bermea: %j",
  (bertsoa: string, izena: string) => {
    const e = ebaluatu(bertsoa, izena);
    expect(e.saria).toBeGreaterThanOrEqual(0);
    expect(e.saria).toBeLessThanOrEqual(1);
    expect(e.ondo || e.saria < 1).toBe(true);
  },
);

it("akats faktorea", () => {
  const e = ebaluatu(OINARRIA + "\ngoizean goiz jaiki naiz", "kopla txikia");
  expect(e.akatsKopurua).toBe(1);
  expect(e.puntuazioa).toBeCloseTo(((30 * 80 + 30 * 100 + 20 * 100 + 15 * 100) / 95) * 0.85, 9);
});

it("aberastasuna ordenarekiko independentea", () => {
  const a = ebaluatu(
    "Goizean goiz jaiki naiz\nkafea dut hartu\nkalera irten eta\nagur bat botatu\n" +
      "Bidean lagun batek\nlanera naiz sartu\neguna hasi da ta\npozez dut kantatu",
    "zortziko txikia",
  );
  const b = ebaluatu(
    "Goizean goiz jaiki naiz\nkafea dut hartu\nkalera irten eta\nlanera naiz sartu\n" +
      "Bidean lagun batek\nagur bat botatu\neguna hasi da ta\npozez dut kantatu",
    "zortziko txikia",
  );
  expect(a.aberastasuna).toBeCloseTo(b.aberastasuna, 9);
});
