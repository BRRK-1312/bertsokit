/** bertsokit — bertsolaritzarako neurria eta errima. */
export { silabak, Neurketa, type Aukera, type Lotura, type LoturaMota, type SilabakAukerak } from "./silabak.js";
export {
  oina, errimak, errimatzenDute, aberastasuna, BokalMultzoa,
  type Oina, type ErrimaEmaitza, type Gakoa,
} from "./errima.js";
export { neurria, moldea, type Diagnosia, type Lerroa, type Akatsa, type AkatsMota } from "./neurria.js";
export {
  ebaluatu, sailkatu,
  type Ebaluazioa, type LerroEbaluazioa, type Hautagaia, type SailkatuAukerak,
} from "./ebaluatu.js";
