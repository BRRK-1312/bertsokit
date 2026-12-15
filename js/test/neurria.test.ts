import { expect, it } from "vitest";
import { neurria } from "../src/index.js";
import { etenaDago } from "../src/neurria.js";
import { fixture } from "./fixtures.js";

const F = fixture("neurria");

it.each((F.kasuak as any[]).map((k) => [k._oharra ?? "ondo", k]))("%s", (_, k) => {
  const d = neurria(k.bertsoa, k.izena);
  expect(d.ondo, d.akatsak.join("; ")).toBe(k.ondo);
  if ("kostua" in k) expect(d.kostua).toBe(k.kostua);
  if ("akatsak" in k) expect(d.akatsak).toEqual(k.akatsak);
  if ("oharrak" in k) expect(d.oharrak).toEqual(k.oharrak);
  if ("akats_kopurua" in k) expect(d.akatsKopurua).toBe(k.akats_kopurua);
});

it.each([
  "kopla handia", "hamarreko txikia", "6 puntuko handia", "Zortziko Handia", "Sei puntuko handia",
  "Hamaseiko berdina", "Zazpi puntuko berdina", "Lauko handia",
])("izena: %s", (izena) => {
  expect(() => neurria("", izena)).not.toThrow();
});

it("izen ezezaguna", () => {
  expect(() => neurria("", "bederatzi puntukoa")).toThrow();
});

it("lerro kopurua", () => {
  expect(neurria("a\nb", "zortziko txikia").akatsak).toContain("8 lerro behar dira, 2 daude");
});

it("etena", () => {
  expect(etenaDago("Hamaika aldiz egoten zine", 5, 5)).toBe(true);
  expect(etenaDago("gaur goizean etxetik irten naiz", 5, 5)).toBe(false);
});

it("etena ez da akatsa", () => {
  const d = neurria("gaur goizean etxetik irten naiz\nbidean ez dut inor ikusi", "kopla handia");
  expect(d.oharrak).toContain("1. lerroa: ez dago etenik 5/5 (hitz baten erdian)");
  expect(d.akatsak.some((a) => a.includes("etenik"))).toBe(false);
});
