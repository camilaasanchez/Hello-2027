"""Renderiza a V2 sem alterar os arquivos ou vídeos da primeira versão."""

import argparse
import ctypes as ct
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))

from animation import Animation as Editor, Canvas, bind
from config import BACKGROUND, FPS, FRAME_COUNT, PREVIEW_SCALE, RenderSize, smooth
from main import OUTPUT, build_encoder
from scene import AsciiProjection, FULL_SCENE, SCENE_AT, SIGNATURE_AT, Scene
from signature import Signature

KEY_TIMES = (2.4, 5.12, 6.20, 6.75, 7.45, 8.35, 9.16, 9.90)


class Reel:
    def __init__(self, size):
        self.canvas = Canvas(size)
        self.scene = Scene()
        self.signature = Signature(self.canvas)
        self.projection = AsciiProjection(self.canvas, self.signature.width)
        cg = ct.CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
        self.set_alpha = bind(cg, "CGContextSetAlpha", None, ct.c_void_p, ct.c_double)

    def close(self):
        self.scene.close()
        self.signature.close()
        self.canvas.close()

    def draw(self, time):
        canvas = self.canvas
        canvas.rect(0, 0, 1080, 1920, BACKGROUND)
        visibility = 1 - smooth(SCENE_AT, FULL_SCENE - 0.08, time)
        if visibility > 0:
            self.set_alpha(canvas._ctx, visibility)
            Editor._brand(canvas)
            Editor._editor(canvas, time, 1)
            Editor._terminal(canvas, time, 1)
            self.set_alpha(canvas._ctx, 1)
        if time >= SCENE_AT:
            self.scene.draw(self.projection, time)
        if time >= SIGNATURE_AT:
            self.signature.draw()
        return canvas.pixels


def write_keyframes(directory):
    """Monta uma folha PPM de quadros a 25% da resolução final."""
    directory.mkdir(parents=True, exist_ok=True)
    size = RenderSize(0.25)
    reel = Reel(size)
    pixels = []
    try:
        for time in KEY_TIMES:
            bgra = reel.draw(time)
            rgb = bytearray(size.width * size.height * 3)
            for index, channel in enumerate((2, 1, 0)):
                rgb[index::3] = bgra[channel::4]
            pixels.append(rgb)
    finally:
        reel.close()
    width = size.width * 4
    height = size.height * 2
    with (directory / "hello-2027-v2-quadros.ppm").open("wb") as target:
        target.write(f"P6\n{width} {height}\n255\n".encode("ascii"))
        stride = size.width * 3
        for start in (0, 4):
            for row in range(size.height):
                for frame in pixels[start:start + 4]:
                    target.write(frame[row * stride:(row + 1) * stride])


def export(encoder, destination, size):
    reel = Reel(size)
    try:
        with TemporaryDirectory(prefix=".render-v2-", dir=destination.parent) as scratch:
            staged = Path(scratch) / destination.name
            args = [str(encoder), str(staged), str(size.width), str(size.height),
                    str(FPS), str(FRAME_COUNT)]
            with subprocess.Popen(args, stdin=subprocess.PIPE) as process:
                try:
                    for frame in range(FRAME_COUNT):
                        process.stdin.write(reel.draw(frame / FPS))
                    process.stdin.close()
                except BrokenPipeError as error:
                    raise RuntimeError(f"O codificador encerrou com status {process.wait()}.") from error
                except BaseException:
                    process.kill()
                    raise
                if process.wait() != 0:
                    raise RuntimeError("Falha na codificação da V2.")
            staged.replace(destination)
    finally:
        reel.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", default="all", choices=("all", "preview", "final"))
    parser.add_argument("--keyframes", type=Path, help="gera apenas os quadros de teste em PPM")
    args = parser.parse_args()
    if args.keyframes:
        write_keyframes(args.keyframes)
        return

    with TemporaryDirectory(prefix="hello-2027-v2-") as scratch:
        encoder = build_encoder(Path(scratch))
        OUTPUT.mkdir(exist_ok=True)
        for mode, scale, filename in (
            ("preview", PREVIEW_SCALE, "hello-2027-v2-assinatura-preview.mp4"),
            ("final", 1, "hello-2027-v2-assinatura.mp4"),
        ):
            if args.mode in ("all", mode):
                size = RenderSize(scale)
                destination = OUTPUT / filename
                print(f"Renderizando {size.width} × {size.height} → {filename}", flush=True)
                export(encoder, destination, size)
                print(f"Concluído: {destination}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(f"Falha na exportação: {error}")
