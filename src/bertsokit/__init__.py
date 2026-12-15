"""bertsokit — bertsolaritzarako neurria eta errima."""

from .ebaluatu import Ebaluazioa, Hautagaia, LerroEbaluazioa, ebaluatu, sailkatu
from .errima import AberastasunDoitua, ErrimaEmaitza, Oina, aberastasun_doitua, aberastasuna, errimak, errimatzen_dute, oina
from .neurria import Akatsa, Diagnosia, neurria
from .morfologia import Ahaidetasuna, Analisia, Lexikoa, Morfologia, ahaidetasuna, morfologia, osagaiak
from .hiztegia import ErrimaHautagaia, Hiztegia, OinMultzoa, Sarrera, errimak_bilatu, oinak_sortu
from .silabak import Aukera, Lotura, Neurketa, silabak

__all__ = ["silabak", "Neurketa", "Aukera", "Lotura",
           "oina", "errimak", "errimatzen_dute", "aberastasuna", "aberastasun_doitua", "AberastasunDoitua", "Oina", "ErrimaEmaitza",
           "neurria", "Diagnosia", "Akatsa",
    "Lexikoa", "morfologia", "Morfologia", "Analisia", "osagaiak", "ahaidetasuna", "Ahaidetasuna",
    "Hiztegia", "Sarrera", "errimak_bilatu", "ErrimaHautagaia", "oinak_sortu", "OinMultzoa",
           "ebaluatu", "sailkatu", "Ebaluazioa", "LerroEbaluazioa", "Hautagaia"]
__version__ = "0.4.1"
