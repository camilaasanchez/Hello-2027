"""Linha do tempo do editor, terminal e palco, rasterizada em Python."""

import ctypes as ct
from functools import lru_cache

from config import (
    BACKGROUND, BORDER, CODE_X, CODE_Y, DEEP_PURPLE, FIREWORKS_AT,
    LAVENDER, LILAC, MAGENTA, MUTED, OUTPUT_AT, PANEL, PINK, RUN_AT,
    SETTLED_AT, TEXT, TITLE_BAR, VIOLET, WIDTH, blink, smooth,
)
from fireworks import Fireworks


class Point(ct.Structure):
    _fields_ = [("x", ct.c_double), ("y", ct.c_double)]


class Size(ct.Structure):
    _fields_ = [("width", ct.c_double), ("height", ct.c_double)]


class Rect(ct.Structure):
    _fields_ = [("origin", Point), ("size", Size)]


def bind(framework, name, result, *parameters):
    function = getattr(framework, name)
    function.restype = result
    function.argtypes = parameters
    return function


class Canvas:
    """Adaptador mínimo do CoreGraphics/CoreText com coordenadas do vídeo."""

    def __init__(self, size):
        self.height = size.logical_height
        cg, core_text, cf = [
            ct.CDLL(f"/System/Library/Frameworks/{name}.framework/{name}")
            for name in ("CoreGraphics", "CoreText", "CoreFoundation")
        ]
        ptr, scalar = ct.c_void_p, ct.c_double
        rgb = bind(cg, "CGColorSpaceCreateDeviceRGB", ptr)()
        create_bitmap = bind(cg, "CGBitmapContextCreate", ptr, ptr, ct.c_size_t,
                             ct.c_size_t, ct.c_size_t, ct.c_size_t, ptr, ct.c_uint)
        self.pixels = bytearray(size.width * size.height * 4)
        self._buffer = (ct.c_ubyte * len(self.pixels)).from_buffer(self.pixels)
        # kCGBitmapByteOrder32Little | kCGImageAlphaNoneSkipFirst -> BGRX.
        self._ctx = create_bitmap(self._buffer, size.width, size.height, 8,
                                  size.width * 4, rgb, 0x2006)
        if not self._ctx:
            raise RuntimeError("Falha ao criar o bitmap do CoreGraphics.")
        self._release_ctx = bind(cg, "CGContextRelease", None, ptr)
        self._release = bind(cf, "CFRelease", None, ptr)
        self._fill = bind(cg, "CGContextSetRGBFillColor", None, ptr, *([scalar] * 4))
        self._rect = bind(cg, "CGContextFillRect", None, ptr, Rect)
        self._add_path = bind(cg, "CGContextAddPath", None, ptr, ptr)
        self._fill_path = bind(cg, "CGContextFillPath", None, ptr)
        self._rounded_path = bind(cg, "CGPathCreateWithRoundedRect", ptr,
                                  Rect, scalar, scalar, ptr)
        self._stroke = bind(cg, "CGContextSetRGBStrokeColor", None, ptr, *([scalar] * 4))
        self._line_width = bind(cg, "CGContextSetLineWidth", None, ptr, scalar)
        self._stroke_path = bind(cg, "CGContextStrokePath", None, ptr)
        self._gradient = bind(cg, "CGGradientCreateWithColorComponents", ptr,
                              ptr, ct.POINTER(scalar), ct.POINTER(scalar), ct.c_size_t)
        self._draw_gradient = bind(cg, "CGContextDrawRadialGradient", None,
                                   ptr, ptr, Point, scalar, Point, scalar, ct.c_uint)
        self._string = bind(cf, "CFStringCreateWithCString", ptr, ptr, ct.c_char_p, ct.c_uint32)
        self._create_font = bind(core_text, "CTFontCreateWithName", ptr, ptr, scalar, ptr)
        self._get_glyphs = bind(core_text, "CTFontGetGlyphsForCharacters", ct.c_bool, ptr,
                                ct.POINTER(ct.c_uint16), ct.POINTER(ct.c_uint16), ct.c_long)
        self._glyphs = bind(core_text, "CTFontDrawGlyphs", None, ptr, ct.POINTER(ct.c_uint16),
                            ct.POINTER(Point), ct.c_size_t, ptr)
        bind(cg, "CGContextScaleCTM", None, ptr, scalar, scalar)(self._ctx, size.scale, size.scale)
        self._fonts = {}
        self.rect(0, 0, WIDTH, self.height, BACKGROUND)
        self.glow(230, 608, 640, DEEP_PURPLE, 0.13, rgb)
        self.glow(858, 1132, 780, MAGENTA, 0.075, rgb)
        self._release(rgb)
        self._background = bytes(self.pixels)

    def reset(self):
        self.pixels[:] = self._background

    def close(self):
        for font, _ in self._fonts.values():
            self._release(font)
        self._release_ctx(self._ctx)

    def glow(self, x, y, radius, color, alpha, rgb):
        r, g, b = rgb_values(color)
        stops = (ct.c_double * 3)(0, 0.40, 1)
        components = (ct.c_double * 12)(r, g, b, alpha, r, g, b, alpha * 0.45, r, g, b, 0)
        gradient = self._gradient(rgb, components, stops, 3)
        point = Point(x, self.height - y)
        self._draw_gradient(self._ctx, gradient, point, 0, point, radius, 0)
        self._release(gradient)

    def rect(self, x, y, width, height, color, alpha=1):
        self._fill(self._ctx, *rgb_values(color), alpha)
        self._rect(self._ctx, Rect(Point(x, self.height - y - height), Size(width, height)))

    def rounded(self, x, y, width, height, radius, color, alpha=1, stroke=False):
        bounds = Rect(Point(x, self.height - y - height), Size(width, height))
        path = self._rounded_path(bounds, radius, radius, None)
        self._add_path(self._ctx, path)
        if stroke:
            self._stroke(self._ctx, *rgb_values(color), alpha)
            self._line_width(self._ctx, 2)
            self._stroke_path(self._ctx)
        else:
            self._fill(self._ctx, *rgb_values(color), alpha)
            self._fill_path(self._ctx)
        self._release(path)

    def _font(self, size, bold):
        key = size, bold
        if key not in self._fonts:
            name = self._string(None, b"Menlo-Bold" if bold else b"Menlo-Regular", 0x08000100)
            font = self._create_font(name, size, None)
            self._release(name)
            characters = (ct.c_uint16 * 95)(*range(32, 127))
            glyphs = (ct.c_uint16 * 95)()
            self._get_glyphs(font, characters, glyphs, len(characters))
            self._fonts[key] = font, glyphs
        return self._fonts[key]

    @staticmethod
    def advance(size):
        return size * 0.60205  # avanço monoespaçado da Menlo

    def text(self, string, x, y, size, color, alpha=1, bold=False, tracking=0):
        if not string or alpha <= 0:
            return
        font, glyph_map = self._font(size, bold)
        glyphs = (ct.c_uint16 * len(string))(*(glyph_map[ord(char) - 32] for char in string))
        stride = self.advance(size) + tracking
        positions = (Point * len(string))(*(Point(x + i * stride, self.height - y)
                                            for i in range(len(string))))
        self._fill(self._ctx, *rgb_values(color), alpha)
        self._glyphs(font, glyphs, positions, len(string), self._ctx)

    def center(self, char, x, y, size, color, alpha=1, bold=False):
        self.text(char, x - self.advance(size) / 2, y + size * 0.34, size, color, alpha, bold)


@lru_cache
def rgb_values(color):
    return tuple(int(color[index:index + 2], 16) / 255 for index in (1, 3, 5))


WORLD = 'print("Hello, World!")'
PREFIX = 'print("Hello, '
SUFFIX = '")'
CODE_BEATS = (0.47, 0.59, 0.67, 0.74, 0.84, 0.94, 1.03, 1.16, 1.24, 1.30,
              1.38, 1.45, 1.54, 1.63, 1.74, 1.82, 1.88, 1.94, 2.01, 2.09, 2.15, 2.22)
ERASE_BEATS = (2.74, 2.83, 2.89, 2.95, 3.01, 3.07)
YEAR_BEATS = (3.20, 3.30, 3.40, 3.51, 3.62)
COMMAND = "python main.py"


def editor_state(time):
    """Retorna o texto e o índice do cursor. As aspas e o parêntese são preservados."""
    if time < ERASE_BEATS[0]:
        typed = sum(beat <= time for beat in CODE_BEATS[:len(WORLD)])
        code = WORLD[:typed]
        return code, len(code) if time < 2.62 else len(code) - len(SUFFIX)
    erased = sum(beat <= time for beat in ERASE_BEATS)
    typed = sum(beat <= time for beat in YEAR_BEATS)
    before_cursor = PREFIX + "World!"[:len("World!") - erased] + "2027!"[:typed]
    return before_cursor + SUFFIX, len(before_cursor)


class Animation:
    def __init__(self):
        self.fireworks = Fireworks()

    def draw(self, canvas, time):
        canvas.reset()
        visibility = 1 - smooth(5.58, 6.13, time)
        self._brand(canvas)
        if visibility > 0:
            self._editor(canvas, time, visibility)
            self._terminal(canvas, time, visibility)
        if time >= FIREWORKS_AT:
            self.fireworks.draw_embers(canvas, time)
            self.fireworks.draw(canvas, time)
            if time >= SETTLED_AT and blink(time, SETTLED_AT, 0.42):
                alpha = smooth(SETTLED_AT, SETTLED_AT + 0.14, time)
                canvas.rect(640, 739, 5, 31, LAVENDER, alpha * 0.95)

    @staticmethod
    def _brand(canvas):
        canvas.rounded(82, 338, 68, 50, 12, DEEP_PURPLE, 0.48)
        canvas.rounded(82, 338, 68, 50, 12, VIOLET, 0.68, stroke=True)
        canvas.text(">_", 99, 372, 25, LILAC, bold=True)
        canvas.text("TECH WITH CAMILA", 169, 373, 27, LILAC, bold=True, tracking=2.1)
        canvas.rect(82, 417, 916, 2, BORDER, 0.70)
        canvas.rect(82, 417, 65, 2, LAVENDER, 0.85)
        canvas.rect(969, 417, 29, 2, MAGENTA, 0.65)

    @staticmethod
    def _editor(canvas, time, alpha):
        x, y, width, height = 82, 548, 916, 369
        canvas.rounded(x + 5, y + 13, width, height, 23, "#06040C", alpha * 0.58)
        canvas.rounded(x, y, width, height, 23, PANEL, alpha)
        canvas.rounded(x, y, width, 70, 23, TITLE_BAR, alpha)
        canvas.rect(x + 1, y + 44, width - 2, 26, TITLE_BAR, alpha)
        canvas.rounded(x, y, width, height, 23, BORDER, alpha, stroke=True)
        canvas.rect(x + 1, y + 69, width - 2, 2, BORDER, alpha)
        canvas.rect(x + 22, y + 68, 150, 3, LAVENDER, alpha * 0.85)
        canvas.text("main.py", 112, 592, 28, TEXT, alpha, bold=True)
        active = smooth(RUN_AT - 0.17, RUN_AT, time) * (1 - smooth(RUN_AT + 0.12, RUN_AT + 0.48, time))
        canvas.rounded(865, 563, 107, 39, 8, DEEP_PURPLE, alpha * (0.24 + active * 0.65))
        canvas.rounded(865, 563, 107, 39, 8, LAVENDER, alpha * (0.20 + active * 0.56), stroke=True)
        canvas.text("> Run", 879, 590, 23, LILAC, alpha, bold=True)

        if time < RUN_AT:
            canvas.rect(x + 2, 692, width - 4, 67, DEEP_PURPLE, alpha * 0.17)
            canvas.rect(x + 2, 693, 3, 65, VIOLET, alpha * 0.70)
        canvas.rect(147, 651, 2, 222, BORDER, alpha * 0.58)
        for index in range(3):
            canvas.text(str(index + 1), 110, CODE_Y + index * 57, 24,
                        LAVENDER if index == 0 else MUTED, alpha * (0.88 if index == 0 else 0.65))

        code, cursor = editor_state(time)
        font = 47
        string_end = len(code) if not code.endswith(SUFFIX) else len(code) - 1
        segments = ((0, 5, LAVENDER), (5, 6, LILAC), (6, string_end, PINK),
                    (max(6, string_end), len(code), LILAC))
        for start, end, color in segments:
            canvas.text(code[start:end], CODE_X + start * canvas.advance(font),
                        CODE_Y, font, color, alpha, bold=True)
        changing = (0.47 <= time <= 2.10 or 2.62 <= time <= 3.68)
        if time < RUN_AT and (changing or blink(time, 0)):
            cursor_x = CODE_X + cursor * canvas.advance(font)
            canvas.rect(cursor_x - 2, CODE_Y - 38, 4, 47, LILAC, alpha * 0.94)

    @staticmethod
    def _terminal(canvas, time, alpha):
        if time < RUN_AT:
            return
        opening = smooth(RUN_AT, RUN_AT + 0.22, time)
        alpha *= opening
        x, y, width = 82, 940 + 18 * (1 - opening), 916
        height = 73 + opening * 212
        canvas.rounded(x + 5, y + 13, width, height, 23, "#06040C", alpha * 0.58)
        canvas.rounded(x, y, width, height, 23, PANEL, alpha)
        canvas.rounded(x, y, width, 66, 23, TITLE_BAR, alpha)
        canvas.rect(x + 1, y + 44, width - 2, 22, TITLE_BAR, alpha)
        canvas.rounded(x, y, width, height, 23, BORDER, alpha, stroke=True)
        canvas.rect(x + 1, y + 66, width - 2, 2, BORDER, alpha)
        canvas.text("TERMINAL", 112, y + 42, 24, LILAC, alpha, bold=True, tracking=1.6)
        if time < RUN_AT + 0.24:
            return
        canvas.text("$", 111, y + 132, 34, LAVENDER, alpha, bold=True)
        length = min(len(COMMAND), max(0, int((time - 4.29) * 28)))
        canvas.text(COMMAND[:length], 152, y + 132, 34, TEXT, alpha)
        if time < OUTPUT_AT and blink(time, RUN_AT + 0.24, 0.29):
            canvas.rect(153 + length * canvas.advance(34), y + 106, 3, 31, LILAC, alpha)
        if time >= OUTPUT_AT:
            canvas.rect(113, y + 180, 3, 49, MAGENTA, alpha * 0.82)
            canvas.text("Hello, 2027!", 134, y + 219, 51, PINK, alpha, bold=True)
