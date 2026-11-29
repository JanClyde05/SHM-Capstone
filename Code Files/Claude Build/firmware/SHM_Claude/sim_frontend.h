#pragma once
#include <Arduino.h>
// Stand-in for the three converters when SHM_SIMULATED_FRONTEND is defined (config.h): the same functions that
// ads131m04.cpp provides, fed by a made-up signal instead of SPI. See sim_frontend.cpp for what the signal is.
void simSetLevel(float factor);          // 1 = the vibration levels of the table, 0 = sensor noise only
void simSetTone(float hz, float mg);     // a steady tone on every axis, 0 mg to switch it off
bool simSetPose(const String &pose);     // which node axis points up: +X -X +Y -Y +Z -Z
String simDescribe();
