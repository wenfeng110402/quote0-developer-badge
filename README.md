# Quote/0 Developer Badge

Firmware project for the Quote/0 developer badge based on an ESP32-C3 and a 2.66-inch three-color e-paper display.

## Hardware

- MCU: ESP32-C3 DevKitM-1
- Display: GDEY0266Z90, SSD1680 controller, 2.66-inch black/white/red panel
- Display resolution: 152 x 296 pixels
- Display library: GxEPD2 1.6.9
- Display driver: `GxEPD2_266c`
- Framework: Arduino on PlatformIO
- Serial monitor speed: 115200 baud
- Custom font source: `Orbix-Regular.ttf`, rasterized on the host computer

## Confirmed GPIO Map

| GPIO | Function | Direction | Notes |
| --- | --- | --- | --- |
| GPIO0 | VBUS detect | Input | High means USB or external power is present. |
| GPIO1 | Battery voltage sample | Input / ADC | Uses the board's internal 50% / 50% resistor divider. |
| GPIO3 | E-paper BUSY | Input | Display busy-state signal. |
| GPIO4 | E-paper RESET | Output | Display hardware reset. |
| GPIO5 | E-paper DC | Output | Selects command or data during SPI transfers. |
| GPIO6 | E-paper CS | Output | Display chip select. |
| GPIO7 | E-paper MOSI | Output | Display SPI data. |
| GPIO10 | E-paper CLK | Output | Display SPI clock. |
| GPIO20 | E-paper VIN | Output | Display power control; set HIGH before display use. |

The display has no MISO connection. The firmware therefore initializes SPI with `SCK=10`, `MISO=-1`, `MOSI=7`, and `SS=6`.

## Current Display Test

`src/main.cpp` currently displays a text-only personal-card bitmap generated from Orbix:

1. Enable display power on GPIO20.
2. Initialize SPI with the confirmed GPIO map.
3. Initialize `GxEPD2_266c`.
4. Perform a full-window white refresh.
5. Draw the pre-rasterized `/PROFILE` label in Orbix.
6. Draw the large left-aligned Chinese name `叶文峰`.
7. Draw the footer `15Years | Full Stack`.
8. Draw the `X.ss02` glyph at the bottom right.
9. Put the display into hibernation and disable display power.

The current template intentionally does not display an image. The optional image pipeline remains available: `tools/convert_image.py` converts an input image to grayscale, scales it proportionally into 296 x 152 pixels, centers it, and applies Floyd-Steinberg error-diffusion dithering.

Regenerate the image resource with:

```sh
python tools/convert_image.py cret.JPG src/badge_image.h
```

This display test must remain stable before adding networking, configuration storage, or power-management features.

The card bitmap converter is run with:

```sh
python tools/convert_card.py Orbix-Regular.ttf src/profile_card.h
```

The ESP32 does not perform font layout or font rasterization. This avoids distortion on the low-resolution e-paper panel.

The Chinese name is rasterized with macOS `STHeiti Medium.ttc` before being stored in `src/profile_card.h`.

## Build

The PlatformIO environment is `esp32-c3-devkitm-1` and the monitor speed is 115200 baud. Close the serial monitor before uploading so it does not hold the USB port.

## Project Goal

The immediate goal is a reliable, repeatable e-paper refresh using the confirmed board wiring. The next goal is to render a local badge template or bitmap. Network synchronization, configuration storage, battery management, and deep sleep come only after the display path is stable.