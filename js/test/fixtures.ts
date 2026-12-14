import { readFileSync } from "node:fs";

/** Python eta TypeScript paketeek fixture berak gainditzen dituzte. */
export const fixture = (izena: string) =>
  JSON.parse(readFileSync(new URL(`../../fixtures/${izena}.json`, import.meta.url), "utf8"));
