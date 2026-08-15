from pathlib import Path
import sys

from PIL import Image, ImageOps

DISPLAY_WIDTH = 296
DISPLAY_HEIGHT = 152


def floyd_steinberg(image):
    pixels = [[float(image.getpixel((x, y))) for x in range(image.width)] for y in range(image.height)]
    for y in range(image.height):
        for x in range(image.width):
            old = pixels[y][x]
            new = 255.0 if old >= 128.0 else 0.0
            pixels[y][x] = new
            error = old - new
            if x + 1 < image.width:
                pixels[y][x + 1] += error * 7 / 16
            if y + 1 < image.height:
                if x > 0:
                    pixels[y + 1][x - 1] += error * 3 / 16
                pixels[y + 1][x] += error * 5 / 16
                if x + 1 < image.width:
                    pixels[y + 1][x + 1] += error * 1 / 16
    return pixels


def pack_bitmap(pixels):
    data = []
    for row in pixels:
        for start in range(0, len(row), 8):
            value = 0
            for bit, pixel in enumerate(row[start:start + 8]):
                if pixel == 0.0:
                    value |= 1 << (7 - bit)
            data.append(value)
    return data


def write_header(output, data):
    lines = [
        '#pragma once',
        '#include <stdint.h>',
        '#include <pgmspace.h>',
        f'static const uint16_t BADGE_IMAGE_WIDTH = {DISPLAY_WIDTH};',
        f'static const uint16_t BADGE_IMAGE_HEIGHT = {DISPLAY_HEIGHT};',
        f'static const uint8_t BADGE_IMAGE_BLACK[{len(data)}] PROGMEM = {{',
    ]
    for start in range(0, len(data), 16):
        lines.append('  ' + ', '.join(f'0x{value:02X}' for value in data[start:start + 16]) + ',')
    lines.append('};')
    Path(output).write_text('\n'.join(lines) + '\n')


def main():
    if len(sys.argv) != 3:
        raise SystemExit('usage: python tools/convert_image.py input.jpg src/badge_image.h')
    source, output = sys.argv[1:]
    image = Image.open(source).convert('L')
    image = ImageOps.contain(image, (DISPLAY_WIDTH, DISPLAY_HEIGHT), Image.Resampling.LANCZOS)
    canvas = Image.new('L', (DISPLAY_WIDTH, DISPLAY_HEIGHT), 255)
    canvas.paste(image, ((DISPLAY_WIDTH - image.width) // 2, (DISPLAY_HEIGHT - image.height) // 2))
    write_header(output, pack_bitmap(floyd_steinberg(canvas)))


if __name__ == '__main__':
    main()
