/** bertsokit — bertsolaritzarako neurria eta errima. */
export { silabak, Neurketa, type Aukera, type Lotura, type LoturaMota, type SilabakAukerak } from "./silabak.js";
export {
  oina, errimak, errimatzenDute, aberastasuna, aberastasunDoitua, BokalMultzoa,
  type Oina, type ErrimaEmaitza, type Gakoa, type AberastasunDoitua,
} from "./errima.js";
export {
  Lexikoa, morfologia, osagaiak, ahaidetasuna, oinarriaBadago,
  type Morfologia, type Analisia, type Ahaidetasuna, type ElkartuEgiaztatua, type Aldaera, type LexikoDatuak, type LexikoSarrera,
} from "./morfologia.js";
export { neurria, moldea, type NeurriaAukerak, type Diagnosia, type Lerroa, type Akatsa, type AkatsMota } from "./neurria.js";
export {
  ebaluatu, sailkatu,
  type Ebaluazioa, type LerroEbaluazioa, type Hautagaia, type SailkatuAukerak,
} from "./ebaluatu.js";
export {
  Hiztegia, errimakBilatu, oinakSortu,
  type Sarrera, type ErrimaHautagaia, type OinMultzoa, type HitzSarrera, type HiztegiDatuak,
  type ErrimakBilatuAukerak, type OinakSortuAukerak,
} from "./hiztegia.js";
