// Arauak iturri bakarretik: Python paketearen JSONa → src/arauak.ts (nabigatzailean ere dabil).
import { readFileSync, writeFileSync } from "node:fs";

const json = readFileSync(new URL("../../src/bertsokit/data/arauak.json", import.meta.url), "utf8");
JSON.parse(json); // baliozkoa dela egiaztatu
writeFileSync(
  new URL("../src/arauak.ts", import.meta.url),
  "// SORTUA: scripts/sync-arauak.mjs — ez editatu. Iturria: src/bertsokit/data/arauak.json\n" +
    `export const ARAUAK = ${json.trim()};\n`,
);
