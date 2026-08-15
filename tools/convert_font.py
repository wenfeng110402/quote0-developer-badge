from pathlib import Path
import sys

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

FONT_SIZE = 28
FIRST_CHAR = 32
LAST_CHAR = 126
STYLE_CHAR = 0xE000


def make_ss02_font(source):
    font = TTFont(source)
    for table in font['cmap'].tables:
        if table.isUnicode():
            table.cmap[STYLE_CHAR] = 'X.ss02'
            break
    temporary = Path(source).with_suffix('.ss02.ttf')
    font.save(temporary)
    return temporary


def render_glyph(font, character, features=None):
    if features:
        bbox = font.getbbox(character, anchor='ls', features=features)
    else:
        bbox = font.getbbox(character, anchor='ls')
    left, top, right, bottom = bbox
    width = max(0, right - left)
    height = max(0, bottom - top)
    bitmap = Image.new('1', (max(1, width), max(1, height)), 0)
    draw = ImageDraw.Draw(bitmap)
    if features:
        draw.text((-left, -top), character, font=font, fill=1, anchor='ls', features=features)
    else:
        draw.text((-left, -top), character, font=font, fill=1, anchor='ls')
    return bitmap, left, top


def pack_bitmap(bitmap):
    data = []
    for y in range(bitmap.height):
        for x in range(0, bitmap.width, 8):
            value = 0
            for bit in range(8):
                if x + bit < bitmap.width and bitmap.getpixel((x + bit, y)):
                    value |= 1 << (7 - bit)
            data.append(value)
    return data


def write_font(output, bitmap_data, glyphs):
    lines = [
        '#pragma once',
        '#include <stdint.h>',
        '#include <gfxfont.h>',
        '',
        'static const uint8_t OrbixBitmap[] PROGMEM = {',
    ]
    for start in range(0, len(bitmap_data), 16):
        lines.append('  ' + ', '.join(f'0x{value:02X}' for value in bitmap_data[start:start + 16]) + ',')
    lines.extend(['};', '', 'static const GFXglyph OrbixGlyphs[] PROGMEM = {'])
    for glyph in glyphs:
        lines.append('  {' + ', '.join(str(value) for value in glyph) + '},')
    lines.extend([
        '};', '',
        f'static const GFXfont OrbixFont PROGMEM = {{',
        '  (uint8_t *)OrbixBitmap,',
        '  (GFXglyph *)OrbixGlyphs,',
        f'  {FIRST_CHAR}, {LAST_CHAR}, {FONT_SIZE + 4}',
        '};',
    ])
    Path(output).write_text('\n'.join(lines) + '\n')


def main():
    if len(sys.argv) != 3:
        raise SystemExit('usage: python tools/convert_font.py Orbix-Regular.ttf src/orbix_font.h')
    source, output = sys.argv[1:]
    style_font_path = make_ss02_font(source)
    try:
        normal_font = ImageFont.truetype(source, FONT_SIZE)
        style_font = ImageFont.truetype(style_font_path, FONT_SIZE)
        bitmap_data = []
        glyphs = []
        for codepoint in range(FIRST_CHAR, LAST_CHAR + 1):
            character = chr(codepoint)
            features = []
            render_font = normal_font
            render_character = character
            if character == 'X':
                render_font = style_font
                render_character = chr(STYLE_CHAR)
                features = []
            bitmap, x_offset, y_offset = render_glyph(render_font, render_character, features)
            offset = len(bitmap_data)
            bitmap_data.extend(pack_bitmap(bitmap))
            advance = round(normal_font.getlength(character))
            glyphs.append((offset, bitmap.width, bitmap.height, advance, x_offset, y_offset))
        write_font(output, bitmap_data, glyphs)
    finally:
        style_font_path.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
