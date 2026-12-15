import { describe, expect, it } from "vitest";
import { silabak } from "../src/index.js";
import { fixture } from "./fixtures.js";

const KASUAK: any[] = fixture("silabak");

describe("fixtures", () => {
  it.each(KASUAK.map((k) => [JSON.stringify(k.testua) + (k.h ? ` h=${k.h}` : "") + (k.zorrotza ? " zorrotza" : ""), k]))(
    "%s",
    (_, k) => {
      const n = silabak(k.testua, { h: k.h, zorrotza: k.zorrotza });
      expect(n.naturala).toBe(k.naturala);
      expect(n.gutxienez).toBe(k.gutxienez);
      for (const [helburua, etiketak] of Object.entries(k.lortu ?? {}))
        expect(n.lortu(Number(helburua))!.batuak.map((l) => l.etiketa)).toEqual(etiketak);
    },
  );
});

it("lortu: sinalefa merkeena", () => {
  const a = silabak("zure etxea").lortu(4)!;
  expect(a.kostua).toBe(1);
  expect(a.batuak.map((l) => l.etiketa)).toEqual(["zure‿etxea"]);
});

it("lortu: ezinezkoa", () => {
  expect(silabak("zure etxea").lortu(2)).toBeNull();
  expect(silabak("zure etxea", { zorrotza: true }).lortu(3)).toBeNull();
});

it("zenbakiak ohartarazten ditu", () => {
  expect(silabak("1990ean").oharrak.length).toBeGreaterThan(0);
});

it("diptongo haustea: lizentzia garestia", () => {
  const n = silabak("baina ez dut izan");
  expect(n.naturala).toBe(6);
  const a = n.lortu(7)!;
  expect(a.kostua).toBe(2);
  expect(a.hautsiak.map((l) => l.etiketa)).toEqual(["ba‿ina"]);
});

it("diptongo haustea: zorrotza", () => {
  expect(silabak("gaur", { zorrotza: true }).lortu(2)).toBeNull();
});

it("sinalefa diptongo haustea baino merkeagoa", () => {
  expect(silabak("zure etxea").lortu(4)!.hautsiak).toEqual([]);
});
