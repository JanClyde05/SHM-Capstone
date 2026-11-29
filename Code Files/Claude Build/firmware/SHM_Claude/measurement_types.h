#pragma once
#include <stdint.h>
// Little-endian SHMRAW2; docs/DATA_FORMAT.md.
struct __attribute__((packed)) RawRecord {
    uint64_t timestampUs;     // MCU time of converter A's data-ready (falling) edge for the newest sample in the filter
    uint64_t readTimestampUs; // when the record was made; not used as sample epoch
    uint32_t sampleIndex, cycleId;
    int16_t xyz[3];          // node frame (board.h): X right, Y up, Z out of the front; 8134.7 counts per g nominal
    uint8_t sensorId, flags; // sensor 1..3 = A, B, C; flag bit0 = a converter sample of this block was beyond 3 g
};
static_assert(sizeof(RawRecord) == 32, "RawRecord schema changed");
struct __attribute__((packed)) RawHeader {
    char magic[8];
    uint32_t schema, recordBytes;
    uint64_t startUs;
    uint32_t durationS, sensors;
};
static_assert(sizeof(RawHeader) == 32, "RawHeader schema changed");
