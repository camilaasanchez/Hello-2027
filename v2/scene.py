"""Cena luminosa procedural e conversão colorida para uma grade ASCII."""

import ctypes as ct
from dataclasses import dataclass
from functools import lru_cache
from math import cos, exp, expm1, pi, sin
from random import Random

from animation import Canvas, Point, bind
from config import (
    HEIGHT, LAVENDER, LILAC, MAGENTA, PINK, VIOLET, WIDTH, RenderSize, smooth,
)

COLS = 120
CELL_W, CELL_H = 9, 12
SOURCE_W = WIDTH // 3
# A rampa alterna glifos com áreas de tinta crescentes em Menlo Bold.
RAMP = "li71JYCX80QWBM"
FIRE_COLORS = (LILAC, LAVENDER, PINK, MAGENTA, "#9E69EA", "#E0B8F7", "#F8D9EE")
SCENE_AT = 5.25
FULL_SCENE = 5.97
SIGNATURE_AT = 5.98


@dataclass(frozen=True)
class Layout:
    height: int
    editor_offset: int
    hello_baseline: int
    year_baseline: int
    year_size: int
    signature_baseline: int
    firework_scale: float
    shell_heights: tuple = ()

    @property
    def raster_height(self):
        return self.height // 3

    @property
    def rows(self):
        return self.height // CELL_H


REELS = Layout(HEIGHT, 0, 752, 1083, 357, 1194, 1.0)
FEED = Layout(
    1350, -228, 501, 785, 314, 884, 0.74,
    (406, 395, 1014, 327, 936, 404, 1005, 375, 1035, 372, 557, 1010),
)

# Tempo, centro, velocidade de expansão, intensidade e quantidade de raios.
SHELLS = (
    (5.58, 388, 612, 625, 0.98, 235),
    (6.03, 776, 593, 570, 0.82, 202),
    (6.29, 293, 1398, 455, 0.70, 185),
    (6.79, 582, 530, 666, 1.00, 260),
    (7.18, 874, 1300, 433, 0.68, 191),
    (7.52, 318, 640, 573, 0.89, 223),
    (8.09, 288, 1352, 464, 0.85, 213),
    (8.33, 761, 555, 602, 0.93, 247),
    (8.73, 713, 1430, 510, 0.88, 230),
    (9.16, 383, 536, 520, 0.81, 228),
    (9.42, 892, 783, 355, 0.58, 151),
    (9.53, 272, 1398, 360, 0.67, 177),
)


@lru_cache(maxsize=64)
def atmosphere_noise(seed, step, height):
    """Campo de ruído com interpolação suave amostrado em resolução de cena."""
    rng = Random(seed)
    field = [
        [rng.random() for _ in range(SOURCE_W // step + 2)]
        for _ in range(height // step + 2)
    ]
    xs = [(x // step, smooth(0, step, x % step)) for x in range(SOURCE_W)]
    values = []
    for y in range(height):
        row, v = y // step, smooth(0, step, y % step)
        a, b = field[row], field[row + 1]
        blend = [top * (1 - v) + bottom * v for top, bottom in zip(a, b)]
        values.append([blend[x] + (blend[x + 1] - blend[x]) * u for x, u in xs])
    return values


class Raster(Canvas):
    """Bitmap intermediário independente da resolução escolhida para o MP4."""

    def __init__(self, layout):
        super().__init__(RenderSize(1 / 3, layout.height))
        cg = ct.CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
        ptr = ct.c_void_p
        self._blend_mode = bind(cg, "CGContextSetBlendMode", None, ptr, ct.c_int)
        self._stroke_segments = bind(cg, "CGContextStrokeLineSegments", None,
                                     ptr, ct.POINTER(Point), ct.c_size_t)
        self._line_cap = bind(cg, "CGContextSetLineCap", None, ptr, ct.c_int)
        self._line_cap(self._ctx, 1)
        self._rgb = bind(cg, "CGColorSpaceCreateDeviceRGB", ptr)()

    def close(self):
        self._release(self._rgb)
        super().close()

    def additive(self, enabled):
        self._blend_mode(self._ctx, 27 if enabled else 0)  # kCGBlendModePlusLighter

    def segments(self, points, width, color, alpha):
        self._stroke(self._ctx, *color, alpha)
        self._line_width(self._ctx, width)
        self._stroke_segments(self._ctx, points, len(points))

    def haze(self, x, y, spread, color, alpha):
        self.glow(x, y, spread, color, alpha, self._rgb)


def make_sky(raster, layout):
    """Nuvens iluminadas em vários planos, com granulação procedural."""
    height = layout.raster_height
    noise = [atmosphere_noise(seed, step, height)
             for seed, step in ((101, 75), (202, 30), (303, 10))]
    rng = Random(2027)
    result = bytearray(len(raster.pixels))
    clouds = (
        (285, 597, 285, 420, 0.81, (61, 25, 91)),
        (820, 632, 255, 420, 0.86, (77, 33, 100)),
        (260, 1170, 220, 470, 0.53, (58, 28, 96)),
        (815, 1350, 330, 370, 0.73, (84, 29, 78)),
        (546, 985, 400, 620, 0.36, (61, 37, 100)),
        (430, 1648, 520, 290, 0.25, (63, 22, 80)),
    )
    kernels = [
        ([exp(-((x * 3 - cx) / sx)**2) for x in range(SOURCE_W)],
         [exp(-((y * 3 - cy * layout.height / HEIGHT) / (sy * layout.firework_scale))**2)
          for y in range(height)], opacity, tint)
        for cx, cy, sx, sy, opacity, tint in clouds
    ]
    for y in range(height):
        layers = [(horizontal, vertical[y] * amount, tint)
                  for horizontal, vertical, amount, tint in kernels]
        coarse, medium, fine = [field[y] for field in noise]
        for x in range(SOURCE_W):
            structure = (coarse[x] * 0.50 + medium[x] * 0.37 + fine[x] * 0.13)
            fog = 0.07 + structure**2.5 * 2.04
            red, green, blue = 13.0, 8.0, 22.0
            for horizontal, vertical, tint in layers:
                density = horizontal[x] * vertical * fog
                red += density * tint[0]
                green += density * tint[1]
                blue += density * tint[2]
            grain = rng.uniform(-3, 3)
            i = (y * SOURCE_W + x) * 4
            result[i:i + 4] = bytes((min(255, int(blue + grain)), min(255, int(green + grain)),
                                     min(255, int(red + grain)), 255))
    return bytes(result)


def mask(raster, text, x, baseline, size):
    raster.rect(0, 0, WIDTH, raster.height, "#000000")
    raster.text(text, x, baseline, size, "#FFFFFF", bold=True)
    return bytes(raster.pixels[2::4])


def grid_mask(source, rows):
    """Cobertura por célula usada apenas para a tipografia pequena em ASCII."""
    coverage = []
    for row in range(rows):
        for col in range(COLS):
            start = row * 4 * SOURCE_W + col * 3
            strength = sum(source[start + dy * SOURCE_W + dx]
                           for dy in range(4) for dx in range(3))
            coverage.append(strength / (12 * 255))
    return coverage


class Exposure:
    """O ano funciona como um relevo de luz dentro da cena raster."""

    def __init__(self, raster, layout):
        year_size = layout.year_size
        year_x = (WIDTH - 4 * raster.advance(year_size)) / 2
        year = mask(raster, "2027", year_x, layout.year_baseline, year_size)
        self.year = []
        self.year_top = layout.year_baseline // 3 - round(111 * year_size / REELS.year_size)
        for y in range(self.year_top, layout.year_baseline // 3 + 6):
            for x in range(29, 331):
                i = y * SOURCE_W + x
                strength = year[i] / 255
                if strength:
                    rim = strength * (1 - min(year[i - 2], year[i + 2],
                                              year[i - 2 * SOURCE_W], year[i + 2 * SOURCE_W]) / 255)
                    self.year.append((i * 4, x, y, strength, rim))

        self.hello_cells = self._caption_cells(raster, layout, "Hello,", layout.hello_baseline, 78)
        self.signature_cells = self._caption_cells(
            raster, layout, "@techwithcamila", layout.signature_baseline, 77,
        )

        rng = Random(2041)
        self.grain = [rng.random() for _ in range(SOURCE_W * layout.raster_height)]
        self.veins = atmosphere_noise(731, 19, layout.raster_height)

    @staticmethod
    def _caption_cells(raster, layout, text, baseline, size):
        x = (WIDTH - len(text) * raster.advance(size)) / 2
        coverage = grid_mask(mask(raster, text, x, baseline, size), layout.rows)
        return {index: strength for index, strength in enumerate(coverage) if strength > 0}

    def light(self, pixels, time):
        if time < 6.44:
            return
        for i, x, y, body, rim in self.year:
            phase = 6.44 + x * 0.0038 + (y - self.year_top) * 0.0022
            painted = smooth(phase, phase + 0.75, time)
            if painted == 0:
                continue
            grit = self.grain[i // 4]
            vein = self.veins[y][x]
            light = body * (0.45 + grit * 0.17 + vein * 0.44) + rim * 0.43
            # Faixas de tom dão volume aos traços expostos.
            angle = (y - self.year_top) / 117
            red = min(255, int(pixels[i + 2] * 0.81 + light * (197 + angle * 43)))
            green = min(255, int(pixels[i + 1] * 0.76 + light * (170 - angle * 42)))
            blue = min(255, int(pixels[i] * 0.82 + light * (241 - angle * 38)))
            keep = 1 - painted
            pixels[i] = int(pixels[i] * keep + blue * painted)
            pixels[i + 1] = int(pixels[i + 1] * keep + green * painted)
            pixels[i + 2] = int(pixels[i + 2] * keep + red * painted)

    def captions(self, pixels, time):
        self._light_caption(pixels, time, self.hello_cells, 6.57, 7.20, (244, 209, 255))
        self._light_caption(pixels, time, self.signature_cells, SIGNATURE_AT, 6.46, (249, 219, 248))

    @staticmethod
    def _light_caption(pixels, time, cells, start, end, tone):
        for index, strength in cells.items():
            row, col = divmod(index, COLS)
            delay = abs(col - COLS / 2) * 0.0035
            mix = smooth(start + delay, end + delay, time)
            if mix <= 0:
                continue
            alpha = min(1, strength * 1.34) * mix * 0.91
            for y in range(row * 4, row * 4 + 4):
                i = (y * SOURCE_W + col * 3) * 4
                for j in range(i, i + 12, 4):
                    pixels[j] = int(pixels[j] * (1 - alpha) + tone[2] * alpha)
                    pixels[j + 1] = int(pixels[j + 1] * (1 - alpha) + tone[1] * alpha)
                    pixels[j + 2] = int(pixels[j + 2] * (1 - alpha) + tone[0] * alpha)


class FireworkField:
    """Explosões modeladas por arrasto, gravidade e trilhas de emissão."""

    def __init__(self, layout):
        self.height = layout.height
        self.scale = layout.firework_scale
        rng = Random(22107)
        self.shells = []
        colors = tuple(tuple(int(code[i:i + 2], 16) / 255 for i in (1, 3, 5))
                       for code in FIRE_COLORS)
        for number, (start, x, y, radius, power, count) in enumerate(SHELLS):
            if layout.shell_heights:
                y = layout.shell_heights[number]
            trajectories = []
            rotation = rng.uniform(0, 2 * pi)
            for ray in range(count):
                outer = ray < count * 0.69
                section = ray / (count * 0.69) if outer else (ray - count * 0.69) / (count * 0.31)
                angle = rotation + section * 2 * pi + rng.uniform(-0.055, 0.055)
                speed = radius * rng.uniform(0.64, 1.55) * (1 if outer else 0.52) * self.scale
                vx, vy = cos(angle) * speed, sin(angle) * speed * (0.86 + number % 3 * 0.07)
                tint = colors[(number + rng.choice((0, 0, 1, 2, 3, 5))) % len(colors)]
                life = rng.uniform(0.69, 1.75) * (1 if outer else 0.77)
                thickness = rng.uniform(1.25, 3.45) * (1 if outer else 0.80)
                drag = rng.uniform(0.50, 1.25)
                flicker = rng.uniform(0, 2 * pi)
                tail = rng.uniform(0.13, 0.36) * (1 if outer else 0.68)
                trajectories.append((vx, vy, tint, life, thickness, drag, flicker, tail))
            self.shells.append((start, x, y, power, trajectories))

    def _position(self, x, y, vx, vy, drag, time):
        motion = -expm1(-drag * time) / drag
        return Point(x + vx * motion + 19 * time * time * self.scale,
                     self.height - (y + vy * motion + 145 * time * time * self.scale))

    def draw(self, raster, time):
        raster.additive(True)
        for start, x, y, power, rays in self.shells:
            age = time - start
            if -0.36 <= age < 0:
                fall = (-age / 0.36)**1.32
                top = y + fall * 320 * self.scale
                head = (Point * 2)(Point(x + fall * 43, self.height - top),
                                    Point(x + fall * 43 + 3, self.height - top - 40))
                raster.segments(head, 2.8, (0.91, 0.72, 0.96), power * 0.72)
                continue
            if not 0 <= age < 2.05:
                continue
            core = (1 - smooth(0.00, 0.27, age)) * power
            if core > 0:
                raster.haze(x, y, (83 + age * 90) * self.scale, PINK, core * 0.44)
                raster.haze(x, y, (24 + age * 100) * self.scale, LILAC, core * 0.55)
            flash = (1 - smooth(0.03, 0.31, age)) * power
            bloom = 0.22 * smooth(0.06, 0.31, age) * (1 - smooth(0.45, 1.5, age))
            if flash + bloom > 0.01:
                raster.haze(x + age * 10, y + age * 55, (185 + age * 65) * self.scale,
                            VIOLET if power > 0.7 else MAGENTA, flash * 0.27 + bloom * 1.2)
            for vx, vy, tint, life, width, drag, flicker, tail in rays:
                if age > life + tail:
                    continue
                last = None
                for part in (3, 2, 1, 0):
                    elapsed = max(0, age - part * tail / 3)
                    current = self._position(x, y, vx, vy, drag, elapsed)
                    if last is not None and elapsed > 0:
                        glow = (1 - smooth(life * 0.27, life, elapsed)) * power
                        if glow > 0:
                            points = (Point * 2)(last, current)
                            strength = min(1.0, glow * (0.50 + (3 - part) * 0.26))
                            raster.segments(points, width * (0.74 + (3 - part) * 0.16),
                                            tint, strength)
                            if part == 0 and sin(age * 44 + flicker) > -0.40:
                                head = (Point * 2)(current, Point(current.x + 0.7, current.y))
                                raster.segments(head, width * 2.25, (0.99, 0.84, 0.98),
                                                strength * 0.95)
                    last = current
        raster.additive(False)


class AsciiProjection:
    """Cada célula preserva a cor amostrada e recebe um glifo pela luminância."""

    def __init__(self, canvas, layout, signature_cells):
        self.canvas = canvas
        size = 16
        self.font, glyphs = canvas._font(size, True)
        self.ramp = [(ct.c_uint16 * 1)(glyphs[ord(char) - 32]) for char in RAMP]
        self.cells = []
        rng = Random(2027)
        reveal_center = 965 * layout.height / HEIGHT
        reveal_radius = 1180 * layout.height / HEIGHT
        for row in range(layout.rows):
            for col in range(COLS):
                x = col * CELL_W
                y = row * CELL_H
                start = (row * 4 * SOURCE_W + col * 3) * 4
                offsets = tuple(start + dy * SOURCE_W * 4 + dx * 4
                                for dy in range(4) for dx in range(3))
                glyph = Point(x + (CELL_W - canvas.advance(size)) / 2,
                              layout.height - y - CELL_H * 0.84)
                arrival = ((x - 540) / 760)**2 + ((y - reveal_center) / reveal_radius)**2
                # Alguns glifos da assinatura variam na rampa sem deslocar seus traços.
                shift = 0
                if signature_cells.get(row * COLS + col, 0) >= 0.20 and rng.random() < 0.18:
                    shift = rng.choice((-1, 1))
                scramble_at = SIGNATURE_AT + abs(col - COLS / 2) * 0.0035 + 0.18
                self.cells.append((offsets, glyph, arrival, shift, scramble_at))

    def draw(self, pixels, time, opacity):
        canvas = self.canvas
        progress = smooth(SCENE_AT, FULL_SCENE, time)
        divider = 12 * 255
        for offsets, glyph, arrival, shift, scramble_at in self.cells:
            if opacity < 1:
                local = smooth(arrival * 0.50, 0.48 + arrival * 0.45, progress)
            else:
                local = 1
            if local <= 0:
                continue

            red = green = blue = peak = 0
            peak_rgb = (0, 0, 0)
            for i in offsets:
                b, g, r = pixels[i], pixels[i + 1], pixels[i + 2]
                blue += b
                green += g
                red += r
                energy = 2 * r + 6 * g + b
                if energy > peak:
                    peak = energy
                    peak_rgb = (r, g, b)
            # A média RGB retém o tom da célula. O pico preserva o brilho de
            # trilhas que atravessam apenas uma fração da área amostrada.
            luminance = (2 * red + 6 * green + blue) / 108
            brightness = luminance * 0.61 + peak / 9 * 0.39
            if brightness < 11:
                continue
            index = min(len(self.ramp) - 1, int((brightness - 10) * 0.103))
            if shift and time >= scramble_at:
                index += shift if 0 <= index + shift < len(self.ramp) else -shift
            red = red * 0.64 + peak_rgb[0] * 4.32
            green = green * 0.64 + peak_rgb[1] * 4.32
            blue = blue * 0.64 + peak_rgb[2] * 4.32
            # Exposição por célula com compressão suave dos realces, preservando o matiz.
            boost = 1 + smooth(14, 92, brightness) * 0.69
            exposure = min(boost / divider, 1 / max(red, green, blue, 1))
            canvas._fill(canvas._ctx, red * exposure, green * exposure, blue * exposure, local)
            canvas._glyphs(self.font, self.ramp[index], ct.byref(glyph), 1, canvas._ctx)


class Scene:
    def __init__(self, layout):
        self.raster = Raster(layout)
        self.sky = make_sky(self.raster, layout)
        self.exposure = Exposure(self.raster, layout)
        self.fireworks = FireworkField(layout)

    def close(self):
        self.raster.close()

    def draw(self, projection, time):
        raster = self.raster
        raster.pixels[:] = self.sky
        self.fireworks.draw(raster, time)
        self.exposure.light(raster.pixels, time)
        self.exposure.captions(raster.pixels, time)
        projection.draw(raster.pixels, time, smooth(SCENE_AT, FULL_SCENE, time))
