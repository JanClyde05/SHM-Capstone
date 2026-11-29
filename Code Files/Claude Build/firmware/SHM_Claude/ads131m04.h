#pragma once
#include <stdint.h>
// Three ADS131M04 converters, one per ADXL335. Facts used here are from TI's data sheet SBAS890 as kept in
// PCB Files/Claude Build/docs/datasheets/ADS131M04.pdf: SPI mode 1, 24-bit words, six words to a frame
// (status, four channels, CRC), RESET by SYNC/RESET low for 2048 clock periods or more, synchronisation by a
// shorter pulse, reset values ID 24xxh, MODE 0510h, CLOCK 0F0Eh (all channels on, OSR 1024, high resolution).
// Not yet run on hardware.

struct AdsFrame {
    int32_t counts[3]; // AIN0, AIN1, AIN2 = X, Y, Z of that accelerometer: 24-bit two's complement, +-1.2 V full scale
    uint16_t status;
    bool crcOk;
};

bool adsBeginAll();                       // clock, reset, identity and settings of all three, then synchronise
void adsStopAll();
void adsSynchronise();                    // one short pulse on every SYNC/RESET line: digital filters restart together
bool adsReadAll(AdsFrame frames[3]);      // call once after each data-ready edge; false when a converter reports a reset
void adsSelfTest(bool on);                // drives the three ADXL335 ST pins
const char *adsLastError();
uint32_t adsCrcErrors();
// Frames whose status word flagged no new data on any channel (DRDY0 to DRDY3 all zero). In step with the
// converters this stays at zero. It is a diagnostic for the first hardware: nothing is rejected on it.
uint32_t adsFramesWithoutNewData();
