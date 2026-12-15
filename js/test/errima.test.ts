import { expect, it } from "vitest";
import { aberastasuna, aberastasunDoitua, errimak, errimatzenDute } from "../src/index.js";
import { fixture } from "./fixtures.js";

const F = fixture("errima");

it.each((F.errimatzen_dute as string[][]).map((t) => [t.join(" / "), t]))("errimatzen dute: %s", (_, t) => {
  expect(errimak(t).ondo).toBe(true);
});

it.each((F.ez_dute_errimatzen as string[][]).map((t) => [t.join(" / "), t]))("ez dute errimatzen: %s", (_, t) => {
  expect(errimatzenDute(t[0], t[1])).toBe(false);
});

it.each((F.potoak as any[]).map((k) => [k.lerroak.join(" / "), k]))("potoak: %s", (_, k) => {
  expect(errimak(k.lerroak).potoak).toEqual(k.bikoteak);
});

it("okerrak seinalatzen ditu", () => {
  const e = errimak(["lege", "hobe", "sua", "pare"]);
  expect(e.ondo).toBe(false);
  expect(e.okerrak).toEqual([2]);
});

it.each((F.aberastasuna as [string, string, number][]).map((k) => [`${k[0]} / ${k[1]}`, k]))(
  "aberastasuna: %s",
  (_, [a, b, balioa]) => {
    expect(aberastasuna(a, b)).toBe(balioa);
  },
);

it.each((F.gatazkak as any[]).map((k) => [k.lerroak.join(" / "), k]))("gatazkak: %s", (_, k) => {
  const e = errimak(k.lerroak);
  expect(e.ondo).toBe(k.ondo);
  expect(e.gatazkak).toEqual(k.gatazkak);
});

const camel = (o: Record<string, unknown>) =>
  Object.fromEntries(Object.entries(o).map(([k, v]) => [k.replace(/_(.)/g, (_, c: string) => c.toUpperCase()), v]));

it.each((F.aberastasun_doitua as any[]).map((k) => [`${k.a}/${k.b}`, k]))("aberastasunDoitua: %s", (_, k) => {
  expect(aberastasunDoitua(k.a, k.b)).toEqual(camel(k.espero));
});

it.each((F.kalitatea as any[]).map((k) => [k.lerroak.join(" / "), k]))("kalitate-abisuak: %s", (_, k) => {
  const e = errimak(k.lerroak);
  expect(e.barneErrepikapenak).toEqual(k.barne_errepikapenak);
  expect(e.atzizkiErrepikapenak).toEqual(k.atzizki_errepikapenak);
});
