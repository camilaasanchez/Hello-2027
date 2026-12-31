"""Cena luminosa procedural e conversão colorida para uma grade ASCII."""

import ctypes as ct
from functools import lru_cache
from math import cos, exp, expm1, pi, sin
from random import Random

from animation import Canvas, Point, bind
from config import (
    LAVENDER, LILAC, MAGENTA, PINK, VIOLET, RenderSize, smooth,
)

COLS, ROWS = 120, 160
CELL_W, CELL_H = 9, 12
SOURCE_W, SOURCE_H = 360, 640
# A rampa alterna glifos com áreas de tinta crescentes em Menlo Bold.
RAMP = "li71JYCX80QWBM"
FIRE_COLORS = (LILAC, LAVENDER, PINK, MAGENTA, "#9E69EA", "#E0B8F7", "#F8D9EE")
SCENE_AT = 5.25
FULL_SCENE = 5.97
SIGNATURE_AT = 5.98
SIGNATURE_BASELINE = 1185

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
def atmosphere_noise(seed, step):
    """Campo de ruído com interpolação suave amostrado em resolução de cena."""
    rng = Random(seed)
    field = [
        [rng.random() for _ in range(SOURCE_W // step + 2)]
        for _ in range(SOURCE_H // step + 2)
    ]
    xs = [(x // step, smooth(0, step, x % step)) for x in range(SOURCE_W)]
    values = []
    for y in range(SOURCE_H):
        row, v = y // step, smooth(0, step, y % step)
        a, b = field[row], field[row + 1]
        blend = [top * (1 - v) + bottom * v for top, bottom in zip(a, b)]
        values.append([blend[x] + (blend[x + 1] - blend[x]) * u for x, u in xs])
    return values


class Raster(Canvas):
    """Bitmap intermediário independente da resolução escolhida para o MP4."""

    def __init__(self):
        super().__init__(RenderSize(1 / 3))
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


def make_sky(raster):
    """Nuvens iluminadas em vários planos, com granulação procedural."""
    noise = [atmosphere_noise(seed, step) for seed, step in ((101, 75), (202, 30), (303, 10))]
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
         [exp(-((y * 3 - cy) / sy)**2) for y in range(SOURCE_H)], opacity, tint)
        for cx, cy, sx, sy, opacity, tint in clouds
    ]
    for y in range(SOURCE_H):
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
    raster.rect(0, 0, 1080, 1920, "#000000")
    raster.text(text, x, baseline, size, "#FFFFFF", bold=True)
    return bytes(raster.pixels[2::4])


def grid_mask(source):
    """Cobertura por célula usada apenas para a tipografia pequena em ASCII."""
    coverage = []
    for row in range(ROWS):
        for col in range(COLS):
            start = row * 4 * SOURCE_W + col * 3
            strength = sum(source[start + dy * SOURCE_W + dx]
                           for dy in range(4) for dx in range(3))
            coverage.append(strength / (12 * 255))
    return coverage


class Exposure:
    """O ano funciona como um relevo de luz dentro da cena raster."""

    def __init__(self, raster):
        year_size = 357
        year_x = (1080 - 4 * raster.advance(year_size)) / 2
        year = mask(raster, "2027", year_x, 1083, year_size)
        self.year = []
        for y in range(250, 367):
            for x in range(29, 331):
                i = y * SOURCE_W + x
                strength = year[i] / 255
                if strength:
                    rim = strength * (1 - min(year[i - 2], year[i + 2],
                                              year[i - 2 * SOURCE_W], year[i + 2 * SOURCE_W]) / 255)
                    self.year.append((i * 4, x, y, strength, rim))

        text, size = "Hello,", 78
        x = (1080 - len(text) * raster.advance(size)) / 2
        caption = grid_mask(mask(raster, text, x, 752, size))

        rng = Random(2041)
        self.grain = [rng.random() for _ in range(SOURCE_W * SOURCE_H)]
        self.veins = atmosphere_noise(731, 19)
        self.caption_cells = [(index, coverage) for index, coverage in enumerate(caption)
                              if coverage > 0]

    def light(self, pixels, time):
        if time < 6.44:
            return
        for i, x, y, body, rim in self.year:
            phase = 6.44 + x * 0.0038 + (y - 250) * 0.0022
            painted = smooth(phase, phase + 0.75, time)
            if painted == 0:
                continue
            grit = self.grain[i // 4]
            vein = self.veins[y][x]
            light = body * (0.45 + grit * 0.17 + vein * 0.44) + rim * 0.43
            # Faixas de tom dão volume aos traços expostos.
            angle = (y - 250) / 117
            red = min(255, int(pixels[i + 2] * 0.81 + light * (197 + angle * 43)))
            green = min(255, int(pixels[i + 1] * 0.76 + light * (170 - angle * 42)))
            blue = min(255, int(pixels[i] * 0.82 + light * (241 - angle * 38)))
            keep = 1 - painted
            pixels[i] = int(pixels[i] * keep + blue * painted)
            pixels[i + 1] = int(pixels[i + 1] * keep + green * painted)
            pixels[i + 2] = int(pixels[i + 2] * keep + red * painted)

    def caption(self, pixels, time):
        for index, strength in self.caption_cells:
            row, col = divmod(index, COLS)
            delay = abs(col - COLS / 2) * 0.0035
            mix = smooth(6.57 + delay, 7.20 + delay, time)
            if mix <= 0:
                continue
            tone = (244, 209, 255)
            alpha = min(1, strength * 1.34) * mix * 0.91
            for y in range(row * 4, row * 4 + 4):
                i = (y * SOURCE_W + col * 3) * 4
                for j in range(i, i + 12, 4):
                    pixels[j] = int(pixels[j] * (1 - alpha) + tone[2] * alpha)
                    pixels[j + 1] = int(pixels[j + 1] * (1 - alpha) + tone[1] * alpha)
                    pixels[j + 2] = int(pixels[j + 2] * (1 - alpha) + tone[0] * alpha)


class FireworkField:
    """Explosões modeladas por arrasto, gravidade e trilhas de emissão."""

    def __init__(self):
        rng = Random(22107)
        self.shells = []
        colors = tuple(tuple(int(code[i:i + 2], 16) / 255 for i in (1, 3, 5))
                       for code in FIRE_COLORS)
        for number, (start, x, y, radius, power, count) in enumerate(SHELLS):
            trajectories = []
            rotation = rng.uniform(0, 2 * pi)
            for ray in range(count):
                outer = ray < count * 0.69
                section = ray / (count * 0.69) if outer else (ray - count * 0.69) / (count * 0.31)
                angle = rotation + section * 2 * pi + rng.uniform(-0.055, 0.055)
                speed = radius * rng.uniform(0.64, 1.55) * (1 if outer else 0.52)
                vx, vy = cos(angle) * speed, sin(angle) * speed * (0.86 + number % 3 * 0.07)
                tint = colors[(number + rng.choice((0, 0, 1, 2, 3, 5))) % len(colors)]
                life = rng.uniform(0.69, 1.75) * (1 if outer else 0.77)
                thickness = rng.uniform(1.25, 3.45) * (1 if outer else 0.80)
                drag = rng.uniform(0.50, 1.25)
                flicker = rng.uniform(0, 2 * pi)
                tail = rng.uniform(0.13, 0.36) * (1 if outer else 0.68)
                trajectories.append((vx, vy, tint, life, thickness, drag, flicker, tail))
            self.shells.append((start, x, y, power, trajectories))

    @staticmethod
    def _position(x, y, vx, vy, drag, time):
        motion = -expm1(-drag * time) / drag
        return Point(x + vx * motion + 19 * time * time,
                     1920 - (y + vy * motion + 145 * time * time))

    def draw(self, raster, time):
        raster.additive(True)
        for start, x, y, power, rays in self.shells:
            age = time - start
            if -0.36 <= age < 0:
                fall = (-age / 0.36)**1.32
                top = y + fall * 320
                head = (Point * 2)(Point(x + fall * 43, 1920 - top),
                                    Point(x + fall * 43 + 3, 1920 - top - 40))
                raster.segments(head, 2.8, (0.91, 0.72, 0.96), power * 0.72)
                continue
            if not 0 <= age < 2.05:
                continue
            core = (1 - smooth(0.00, 0.27, age)) * power
            if core > 0:
                raster.haze(x, y, 83 + age * 90, PINK, core * 0.44)
                raster.haze(x, y, 24 + age * 100, LILAC, core * 0.55)
            flash = (1 - smooth(0.03, 0.31, age)) * power
            bloom = 0.22 * smooth(0.06, 0.31, age) * (1 - smooth(0.45, 1.5, age))
            if flash + bloom > 0.01:
                raster.haze(x + age * 10, y + age * 55, 185 + age * 65,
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

    def __init__(self, canvas, signature_width):
        self.canvas = canvas
        size = 16
        self.font, glyphs = canvas._font(size, True)
        self.ramp = [(ct.c_uint16 * 1)(glyphs[ord(char) - 32]) for char in RAMP]
        self.cells = []
        for row in range(ROWS):
            for col in range(COLS):
                x = col * CELL_W
                y = row * CELL_H
                start = (row * 4 * SOURCE_W + col * 3) * 4
                offsets = tuple(start + dy * SOURCE_W * 4 + dx * 4
                                for dy in range(4) for dx in range(3))
                glyph = Point(x + (CELL_W - canvas.advance(size)) / 2,
                              1920 - y - CELL_H * 0.84)
                arrival = ((x - 540) / 760)**2 + ((y - 965) / 1180)**2
                # A área central fica livre, com uma transição suave só na borda externa.
                horizontal = abs(x + CELL_W / 2 - 540)
                vertical = abs(y + CELL_H / 2 - (SIGNATURE_BASELINE - 13))
                half_width = signature_width / 2 + 30
                keep_clear = (1 - smooth(half_width, half_width + 54, horizontal)) * (
                    1 - smooth(39, 70, vertical))
                self.cells.append((offsets, glyph, arrival, keep_clear))

    def draw(self, pixels, time, opacity):
        canvas = self.canvas
        progress = smooth(SCENE_AT, FULL_SCENE, time)
        divider = 12 * 255
        clearance = smooth(SIGNATURE_AT - 0.22, SIGNATURE_AT, time)
        for offsets, glyph, arrival, keep_clear in self.cells:
            if opacity < 1:
                local = smooth(arrival * 0.50, 0.48 + arrival * 0.45, progress)
            else:
                local = 1
            local *= 1 - clearance * keep_clear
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
            red = red * 0.64 + peak_rgb[0] * 4.32
            green = green * 0.64 + peak_rgb[1] * 4.32
            blue = blue * 0.64 + peak_rgb[2] * 4.32
            # Exposição por célula com compressão suave dos realces, preservando o matiz.
            boost = 1 + smooth(14, 92, brightness) * 0.69
            exposure = min(boost / divider, 1 / max(red, green, blue, 1))
            canvas._fill(canvas._ctx, red * exposure, green * exposure, blue * exposure, local)
            canvas._glyphs(self.font, self.ramp[index], ct.byref(glyph), 1, canvas._ctx)


class Scene:
    def __init__(self):
        self.raster = Raster()
        self.sky = make_sky(self.raster)
        self.exposure = Exposure(self.raster)
        self.fireworks = FireworkField()

    def close(self):
        self.raster.close()

    def draw(self, projection, time):
        raster = self.raster
        raster.pixels[:] = self.sky
        self.fireworks.draw(raster, time)
        self.exposure.light(raster.pixels, time)
        self.exposure.caption(raster.pixels, time)
        projection.draw(raster.pixels, time, smooth(SCENE_AT, FULL_SCENE, time))
