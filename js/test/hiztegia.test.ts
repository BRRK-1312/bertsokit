import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { atzizkiKomuna, atzizkiKopurua, doitu } from "../src/errima.js";
import { aberastasuna, errimatzenDute, errimakBilatu, Hiztegia, oinakSortu } from "../src/index.js";
import { fixture } from "./fixtures.js";

const F = fixture("hiztegia");
const H = Hiztegia.irakurri(F.hiztegia);
/** snake_case → camelCase (fixture-ak Python-en izenekin) */
const camel = (o: Record<string, unknown>) =>
  Object.fromEntries(Object.entries(o).map(([k, v]) => [k.replace(/_(.)/g, (_, c: string) => c.toUpperCase()), v]));

describe("Hiztegia", () => {
  it("irakurri eta datuak", () => {
    expect(H.length).toBe(F.hiztegia.sarrerak.length);
    expect(H.datuak()).toEqual(F.hiztegia);
    expect(H.has("Etxea")).toBe(true);
    expect(H.has("etxe")).toBe(false);
    expect(H.has("jo ta")).toBe(false);
  });
  it("kargatu", async () => {
    const bidea = join(mkdtempSync(join(tmpdir(), "bertsokit-")), "h.json");
    writeFileSync(bidea, JSON.stringify(F.hiztegia), "utf8");
    expect((await Hiztegia.kargatu(bidea)).datuak()).toEqual(F.hiztegia);
  });
  it("sortu", () => {
    expect(Hiztegia.sortu(F.sortu.sarrera).datuak().sarrerak).toEqual(F.sortu.espero);
  });
});

it.each((F.errimak_bilatu as any[]).map((k) => [`${k.hitza} ${JSON.stringify(k.aukerak)}`, k]))("errimakBilatu %s", (_, k: any) => {
  expect(errimakBilatu(k.hitza, H, camel(k.aukerak))).toEqual((k.espero as any[]).map(camel));
});

it.each((F.oinak_sortu as any[]).map((k) => [`${k.neurria} ${JSON.stringify(k.aukerak)}`, k]))("oinakSortu %s", (_, k: any) => {
  expect(oinakSortu(H, k.neurria, camel(k.aukerak))).toEqual((k.espero as any[]).map(camel));
});

it.each((F.erroreak as any[]).map((k) => [JSON.stringify(k.aukerak), k]))("erroreak %s", (_, k: any) => {
  expect(() => oinakSortu(H, k.neurria, camel(k.aukerak))).toThrow();
});

it("oinakSortu zerrendarekin eta bermeak", () => {
  const hitzak = (F.hiztegia.sarrerak as any[]).map((s) => s.hitza as string);
  const multzoak = oinakSortu(hitzak, "zortziko txikia", { topK: 20 });
  expect(multzoak.length).toBeGreaterThan(0);
  for (const m of multzoak) {
    expect(m.maiztasuna).toBe(0);
    expect(new Set(m.oinak).size).toBe(4);
    for (let i = 0; i < 4; i++) for (let j = i + 1; j < 4; j++) expect(errimatzenDute(m.oinak[i], m.oinak[j])).toBe(true);
  }
});

it("bilaketa zehatza (indar gordinaren berdina, aberastasun doituarekin)", () => {
  const hitzak = ["hartu", "sartu", "lortu", "sortu", "gertu", "neurtu", "onartu", "elkartu", "apurtu", "lapurtu",
    "behartu", "hartzera", "sartzera", "jotzera", "etxera", "atzera"].sort();
  const konbinazioak = (k: number, hasiera = 0): string[][] =>
    k === 0 ? [[]] : hitzak.slice(hasiera).flatMap((h, i) => konbinazioak(k - 1, hasiera + i + 1).map((r) => [h, ...r]));
  for (const [neurria, k] of [["zortziko txikia", 4], ["kopla txikia", 2], ["hamarreko txikia", 5]] as [string, number][]) {
    const guztiak: [number, number, string[]][] = [];
    for (const m of konbinazioak(k)) {
      const bikoteak = m.flatMap((x, i) => m.slice(i + 1).map((y) => [x, y]));
      if (!bikoteak.every(([x, y]) => errimatzenDute(x, y))) continue;
      const balioak = bikoteak.map(([x, y]) => doitu(x, y, aberastasuna(x, y), atzizkiKopurua(m, atzizkiKomuna(x, y))).aberastasunDoitua);
      guztiak.push([balioak.reduce((s, v) => s + v, 0) / balioak.length, Math.min(...balioak), m]);
    }
    guztiak.sort((x, y) => y[0] - x[0] || y[1] - x[1] || (x[2].join() < y[2].join() ? -1 : 1));
    expect(oinakSortu(hitzak, neurria, { topK: 8 }).map((m) => m.oinak)).toEqual(guztiak.slice(0, 8).map((g) => g[2]));
  }
});
