#pragma once
#include <stdint.h>
// Pin maps of the two Claude Build boards (PCB Files/Claude Build/docs/04_PINMAP_AND_BOM.md).
//   JLCPCB, schematic rev C: the three converters share one SPI bus, one clock line and one SYNC/RESET line.
//   EPDC,   schematic rev D: one SPI port, clock line and SYNC/RESET line per converter, so that each converter
//                            can be wired on the front of a two-layer board. The same SPI controller and clock
//                            source drive all three ports; the GPIO matrix fans the outputs out.
// Build for the EPDC board with SHM_BOARD_EPDC defined (Arduino IDE: add  #define SHM_BOARD_EPDC  to config.h,
// arduino-cli:  --build-property "compiler.cpp.extra_flags=-DSHM_BOARD_EPDC").
// Sensor numbering in every record: 1 = A (lower lobe), 2 = B (right wing), 3 = C (left wing), board seen from the front.
// GPIO35/36/37 belong to the module's PSRAM and GPIO19/20 to native USB on both boards.

struct AdcPort {
    int8_t sclk, mosi, miso, cs, sync, clk;
};

#if defined(SHM_BOARD_EPDC)
#define SHM_BOARD_NAME "Claude Build EPDC (rev D)"
#define SHM_HW_REV 4
constexpr bool SHM_SHARED_BUS = false;
constexpr AdcPort SHM_ADC[3] = {
    {13, 11, 12, 21, 47, 10}, // converter A
    {41, 39, 40, 42, 2, 38},  // converter B
    {16, 7, 15, 17, 18, 6},   // converter C
};
constexpr int8_t SHM_PIN_SELF_TEST[3] = {9, 48, 8};
constexpr int8_t SHM_PIN_LED_STATUS = 4, SHM_PIN_LED_ACT = 1;
#else
#define SHM_BOARD_NAME "Claude Build JLCPCB (rev C)"
#define SHM_HW_REV 3
constexpr bool SHM_SHARED_BUS = true;
constexpr AdcPort SHM_ADC[3] = {
    {13, 11, 12, 21, 47, 10}, // converter A
    {13, 11, 12, 2, 47, 10},  // converter B
    {13, 11, 12, 48, 47, 10}, // converter C
};
constexpr int8_t SHM_PIN_SELF_TEST[3] = {38, 1, 8};
constexpr int8_t SHM_PIN_LED_STATUS = 40, SHM_PIN_LED_ACT = 39;
#endif

// Where each ADXL335 points. Board seen from the front (component side), antenna up:
//   A (U2, lower lobe): +X right, +Y up     B (U3, right wing): +X up, +Y left     C (U4, left wing): +X down, +Y right
//   +Z out of the front face on all three.
// Worked out from the footprint rotations (90, 180 and 0 degrees, the same on both boards) and figure 23 of the
// ADXL335 data sheet, Rev. B page 12 (pin 1 at the upper left: +X toward pin 4, +Y toward pin 8, +Z out of the top).
// Not yet confirmed on hardware: the CAL commands report a negative scale for any axis that is the other way round.
// Every stored record is in the NODE frame, which is sensor A's own: X right, Y up (toward the antenna), Z out of the
// front. The lid of the enclosure and the back of the board carry the same arrows.
//   node[i] = sign[i] * chip[source[i]]
struct AxisMap {
    uint8_t source[3];
    int8_t sign[3];
};
constexpr AxisMap SHM_NODE_AXES[3] = {
    {{0, 1, 2}, {+1, +1, +1}}, // A
    {{1, 0, 2}, {-1, +1, +1}}, // B: node X = -Y of the chip, node Y = +X of the chip
    {{1, 0, 2}, {+1, -1, +1}}, // C: node X = +Y of the chip, node Y = -X of the chip
};

constexpr int8_t SHM_PIN_DRDY = 14;         // data-ready of converter A; the three converters run in step
constexpr uint32_t SHM_ADC_CLOCK_HZ = 8000000; // 80 MHz / 10 from the LEDC timer, no fractional divider
constexpr uint32_t SHM_ADC_OSR = 1024;         // the converter's reset value: 8 MHz / 2 / 1024 = 3906.25 SPS
constexpr uint32_t SHM_SPI_HZ = 8000000;
