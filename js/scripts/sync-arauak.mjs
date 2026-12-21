// Arauak iturri bakarretik: Python paketearen JSONak → src/arauak.ts, src/elkartuak.ts eta src/aldaerak.ts (nabigatzailean ere dabil).
import { readFileSync, writeFileSync } from "node:fs";

for (const [iturria, helburua, izena] of [
  ["arauak.json", "arauak.ts", "ARAUAK"],
  ["elkartu_egiaztatuak.json", "elkartuak.ts", "ELKARTU_EGIAZTATUAK"],
  ["aldaerak.json", "aldaerak.ts", "ALDAERAK_DATUAK"],
]) {
  const json = readFileSync(new URL(`../../src/bertsokit/data/${iturria}`, import.meta.url), "utf8");
  JSON.parse(json); // baliozkoa dela egiaztatu
  writeFileSync(
    new URL(`../src/${helburua}`, import.meta.url),
    `// SORTUA: scripts/sync-arauak.mjs — ez editatu. Iturria: src/bertsokit/data/${iturria}\n` +
      `export const ${izena} = ${json.trim()};\n`,
  );
}
