#include <Arduino.h>
#include <SPI.h>
#include <GxEPD2_BW.h>
#include <GxEPD2_3C.h>
#include "profile_card.h"

#define GxEPD2_DISPLAY_CLASS GxEPD2_3C
#define GxEPD2_DRIVER_CLASS GxEPD2_266c
#define GxEPD2_3C_IS_GxEPD2_3C true
#define IS_GxEPD(c, x) (c##x)
#define IS_GxEPD2_3C(x) IS_GxEPD(GxEPD2_3C_IS_, x)

#if defined(ESP32)
#define MAX_DISPLAY_BUFFER_SIZE 65536ul
#define MAX_HEIGHT(EPD) (EPD::HEIGHT <= (MAX_DISPLAY_BUFFER_SIZE / 2) / (EPD::WIDTH / 8) ? EPD::HEIGHT : (MAX_DISPLAY_BUFFER_SIZE / 2) / (EPD::WIDTH / 8))

GxEPD2_DISPLAY_CLASS<GxEPD2_DRIVER_CLASS, MAX_HEIGHT(GxEPD2_DRIVER_CLASS)> display(GxEPD2_DRIVER_CLASS(/*CS=*/ 6, /*DC=*/ 5, /*RST=*/ 4, /*BUSY=*/ 3));
#endif

#define PIN_VIN 20

void setup()
{
  pinMode(PIN_VIN, OUTPUT);
  digitalWrite(PIN_VIN, HIGH);
  delay(200);

  SPI.begin(/*SCK=*/ 10, /*MISO=*/ -1, /*MOSI=*/ 7, /*SS=*/ 6);

  Serial.begin(115200);
  delay(500);
  Serial.println("INIT");

  display.init(115200);
  delay(500);
  display.setRotation(1);
  display.setFullWindow();
  display.firstPage();
  do
  {
    display.fillScreen(GxEPD_WHITE);
    display.drawBitmap(0, 0, PROFILE_CARD_BITMAP, PROFILE_CARD_WIDTH, PROFILE_CARD_HEIGHT, GxEPD_BLACK);
  }
  while (display.nextPage());
  delay(3000);
  display.hibernate();
  digitalWrite(PIN_VIN, LOW);
}

void loop()
{
  delay(1000);
}
