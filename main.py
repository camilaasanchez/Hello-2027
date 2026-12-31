"""Renderiza Hello 2027 quadro a quadro e exporta MP4/H.264 no macOS."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from animation import Animation, Canvas
from config import FPS, FRAME_COUNT, PREVIEW_SCALE, RenderSize

OUTPUT = Path(__file__).resolve().parent / "output"

# Adaptador de transporte e codificação. O Swift recebe bitmaps prontos do Python.
AVFOUNDATION_ENCODER = """
import AVFoundation
import CoreVideo
import Foundation

struct EncodeError: LocalizedError {
    let message: String
    init(_ message: String) { self.message = message }
    var errorDescription: String? { message }
}

func encode() throws {
    let args = CommandLine.arguments
    let url = URL(fileURLWithPath: args[1])
    let width = Int(args[2])!
    let height = Int(args[3])!
    let fps = Int32(args[4])!
    let count = Int(args[5])!
    let writer = try AVAssetWriter(outputURL: url, fileType: .mp4)
    writer.shouldOptimizeForNetworkUse = true
    let input = AVAssetWriterInput(mediaType: .video, outputSettings: [
        AVVideoCodecKey: AVVideoCodecType.h264,
        AVVideoWidthKey: width,
        AVVideoHeightKey: height,
        AVVideoColorPropertiesKey: [
            AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2,
            AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2,
            AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2
        ],
        AVVideoCompressionPropertiesKey: [
            AVVideoAverageBitRateKey: width >= 1080 ? 9_000_000 : 3_000_000,
            AVVideoExpectedSourceFrameRateKey: fps,
            AVVideoMaxKeyFrameIntervalKey: fps,
            AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel
        ]
    ])
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input,
        sourcePixelBufferAttributes: [
            kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
            kCVPixelBufferWidthKey as String: width,
            kCVPixelBufferHeightKey as String: height
        ])
    guard writer.canAdd(input) else { throw EncodeError("Entrada H.264 indisponível.") }
    writer.add(input)
    guard writer.startWriting() else { throw writer.error ?? EncodeError("Falha ao iniciar MP4.") }
    writer.startSession(atSourceTime: .zero)

    let rowBytes = width * 4
    let frameBytes = rowBytes * height
    let stdin = FileHandle.standardInput
    for index in 0..<count {
        try autoreleasepool {
            var frame = Data()
            frame.reserveCapacity(frameBytes)
            while frame.count < frameBytes {
                guard let chunk = try stdin.read(upToCount: frameBytes - frame.count),
                      !chunk.isEmpty else { throw EncodeError("Quadro incompleto: \\(index).") }
                frame.append(chunk)
            }
            while !input.isReadyForMoreMediaData {
                guard writer.status == .writing else {
                    throw writer.error ?? EncodeError("Codificador interrompido.")
                }
                Thread.sleep(forTimeInterval: 0.003)
            }
            var pixelBuffer: CVPixelBuffer?
            guard let pool = adaptor.pixelBufferPool,
                  CVPixelBufferPoolCreatePixelBuffer(nil, pool, &pixelBuffer) == kCVReturnSuccess,
                  let buffer = pixelBuffer else { throw EncodeError("Falha ao alocar quadro.") }
            guard CVPixelBufferLockBaseAddress(buffer, []) == kCVReturnSuccess else {
                throw EncodeError("Falha ao acessar quadro.")
            }
            let stride = CVPixelBufferGetBytesPerRow(buffer)
            frame.withUnsafeBytes { (bytes: UnsafeRawBufferPointer) in
                let destination = CVPixelBufferGetBaseAddress(buffer)!
                for row in 0..<height {
                    destination.advanced(by: row * stride).copyMemory(
                        from: bytes.baseAddress!.advanced(by: row * rowBytes), byteCount: rowBytes)
                }
            }
            CVPixelBufferUnlockBaseAddress(buffer, [])
            guard adaptor.append(buffer, withPresentationTime: CMTime(value: Int64(index), timescale: fps)) else {
                throw writer.error ?? EncodeError("Falha ao gravar quadro \\(index).")
            }
        }
    }
    writer.endSession(atSourceTime: CMTime(value: Int64(count), timescale: fps))
    input.markAsFinished()
    let finished = DispatchSemaphore(value: 0)
    writer.finishWriting { finished.signal() }
    finished.wait()
    guard writer.status == .completed else {
        throw writer.error ?? EncodeError("Falha ao finalizar MP4.")
    }
}

do {
    try encode()
} catch {
    FileHandle.standardError.write(Data((String(describing: error) + "\\n").utf8))
    exit(1)
}
"""


def build_encoder(directory):
    swiftc = shutil.which("swiftc")
    if sys.platform != "darwin" or not swiftc:
        raise RuntimeError("A exportação requer macOS com swiftc e AVFoundation disponíveis.")
    source = directory / "encode.swift"
    source.write_text(AVFOUNDATION_ENCODER, encoding="utf-8")
    binary = directory / "encode"
    subprocess.run([swiftc, "-O", "-module-cache-path", str(directory / "module-cache"),
                    str(source), "-o", str(binary)], check=True)
    return binary


def render(binary, destination, size):
    animation = Animation()
    canvas = Canvas(size)
    try:
        # O arquivo de destino só é substituído após a codificação completa.
        with TemporaryDirectory(prefix=".render-", dir=destination.parent) as scratch:
            staged = Path(scratch) / destination.name
            command = [str(binary), str(staged), str(size.width), str(size.height),
                       str(FPS), str(FRAME_COUNT)]
            with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
                try:
                    for index in range(FRAME_COUNT):
                        animation.draw(canvas, index / FPS)
                        encoder.stdin.write(canvas.pixels)
                    encoder.stdin.close()
                except BrokenPipeError as error:
                    raise RuntimeError(f"O codificador encerrou com status {encoder.wait()}.") from error
                except BaseException:
                    encoder.kill()
                    raise
                if encoder.wait() != 0:
                    raise RuntimeError("O codificador encerrou com erro.")
            staged.replace(destination)
    finally:
        canvas.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=("all", "preview", "final"), default="all",
                        help="gera a prévia, a versão final ou ambas (padrão)")
    args = parser.parse_args()

    with TemporaryDirectory(prefix="hello-2027-") as scratch:
        binary = build_encoder(Path(scratch))
        OUTPUT.mkdir(exist_ok=True)
        for mode, scale, filename in (
            ("preview", PREVIEW_SCALE, "hello-2027-preview.mp4"),
            ("final", 1, "hello-2027.mp4"),
        ):
            if args.mode in ("all", mode):
                size = RenderSize(scale)
                print(f"Renderizando {size.width}×{size.height} → {filename}", flush=True)
                render(binary, OUTPUT / filename, size)
                print(f"Concluído: {OUTPUT / filename}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(f"Falha na exportação: {error}")
