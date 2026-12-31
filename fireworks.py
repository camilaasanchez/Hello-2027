"""Fogos ASCII reproduzíveis com trajetórias balísticas e formação do título."""

from dataclasses import dataclass
from math import cos, pi, sin, sqrt
from random import Random

from ascii_art import title_glyphs
from config import GATHER_AT, LAVENDER, LILAC, MAGENTA, PINK, VIOLET, smooth

GRAVITY = 218
SPARKS = "++**xxx:..o"
PALETTES = (
    (LILAC, LAVENDER, VIOLET),
    (PINK, MAGENTA, LILAC),
    (LAVENDER, LILAC, PINK),
    (PINK, LAVENDER, MAGENTA),
)
# tempo da abertura, origem horizontal, altura, duração da subida, escala
BURSTS = (
    (5.96, 338, 774, 0.49, 0.96),
    (6.27, 737, 927, 0.51, 1.00),
    (6.62, 551, 662, 0.47, 0.92),
    (6.94, 485, 1116, 0.42, 0.88),
)


@dataclass(frozen=True)
class Spark:
    x: float
    y: float
    vx: float
    vy: float
    start: float
    life: float
    char: str
    size: float
    color: str

    def position(self, time):
        age = time - self.start
        return self.x + self.vx * age, self.y + self.vy * age + GRAVITY * age**2 / 2


class Fireworks:
    def __init__(self, seed=2027):
        rng = Random(seed)
        self.sparks = []
        self.title = []
        title = title_glyphs()
        for index, (start, x, y, _, scale) in enumerate(BURSTS):
            palette = PALETTES[index]
            burst = []
            # Coroas irregulares dão volume à explosão sem descaracterizar a abertura radial.
            for ring, (count, radius) in enumerate(((42, 345), (23, 235), (13, 126))):
                for arm in range(count):
                    angle = 2 * pi * arm / count + ring * 0.15 + rng.uniform(-0.085, 0.085)
                    speed = radius * scale * rng.uniform(0.77, 1.18)
                    burst.append(Spark(
                        x, y, cos(angle) * speed, sin(angle) * speed * 0.89,
                        start, rng.uniform(0.66, 1.37), rng.choice(SPARKS),
                        rng.choice((14, 17, 20, 24)), rng.choice(palette),
                    ))
            self.sparks.extend(burst)

        # Cada glifo herda sua posição e velocidade de uma partícula do campo.
        sources = rng.sample(self.sparks, len(title))
        for glyph, spark in zip(title, sources):
            begin = GATHER_AT + rng.uniform(0.0, 0.27)
            end = 8.02 + rng.uniform(0.0, 0.46)
            self.title.append((glyph, spark, begin, end))

    def draw(self, canvas, time):
        for start, x, y, flight, _ in BURSTS:
            if start - flight <= time < start:
                self._rocket(canvas, time, start, x, y, flight)

        for spark in self.sparks:
            self._spark(canvas, spark, time)

        for glyph, spark, begin, end in self.title:
            if time < begin:
                continue
            shift = smooth(begin, end, time)
            x, y = spark.position(min(time, end))
            x += (glyph.x - x) * shift
            y += (glyph.y - y) * shift
            if shift < 0.72:
                canvas.center(spark.char, x, y, spark.size, spark.color,
                              smooth(begin, begin + 0.13, time) * (1 - shift * 0.5))
            canvas.center(glyph.char, x, y, glyph.size, glyph.color,
                          smooth(0.31, 0.98, shift), bold=True)

    @staticmethod
    def _rocket(canvas, time, start, x, y, flight):
        for index, char in enumerate("|:.."):
            progress = (time - start + flight - index * 0.036) / flight
            if 0 <= progress < 1:
                height = y + (1390 - y) * (1 - progress)**1.25
                canvas.center(char, x + (1 - progress) * 40, height,
                              25 - index * 3, LAVENDER, 0.96 - index * 0.21)

    @staticmethod
    def _spark(canvas, spark, time):
        age = time - spark.start
        if not 0 <= age < spark.life:
            return
        x, y = spark.position(time)
        opacity = min(1.0, age / 0.07) * (1 - smooth(0.28, spark.life, age))
        if spark.size >= 20 and 0.16 < age < 0.82:
            tail_x, tail_y = spark.position(time - 0.055)
            canvas.center(".", tail_x, tail_y, 14, spark.color, opacity * 0.48)
        canvas.center(spark.char, x, y, spark.size, spark.color, opacity)

    def draw_embers(self, canvas, time):
        for spark in self.sparks:
            if spark.size != 17 or spark.life < 1.09:
                continue
            start = spark.start + 0.44
            if not start <= time < 9.90:
                continue
            x, y = spark.position(start)
            age = time - start
            x += spark.vx * 0.09 * age
            y += spark.vy * 0.11 * age + 17 * age**2
            alpha = 0.51 * min(1.0, age / 0.12) * sqrt(1 - smooth(7.50, 9.90, time))
            canvas.center(".", x, y, 15, spark.color, alpha)
