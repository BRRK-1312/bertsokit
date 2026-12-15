import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { expect, it } from "vitest";
import {
  aberastasunDoitua, ahaidetasuna, errimakBilatu, Hiztegia, Lexikoa, morfologia, neurria, oinakSortu, oinarriaBadago, osagaiak,
} from "../src/index.js";
import { fixture } from "./fixtures.js";

const F = fixture("morfologia");
const L = Lexikoa.irakurri(F.lexikoa);
const H = Hiztegia.irakurri(fixture("hiztegia").hiztegia);
const camel = (o: Record<string, unknown>) =>
  Object.fromEntries(Object.entries(o).map(([k, v]) => [k.replace(/_(.)/g, (_, c: string) => c.toUpperCase()), v]));

it("lexikoa", async () => {
  expect(L.datuak()).toEqual(F.lexikoa);
  expect(L.has("etxe") && !L.has("lan egin")).toBe(true);
  const bidea = join(mkdtempSync(join(tmpdir(), "bertsokit-")), "l.json");
  writeFileSync(bidea, JSON.stringify(F.lexikoa), "utf8");
  expect((await Lexikoa.kargatu(bidea)).datuak()).toEqual(F.lexikoa);
});

it.each((F.morfologia as any[]).map((k) => [k.hitza, k]))("morfologia %s", (_, k: any) => {
  const m = morfologia(k.hitza, L);
  const e = k.espero;
  expect([m.lema, m.kategoria, m.atzizkiak, m.osagaiak, m.anbiguoa, m.ezaguna]).toEqual(
    [e.lema, e.kategoria, e.atzizkiak, e.osagaiak, e.anbiguoa, e.ezaguna]);
  expect(m.analisiak).toEqual(e.analisiak);
});

it.each((F.osagaiak as any[]).map((k) => [k.lema, k]))("osagaiak %s", (_, k: any) => {
  expect(osagaiak(k.lema, L)).toEqual(k.espero);
});

it.each((F.ahaidetasuna as any[]).map((k) => [`${k.a}/${k.b}`, k]))("ahaidetasuna %s", (_, k: any) => {
  expect(ahaidetasuna(k.a, k.b, L)).toEqual(camel(k.espero));
});

it.each((F.oinarria_badago as any[]).map((k) => [`${k.hitza}-${k.atzizkia}`, k]))("oinarriaBadago %s", (_, k: any) => {
  expect(oinarriaBadago(k.hitza, k.atzizkia, L)).toBe(k.espero);
});

it.each((F.aberastasun_doitua as any[]).map((k) => [`${k.a}/${k.b}`, k]))("aberastasunDoitua lexikoarekin %s", (_, k: any) => {
  expect(aberastasunDoitua(k.a, k.b, L)).toEqual(camel(k.espero));
});

it.each((F.neurria as any[]).map((k, i) => [i, k]))("neurria abisu morfologikoak %s", (_, k: any) => {
  const d = neurria(k.bertsoa, k.izena, { lexikoa: L });
  expect(d.ondo).toBe(k.ondo);
  expect(d.oharrak).toEqual(k.oharrak);
  expect(neurria(k.bertsoa, k.izena).oharrak).toEqual(k.oharrak_lexikorik_gabe);
});

it.each((F.errimak_bilatu as any[]).map((k) => [k.hitza, k]))("errimakBilatu lexikoarekin %s", (_, k: any) => {
  expect(errimakBilatu(k.hitza, H, { ...camel(k.aukerak), lexikoa: L })).toEqual((k.espero as any[]).map(camel));
});

it.each((F.oinak_sortu as any[]).map((k) => [JSON.stringify(k.aukerak), k]))("oinakSortu lexikoarekin %s", (_, k: any) => {
  expect(oinakSortu(H, k.neurria, { ...camel(k.aukerak), lexikoa: L })).toEqual((k.espero as any[]).map(camel));
});

it("ahaidetasuna simetrikoa", () => {
  const hitzak = F.simetria as string[];
  for (const a of hitzak)
    for (const b of hitzak) {
      const [x, y] = [ahaidetasuna(a, b, L), ahaidetasuna(b, a, L)];
      expect({ ...y, analisiaA: y.analisiaB, analisiaB: y.analisiaA }).toEqual(x);
    }
});

it("cachea aldaezina", () => {
  const m = morfologia("etxea", L);
  expect(() => (m.analisiak as any[]).splice(0)).toThrow();
  expect(() => { (m as any).lema = "x"; }).toThrow();
  expect(morfologia("etxea", L).analisiak.length).toBeGreaterThan(0);
  expect(morfologia("etxea", L).lema).toBe("etxe");
});

it("lexikoak zenbakidunak baztertzen ditu", () => {
  const lex = Lexikoa.sortu([["MP3", "IZE"], ["80/20 arau", "IZE"], ["arau", "IZE"], ["½", "IZE"]]);
  expect([...lex.lemak.keys()]).toEqual(["arau"]);
});

it("elkartu egiaztatuak bakarrik zigortzen dute", () => {
  const hutsa = Lexikoa.irakurri(F.lexikoa, {});
  const ah = ahaidetasuna("etxea", "jatetxea", hutsa);
  expect([ah.erlazioa, ah.egoera, ah.zigorra, ah.abisua]).toEqual(["elkartu_ondorioztatua", "posiblea", false, false]);
  expect(ahaidetasuna("etxea", "jatetxea", L).zigorra).toBe(true);
});
