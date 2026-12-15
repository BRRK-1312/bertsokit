"""bertsokit — bertsolaritzarako neurria eta errima."""

from .errima import ErrimaEmaitza, Oina, aberastasuna, errimak, errimatzen_dute, oina
from .neurria import Diagnosia, neurria
from .silabak import Aukera, Lotura, Neurketa, silabak

__all__ = ["silabak", "Neurketa", "Aukera", "Lotura",
           "oina", "errimak", "errimatzen_dute", "aberastasuna", "Oina", "ErrimaEmaitza",
           "neurria", "Diagnosia"]
__version__ = "0.1.1"
