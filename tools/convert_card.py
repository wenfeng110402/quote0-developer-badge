from pathlib import Path
import sys

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

WIDTH = 296
HEIGHT = 152
FONT_SIZE = 28
NAME_FONT_SIZE = 32
FOOTER_FONT_SIZE = 16
STYLE_CHAR = 0xE000
CHINESE_FONT = '/System/Library/Fonts/STHeiti Medium.ttc'


def make_ss02_font(source):
    font = TTFont(source)
    for table in font['cmap'].tables:
        if table.isUnicode():
            table.cmap[STYLE_CHAR] = 'X.ss02'
            break
    output = Path(source).with_suffix('.ss02.ttf')
    font.save(output)
    return output


def pack(bitmap):
    values = []
    for y in range(HEIGHT):
        for x in range(0, WIDTH, 8):
            value = 0
            for bit in range(8):
                if bitmap.getpixel((x + bit, y)):
                    value |= 1 << (7 - bit)
            values.append(value)
    return values


def write_header(output, values):
    lines = [
        '#pragma once',
        '#include <stdint.h>',
        '#include <pgmspace.h>',
        f'static const uint16_t PROFILE_CARD_WIDTH = {WIDTH};',
        f'static const uint16_t PROFILE_CARD_HEIGHT = {HEIGHT};',
        f'static const uint8_t PROFILE_CARD_BITMAP[{len(values)}] PROGMEM = {{',
    ]
    for start in range(0, len(values), 16):
        lines.append('  ' + ', '.join(f'0x{value:02X}' for value in values[start:start + 16]) + ',')
    lines += ['};', '']
    Path(output).write_text('\n'.join(lines))


def main():
    if len(sys.argv) != 3:
        raise SystemExit('usage: python tools/convert_card.py Orbix-Regular.ttf src/profile_card.h')
    source, output = sys.argv[1:]
    styled_path = make_ss02_font(source)
    try:
        normal = ImageFont.truetype(source, FONT_SIZE)
        chinese = ImageFont.truetype(CHINESE_FONT, NAME_FONT_SIZE)
        footer = ImageFont.truetype(source, FOOTER_FONT_SIZE)
        styled = ImageFont.truetype(styled_path, FONT_SIZE)
        card = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(card)
        draw.text((10, 8), '/PROFILE', font=normal, fill=1)
        draw.text((10, 88), '叶文峰', font=chinese, fill=1)
        draw.text((10, 128), '15Years | Full Stack', font=footer, fill=1)
        draw.text((246, 108), chr(STYLE_CHAR), font=styled, fill=1)
        write_header(output, pack(card))
    finally:
        styled_path.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
