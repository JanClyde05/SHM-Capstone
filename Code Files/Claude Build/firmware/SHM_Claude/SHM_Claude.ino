/*
 * SHM-Capstone, Claude Build boards (three ADXL335 + three ADS131M04 + ESP32-S3-WROOM-1-N16R8).
 * Module orchestration lives in app.cpp; subsystem logic lives in the adjacent .cpp/.h files so the Arduino IDE
 * can compile the sketch folder. Board choice: config.h (SHM_BOARD_EPDC).
 */

#include "app.h"

void setup() {
    appInit();
}

void loop() {
    appUpdate();
}
