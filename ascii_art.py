"""Matrizes ASCII e distribuição dos glifos do título."""

from dataclasses import dataclass

from config import LAVENDER, LILAC, MAGENTA, PINK

DIGITS = {
    "2": (" ### ", "#   #", "    #", "  ## ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "  #  ", "  #  ", " #   ", " #   "),
}


@dataclass(frozen=True)
class Glyph:
    char: str
    x: float
    y: float
    size: float
    color: str


def title_glyphs():
    """Cada posição ocupada é o destino de uma partícula renderizada."""
    glyphs = [
        Glyph(char, 440 + i * 34, 753, 54, LILAC)
        for i, char in enumerate("Hello,")
    ]
    rows = ["  ".join(DIGITS[digit][row] for digit in "2027") for row in range(7)]
    colors = (LILAC, LILAC, LAVENDER, LAVENDER, PINK, PINK, MAGENTA)
    symbols = "#%+*"
    for row, line in enumerate(rows):
        for col, cell in enumerate(line):
            if cell != " ":
                char = symbols[(col + row * 3) % len(symbols)]
                x = 540 + (col - (len(line) - 1) / 2) * 29
                glyphs.append(Glyph(char, x, 844 + row * 44, 37, colors[row]))
    return glyphs
