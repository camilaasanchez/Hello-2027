"""Formato, paleta e marcações da animação em coordenadas de 1080 × 1920."""

from dataclasses import dataclass
from math import floor

WIDTH, HEIGHT = 1080, 1920
FPS = 30
DURATION = 10
FRAME_COUNT = FPS * DURATION
PREVIEW_SCALE = 0.5

BACKGROUND = "#090611"
DEEP_PURPLE = "#2B08A0"
VIOLET = "#9614D2"
MAGENTA = "#D72DAF"
LILAC = "#CDB4F0"
LAVENDER = "#BE82EB"
PINK = "#E88CBE"

PANEL = "#130D21"
TITLE_BAR = "#1C132D"
BORDER = "#392750"
MUTED = "#9C8AB8"
TEXT = "#F0E5FB"

CODE_X = 170
CODE_Y = 737
RUN_AT = 4.00
OUTPUT_AT = 4.97
FIREWORKS_AT = 5.45
GATHER_AT = 7.15
SETTLED_AT = 8.48


def smooth(start, end, time):
    """Interpolação suave com velocidade zero nas extremidades."""
    value = max(0.0, min(1.0, (time - start) / (end - start)))
    return value * value * (3.0 - 2.0 * value)


def blink(time, start, interval=0.47):
    return floor((time - start) / interval) % 2 == 0


@dataclass(frozen=True)
class RenderSize:
    scale: float
    logical_height: int = HEIGHT

    @property
    def width(self):
        return round(WIDTH * self.scale)

    @property
    def height(self):
        return round(self.logical_height * self.scale)
