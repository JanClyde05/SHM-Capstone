/*
 * SHM-Capstone, hand-etched prototype (ESP32-S3 SuperMini + three GY-61 / ADXL335), board revision P3.
 *
 * BRING-UP SKETCH. It checks the wiring, the pin map and the direction of every axis after soldering.
 * It is NOT the measuring firmware: it stores nothing, has no Wi-Fi and no dashboard, and its numbers use the
 * nominal scale only. Nothing it prints is a measurement of a structure.
 *
 * Arduino IDE 2: board "ESP32S3 Dev Module"; USB CDC On Boot: Enabled; USB Mode: Hardware CDC and JTAG;
 * Flash Size: 4MB; PSRAM: QSPI PSRAM; Partition Scheme: Default 4MB with spiffs. Serial Monitor at 115200 baud.
 *
 * Keys in the Serial Monitor:
 *   t  table, once a second (the default): millivolts, g in each module's own axes, g in the node's axes,
 *      and which node axis points up
 *   n  noise: five seconds at 100 samples per second with the board at rest, then mean and scatter of every axis
 *   h  this help
 *
 * Axis check: lay the board flat, parts up: every sensor must show +Z up. Stand it on its tail, USB-C up: +Y up.
 * Stand it on its left wing (sensor A down, sensor B up): +X up. An axis that shows the opposite sign, or another
 * letter, means the table SHM_NODE_AXES in board_prototype.h is wrong for your modules: correct it there.
 */
#include <Arduino.h>

#include "board_prototype.h"

namespace {

const char kSensorName[SHM_SENSOR_COUNT] = {'A', 'B', 'C'};
const char kAxisName[SHM_AXIS_COUNT] = {'X', 'Y', 'Z'};
const uint16_t kTableReads = 32;   // conversions averaged for one value in the table
const uint16_t kNoiseReads = 8;    // conversions averaged for one sample in the noise run
const uint16_t kNoiseSamples = 500;

uint32_t lastTableMs = 0;
bool ledState = false;

float readMillivolts(int8_t pin, uint16_t reads) {
    uint32_t sum = 0;
    for (uint16_t i = 0; i < reads; ++i) {
        sum += analogReadMilliVolts(pin);
    }
    return float(sum) / float(reads);
}

float toG(float millivolts) {
    return (millivolts - SHM_ZERO_G_MV) / SHM_MV_PER_G;
}

void toNodeFrame(const float module[SHM_AXIS_COUNT], const AxisMap &map, float node[SHM_AXIS_COUNT]) {
    for (uint8_t i = 0; i < SHM_AXIS_COUNT; ++i) {
        node[i] = float(map.sign[i]) * module[map.source[i]];
    }
}

void printHelp() {
    Serial.println();
    Serial.println(SHM_BOARD_NAME " - bring-up sketch (not the measuring firmware)");
    Serial.println("Front end: " SHM_FRONT_END_NAME);
    Serial.println("Keys: t = table, n = noise run (5 s, keep the board still), h = help");
    Serial.println("Flat, parts up: every sensor +Z up. On its tail, USB up: +Y up. Sensor B's wing up: +X up.");
    Serial.println();
}

void printTable() {
    Serial.println("sensor |   mV X   mV Y   mV Z | module g   X      Y      Z | node g    X      Y      Z | up");
    for (uint8_t sensor = 0; sensor < SHM_SENSOR_COUNT; ++sensor) {
        float millivolts[SHM_AXIS_COUNT];
        float module[SHM_AXIS_COUNT];
        float node[SHM_AXIS_COUNT];
        for (uint8_t axis = 0; axis < SHM_AXIS_COUNT; ++axis) {
            millivolts[axis] = readMillivolts(SHM_PIN_SENSOR[sensor][axis], kTableReads);
            module[axis] = toG(millivolts[axis]);
        }
        toNodeFrame(module, SHM_NODE_AXES[sensor], node);
        uint8_t up = 0;
        for (uint8_t axis = 1; axis < SHM_AXIS_COUNT; ++axis) {
            if (fabsf(node[axis]) > fabsf(node[up])) {
                up = axis;
            }
        }
        Serial.printf("   %c   | %6.0f %6.0f %6.0f |        %+6.2f %+6.2f %+6.2f |        %+6.2f %+6.2f %+6.2f | %c%c\n",
                      kSensorName[sensor], millivolts[0], millivolts[1], millivolts[2], module[0], module[1],
                      module[2], node[0], node[1], node[2], node[up] >= 0 ? '+' : '-', kAxisName[up]);
    }
    Serial.println();
}

void runNoise() {
    Serial.printf("Noise run: %u samples at %lu per second. Keep the board still...\n", kNoiseSamples,
                  static_cast<unsigned long>(SHM_NOMINAL_FS));
    double sum[SHM_SENSOR_COUNT][SHM_AXIS_COUNT] = {};
    double squares[SHM_SENSOR_COUNT][SHM_AXIS_COUNT] = {};
    const uint32_t periodUs = 1000000UL / SHM_NOMINAL_FS;
    uint32_t late = 0;
    uint32_t next = micros();
    for (uint16_t sample = 0; sample < kNoiseSamples; ++sample) {
        for (uint8_t sensor = 0; sensor < SHM_SENSOR_COUNT; ++sensor) {
            for (uint8_t axis = 0; axis < SHM_AXIS_COUNT; ++axis) {
                const double milliG = 1000.0 * toG(readMillivolts(SHM_PIN_SENSOR[sensor][axis], kNoiseReads));
                sum[sensor][axis] += milliG;
                squares[sensor][axis] += milliG * milliG;
            }
        }
        next += periodUs;
        const int32_t wait = int32_t(next - micros());
        if (wait > 0) {
            delayMicroseconds(uint32_t(wait));
        } else {
            ++late;
        }
    }
    Serial.println("sensor axis (module) |  mean mg | scatter mg (standard deviation)");
    for (uint8_t sensor = 0; sensor < SHM_SENSOR_COUNT; ++sensor) {
        for (uint8_t axis = 0; axis < SHM_AXIS_COUNT; ++axis) {
            const double mean = sum[sensor][axis] / kNoiseSamples;
            const double variance = squares[sensor][axis] / kNoiseSamples - mean * mean;
            Serial.printf("   %c     %c          | %+8.1f | %6.2f\n", kSensorName[sensor], kAxisName[axis], mean,
                          sqrt(variance > 0 ? variance : 0));
        }
    }
    Serial.printf("Samples that came late: %lu of %u. Nominal scale, no calibration: a first look, not a result.\n\n",
                  static_cast<unsigned long>(late), kNoiseSamples);
}

} // namespace

void setup() {
    Serial.begin(115200);
    pinMode(SHM_PIN_LED_STATUS, OUTPUT);
    pinMode(SHM_PIN_LED_ACT, OUTPUT);
    digitalWrite(SHM_PIN_LED_STATUS, HIGH);
    digitalWrite(SHM_PIN_LED_ACT, LOW);
    analogReadResolution(12);
    for (uint8_t sensor = 0; sensor < SHM_SENSOR_COUNT; ++sensor) {
        for (uint8_t axis = 0; axis < SHM_AXIS_COUNT; ++axis) {
            analogSetPinAttenuation(SHM_PIN_SENSOR[sensor][axis], ADC_11db); // the widest input range, to about 3.1 V
        }
    }
    delay(1500); // time for the Serial Monitor to attach to the USB port
    printHelp();
}

void loop() {
    while (Serial.available() > 0) {
        const int key = Serial.read();
        if (key == 'n' || key == 'N') {
            runNoise();
        } else if (key == 'h' || key == 'H' || key == '?') {
            printHelp();
        } else if (key == 't' || key == 'T') {
            lastTableMs = 0;
        }
    }
    const uint32_t now = millis();
    if (lastTableMs == 0 || now - lastTableMs >= 1000) {
        lastTableMs = now == 0 ? 1 : now;
        ledState = !ledState;
        digitalWrite(SHM_PIN_LED_ACT, ledState ? HIGH : LOW);
        printTable();
    }
}
