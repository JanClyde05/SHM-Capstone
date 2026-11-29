#include "config.h"
#if defined(SHM_SIMULATED_FRONTEND)
#include <Arduino.h>
#include <math.h>
#include "ads131m04.h"
#include "board.h"
#include "sim_frontend.h"

// A made-up signal in place of the three converters. Nothing here is a measurement or a property of Buntun Bridge.
//
// What it makes, at the converters' own rate of 3906.25 samples per second:
//   * gravity on the node axis that points up (+Z until SIM POSE changes it);
//   * three ASSUMED vibration modes, the same three as simulation S7 of the PCB folder: random vibration of
//     2.40 Hz (node Z), 6.80 Hz (node Y) and 11.50 Hz (node X and Z), 2.0 / 1.0 / 0.5 mg rms. Each is white noise
//     through a resonator with 1.5 to 2 % damping, which is how traffic excites a structure;
//   * a steady 110 Hz tone of 5 mg on every axis. Sampled at 100.16 per second without a filter it would show up
//     as a false peak at 9.84 Hz; with the firmware's filter it must not appear. That is the test of the filter;
//   * the sensor's noise from the ADXL335 data sheet (138 and 276 micro-g per root hertz at this supply), the
//     54.4 Hz low-pass of the sensor's output filter, and an offset and a scale error for every axis (ASSUMED
//     values inside the data sheet's tolerances), so that the calibration commands have something to find.
// The three chips sit on one rigid board, so they get the same motion, each in its own orientation (board.h).

namespace {
constexpr double ADC_RATE = double(SHM_ADC_CLOCK_HZ) / 2.0 / double(SHM_ADC_OSR);
constexpr unsigned MODEL_STEP = 39; // the modes advance once per stored sample and are joined by straight lines
constexpr double MODEL_RATE = ADC_RATE / MODEL_STEP;
constexpr float COUNTS_24_PER_G = float(SHM_COUNTS_PER_G) * 256.0f;

struct Mode {
    double hz, damping, rmsG;
    float direction[3]; // share on node X, Y, Z
};
constexpr Mode MODES[3] = {
    {2.40, 0.015, 2.0e-3, {0.0f, 0.0f, 1.0f}},
    {6.80, 0.015, 1.0e-3, {0.0f, 1.0f, 0.0f}},
    {11.50, 0.020, 0.5e-3, {0.8f, 0.0f, 0.6f}},
};
constexpr float NOISE_G_PER_ROOT_HZ[3] = {137.8e-6f, 137.8e-6f, 275.7e-6f}; // chip X, Y, Z
constexpr float OUTPUT_FILTER_HZ = 54.44f;
constexpr float SELF_TEST_G[3] = {-1.3f, 1.3f, 2.2f}; // chip X, Y, Z: data-sheet typical, scaled to this supply
constexpr float OFFSET_G[3][3] = {
    {-0.023f, -0.102f, 0.018f},  // A
    {-0.118f, -0.032f, -0.089f}, // B
    {-0.042f, 0.003f, -0.144f},  // C
};
constexpr float SCALE[3][3] = {
    {1.021f, 0.985f, 0.962f},
    {0.978f, 1.034f, 1.012f},
    {1.008f, 0.969f, 1.041f},
};

struct ModeState {
    double a1, a2, drive, y1, y2;
    float previous, next;
} modes[3];
float level = 1.0f, toneHz = 110.0f, toneG = 0.005f, tonePhase = 0.0f;
float gravity[3] = {0.0f, 0.0f, 1.0f};
float filterState[3][3], filterShare = 0.0f, noiseStep[3];
unsigned phase = 0;
bool selfTest = false;
uint32_t seed = 0x2C0FFEE5u;

uint32_t nextRandom() {
    seed ^= seed << 13;
    seed ^= seed >> 17;
    seed ^= seed << 5;
    return seed;
}

float gaussian() {
    // Sum of four 16-bit uniform numbers: mean 131070, standard deviation 65536 / sqrt(3). Close enough to normal.
    const uint32_t a = nextRandom(), b = nextRandom();
    const int32_t sum = int32_t(a & 0xFFFF) + int32_t(a >> 16) + int32_t(b & 0xFFFF) + int32_t(b >> 16);
    return float(sum - 131070) * (1.0f / 37837.2f);
}

void advanceModes() {
    for (ModeState &mode : modes) {
        const double y = mode.a1 * mode.y1 + mode.a2 * mode.y2 + mode.drive * double(gaussian());
        mode.y2 = mode.y1;
        mode.y1 = y;
        mode.previous = mode.next;
        mode.next = float(y);
    }
}

void restart() {
    for (unsigned m = 0; m < 3; ++m) {
        const double theta = 2.0 * PI * MODES[m].hz / MODEL_RATE;
        const double radius = exp(-MODES[m].damping * theta);
        ModeState &mode = modes[m];
        mode.a1 = 2.0 * radius * cos(theta);
        mode.a2 = -radius * radius;
        // Variance of y[n] = a1 y[n-1] + a2 y[n-2] + x[n] for white x of variance one.
        const double variance =
            (1.0 - mode.a2) / ((1.0 + mode.a2) * ((1.0 - mode.a2) * (1.0 - mode.a2) - mode.a1 * mode.a1));
        mode.drive = MODES[m].rmsG / sqrt(variance);
        mode.y1 = mode.y2 = 0.0;
        mode.previous = mode.next = 0.0f;
    }
    for (unsigned n = 0; n < 6000; ++n) // a minute of model time, so that the modes are at their steady level
        advanceModes();
    filterShare = 1.0f - expf(-2.0f * float(PI) * OUTPUT_FILTER_HZ / float(ADC_RATE));
    for (unsigned k = 0; k < 3; ++k)
        noiseStep[k] = NOISE_G_PER_ROOT_HZ[k] * sqrtf(float(ADC_RATE) / 2.0f);
    for (unsigned s = 0; s < 3; ++s)
        for (unsigned i = 0; i < 3; ++i) // start settled at the resting value, as a powered sensor would be
            filterState[s][SHM_NODE_AXES[s].source[i]] =
                SHM_NODE_AXES[s].sign[i] * gravity[i] * SCALE[s][SHM_NODE_AXES[s].source[i]] +
                OFFSET_G[s][SHM_NODE_AXES[s].source[i]];
    phase = 0;
    tonePhase = 0.0f;
}
} // namespace

void simSetLevel(float factor) {
    level = constrain(factor, 0.0f, 100.0f);
}

void simSetTone(float hz, float mg) {
    toneHz = constrain(hz, 0.0f, 1900.0f);
    toneG = constrain(mg, 0.0f, 500.0f) / 1000.0f;
}

bool simSetPose(const String &pose) {
    if (pose.length() != 2 || (pose[0] != '+' && pose[0] != '-'))
        return false;
    const int axis = toupper(pose[1]) - 'X';
    if (axis < 0 || axis > 2)
        return false;
    for (int i = 0; i < 3; ++i)
        gravity[i] = 0.0f;
    gravity[axis] = pose[0] == '+' ? 1.0f : -1.0f;
    return true;
}

String simDescribe() {
    String s = "SIMULATED front end: no converter and no sensor is read.\n";
    s += "  assumed modes: 2.40 Hz on node Z, 6.80 Hz on node Y, 11.50 Hz on node X and Z; 2.0 / 1.0 / 0.5 mg rms, times level " +
         String(level, 2) + "\n";
    s += "  tone: " + String(toneHz, 1) + " Hz, " + String(toneG * 1000.0f, 1) + " mg on every axis";
    s += " (unfiltered it would fold to " + String(fabs(toneHz - round(toneHz / MODEL_RATE) * MODEL_RATE), 2) + " Hz)\n";
    s += "  up: node ";
    for (int i = 0; i < 3; ++i)
        if (gravity[i] != 0.0f)
            s += String(gravity[i] > 0 ? "+" : "-") + String(char('X' + i));
    s += "\n  sensor noise 138 / 138 / 276 micro-g per root hertz, output filter 54.4 Hz, an offset and a scale error per axis\n";
    s += "  commands: SIM LEVEL 0.1 | SIM TONE 110 5 | SIM POSE +X";
    return s;
}

// ---- the functions of ads131m04.h
const char *adsLastError() {
    return "";
}
uint32_t adsCrcErrors() {
    return 0;
}
uint32_t adsFramesWithoutNewData() {
    return 0;
}
void adsSelfTest(bool on) {
    selfTest = on;
}
void adsSynchronise() {
}
bool adsBeginAll() {
    selfTest = false;
    restart();
    return true;
}
void adsStopAll() {
    selfTest = false;
}

bool adsReadAll(AdsFrame frames[3]) {
    if (phase == 0)
        advanceModes();
    const float fraction = float(phase) * (1.0f / MODEL_STEP);
    phase = (phase + 1) % MODEL_STEP;
    tonePhase += 2.0f * float(PI) * toneHz / float(ADC_RATE);
    if (tonePhase > 2.0f * float(PI))
        tonePhase -= 2.0f * float(PI);
    const float tone = toneG * sinf(tonePhase);

    float node[3];
    for (unsigned i = 0; i < 3; ++i) {
        float vibration = 0.0f;
        for (unsigned m = 0; m < 3; ++m)
            vibration += MODES[m].direction[i] * (modes[m].previous + (modes[m].next - modes[m].previous) * fraction);
        node[i] = gravity[i] + level * vibration + tone;
    }
    for (unsigned s = 0; s < 3; ++s) {
        float chip[3];
        for (unsigned i = 0; i < 3; ++i) // the inverse of board.h's map: each sign is its own inverse
            chip[SHM_NODE_AXES[s].source[i]] = SHM_NODE_AXES[s].sign[i] * node[i];
        for (unsigned k = 0; k < 3; ++k) {
            const float g = (chip[k] + (selfTest ? SELF_TEST_G[k] : 0.0f)) * SCALE[s][k] + OFFSET_G[s][k] +
                            noiseStep[k] * gaussian();
            filterState[s][k] += filterShare * (g - filterState[s][k]);
            const long counts = lroundf(filterState[s][k] * COUNTS_24_PER_G);
            frames[s].counts[k] = int32_t(constrain(counts, -8388608L, 8388607L));
        }
        frames[s].status = 0x010F; // as a running converter reports: 24-bit words, four channels ready, no fault
        frames[s].crcOk = true;
    }
    return true;
}
#endif // SHM_SIMULATED_FRONTEND
