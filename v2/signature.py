"""Assinatura convencional desenhada na resolução do vídeo, fora da grade ASCII."""

import ctypes as ct

from animation import Point, Size, bind, rgb_values
from config import HEIGHT, LILAC, WIDTH
from scene import SIGNATURE_BASELINE

TEXT = "@techwithcamila"
SIZE = 42
FONT_PATH = b"/System/Library/Fonts/SFNSMono.ttf"
FONT_NAME = b".SFNSMono-Semibold"


def load_semibold(core_text, cf):
    """Lê o descritor semibold da família monoespaçada do sistema."""
    pointer = ct.c_void_p
    file_url = bind(cf, "CFURLCreateFromFileSystemRepresentation", pointer, pointer,
                    ct.c_char_p, ct.c_long, ct.c_bool)
    descriptors_from_url = bind(core_text, "CTFontManagerCreateFontDescriptorsFromURL",
                                pointer, pointer)
    length = bind(cf, "CFArrayGetCount", ct.c_long, pointer)
    descriptor_at = bind(cf, "CFArrayGetValueAtIndex", pointer, pointer, ct.c_long)
    create = bind(core_text, "CTFontCreateWithFontDescriptor", pointer, pointer, ct.c_double, pointer)
    copy_name = bind(core_text, "CTFontCopyPostScriptName", pointer, pointer)
    read_name = bind(cf, "CFStringGetCString", ct.c_bool,
                     pointer, pointer, ct.c_long, ct.c_uint32)
    release = bind(cf, "CFRelease", None, pointer)

    url = file_url(None, FONT_PATH, len(FONT_PATH), False)
    descriptors = descriptors_from_url(url)
    release(url)
    if not descriptors:
        raise RuntimeError("Fonte monoespaçada do macOS indisponível.")
    try:
        for index in range(length(descriptors)):
            font = create(descriptor_at(descriptors, index), SIZE, None)
            name = copy_name(font)
            buffer = ct.create_string_buffer(128)
            read_name(name, buffer, len(buffer), 0x08000100)
            release(name)
            if buffer.value == FONT_NAME:
                return font
            release(font)
    finally:
        release(descriptors)
    raise RuntimeError("Peso semibold da fonte monoespaçada indisponível.")


class Signature:
    def __init__(self, canvas):
        self.canvas = canvas
        core_text = ct.CDLL("/System/Library/Frameworks/CoreText.framework/CoreText")
        cf = ct.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
        pointer = ct.c_void_p
        self.font = load_semibold(core_text, cf)

        length = len(TEXT)
        characters = (ct.c_uint16 * length)(*map(ord, TEXT))
        self.glyphs = (ct.c_uint16 * length)()
        canvas._get_glyphs(self.font, characters, self.glyphs, length)
        measure = bind(core_text, "CTFontGetAdvancesForGlyphs", ct.c_double, pointer, ct.c_uint,
                       ct.POINTER(ct.c_uint16), ct.POINTER(Size), ct.c_long)
        advances = (Size * length)()
        self.width = measure(self.font, 0, self.glyphs, advances, length)
        positions = []
        x = (WIDTH - self.width) / 2
        for advance in advances:
            positions.append(Point(x, HEIGHT - SIGNATURE_BASELINE))
            x += advance.width
        self.positions = (Point * length)(*positions)

    def close(self):
        self.canvas._release(self.font)

    def draw(self):
        canvas = self.canvas
        canvas._fill(canvas._ctx, *rgb_values(LILAC), 1)
        canvas._glyphs(self.font, self.glyphs, self.positions, len(TEXT), canvas._ctx)
