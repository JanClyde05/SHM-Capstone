#pragma once
#include <stdint.h>
// Pin map of the hand-etched prototype: PCB Files/Claude Build/Prototype, schematic and board revision P3 (2026-11-29).
//   ESP32-S3 SuperMini (ESP32-S3FH4R2: 4 MB flash, 2 MB PSRAM) in sockets and three GY-61 (ADXL335) modules,
//   read by the ESP32-S3's own ADC1. There is no ADS131M04 on this board: the measuring firmware in ../SHM_Claude
//   does not run on it. This header is the board's configuration for any sketch written for it.
//
// The pins follow the board, so that one copper layer needs no wire bridge:
//   sensor A (left wing)   X Y Z -> IO5 IO6 IO7        STATUS LED -> IO3 (through 1 kOhm, lit when HIGH)
//   sensor B (right wing)  X Y Z -> IO8 IO9 IO10       ACT LED    -> IO12 (the same)
//   sensor C (tail)        X Y Z -> IO1 IO2 IO4        free: TX (IO43), RX (IO44), IO11, IO13
// "Left" and "right" are with the board seen from the component side, USB-C at the top.
// All nine inputs are on ADC1 (IO1 to IO10 are ADC1 channels 0 to 9). ADC2 is not usable while Wi-Fi runs.
// IO3 is a strapping pin (JTAG source). The chip reads it only when the eFuse STRAP_JTAG_SEL has been burned, which
// it is not by default: ESP32-S3 Series Datasheet, strapping pins (as a web search reported it on 2026-11-29; the
// page was not read here). An LED and 1 kOhm to ground on that pin do not change how the chip starts.

#define SHM_BOARD_NAME "Claude Build Prototype (rev P3)"
#define SHM_HW_REV 103
#define SHM_FRONT_END_NAME "GY-61 (ADXL335) on the ESP32-S3 ADC1"

constexpr uint8_t SHM_SENSOR_COUNT = 3, SHM_AXIS_COUNT = 3;

// GPIO of [sensor][module axis]. Sensor 0, 1, 2 = A, B, C. Axis 0, 1, 2 = the module's X, Y, Z output pin.
constexpr int8_t SHM_PIN_SENSOR[SHM_SENSOR_COUNT][SHM_AXIS_COUNT] = {
    {5, 6, 7},  // A
    {8, 9, 10}, // B
    {1, 2, 4},  // C
};
constexpr int8_t SHM_PIN_LED_STATUS = 3, SHM_PIN_LED_ACT = 12;
constexpr int8_t SHM_PIN_FREE[4] = {43, 44, 11, 13};

// ADC1 channel of an input pin of the ESP32-S3: IO1 to IO10 are channels 0 to 9.
constexpr uint8_t shmAdc1Channel(int8_t gpio) {
    return uint8_t(gpio - 1);
}

// Where each module points. Board seen from the component side, USB-C at the top:
//   A (M1, left wing,  header on its right edge):  module +X down,  module +Y right
//   B (M2, right wing, header on its left edge):   module +X up,    module +Y left
//   C (M3, tail,       header at the bottom):      module +X left,  module +Y down
//   module +Z out of the component side on all three.
// This follows from the footprint rotations (0, 180 and 270 degrees) AND from an assumption about the GY-61 itself:
// that its +Y points toward its pin header and its +X toward its GND pin. That assumption was NOT checked on a real
// module. Check it with the bring-up sketch (tilt the board, read which axis shows +1 g) and correct the table.
// Every sketch should work in the NODE frame: X to the right, Y up (toward the USB-C end), Z out of the component
// side. The lid of the enclosure and the board carry the same arrows.
//   node[i] = sign[i] * module[source[i]]
struct AxisMap {
    uint8_t source[3];
    int8_t sign[3];
};
constexpr AxisMap SHM_NODE_AXES[SHM_SENSOR_COUNT] = {
    {{1, 0, 2}, {+1, -1, +1}}, // A: node X = +Y of the module, node Y = -X of the module
    {{1, 0, 2}, {-1, +1, +1}}, // B: node X = -Y of the module, node Y = +X of the module
    {{0, 1, 2}, {-1, -1, +1}}, // C: node X = -X of the module, node Y = -Y of the module
};

// Nominal scale. The ADXL335 is ratiometric: its output rests at half its supply and moves by one tenth of its supply
// per g (300 mV/g at 3.0 V: ADXL335 data sheet). On a GY-61 the chip is fed by the module's own 3.3 V regulator when
// one is fitted. These are NOMINAL figures: the chip's tolerance is +-10 %, so real work needs the +-1 g calibration.
constexpr float SHM_SENSOR_SUPPLY_MV = 3300.0f;
constexpr float SHM_ZERO_G_MV = SHM_SENSOR_SUPPLY_MV / 2.0f;
constexpr float SHM_MV_PER_G = SHM_SENSOR_SUPPLY_MV / 10.0f;

// Sampling. 100 samples per second per axis is the pilot rate of the main firmware (config.h there).
constexpr uint32_t SHM_NOMINAL_FS = 100;
