#pragma once
#include <stdint.h>
// #define SHM_BOARD_EPDC   // uncomment for the two-layer EPDC board (schematic rev D); default is the JLCPCB board (rev C)

// #define SHM_SIMULATED_FRONTEND   // uncomment to run on a bare ESP32-S3 module with no converters and no sensors:
//                                  // sim_frontend.cpp makes a made-up vibration signal at the converters' rate and
//                                  // everything after it (filter, sessions, storage, dashboard) is the real code.
//                                  // Such a build says SIMULATED in its version, its status and every summary.
//                                  // Its sessions are not measurements and can never enter a real build's baseline.
#if defined(SHM_SIMULATED_FRONTEND)
#define SHM_FRONT_END_NAME "SIMULATED signal, no sensors (stands in for ADXL335 + ADS131M04)"
constexpr bool SHM_SIMULATED = true;
#else
#define SHM_FRONT_END_NAME "ADXL335 + ADS131M04"
constexpr bool SHM_SIMULATED = false;
#endif

// Scientific defaults are PILOT settings until explicitly frozen in the UI (unchanged from the GPT Build firmware).
constexpr uint32_t SHM_SESSION_SECONDS = 600, SHM_WINDOW_SECONDS = 60, SHM_NOMINAL_FS = 100;
constexpr uint32_t SHM_WINDOW_COUNT = 10, SHM_MAX_RAW_RECORDS = 200000,
                   SHM_MAX_WINDOW_SAMPLES = 6500;
// Front end of this board: ADXL335 read by ADS131M04 at gain 1 (+-1.2 V full scale), 16-bit records.
//   counts per g = sensitivity at the converter pins / 1.2 V * 32768. The nominal sensitivity is 297.9 mV/g
//   (300 mV/g at 3.0 V scaled to the 3.265 V at the sensor, times the 0.9123 loading of the output filter: docs/06 of the PCB folder).
//   It is a NOMINAL figure: the ADXL335's own tolerance is +-10 %, so each axis needs the static +-1 g calibration.
constexpr double SHM_COUNTS_PER_G = 8134.7;
constexpr int SHM_CLIP_COUNTS = 24400; // 3.0 g, the end of the ADXL335's guaranteed range
constexpr double SHM_FS_TOLERANCE = .03, SHM_REVIEW_K = 2.0;
constexpr uint32_t SHM_PRECHECK_SECONDS = 10;
constexpr double SHM_RELATIVE_TIE_TOLERANCE = 1e-4;
constexpr unsigned SHM_MIN_BASELINE_SESSIONS = 5, SHM_MIN_VALID_WINDOWS = 10;
struct AnalysisConfig {
    double bandLo = .5, bandHi = 20;
    uint32_t timingToleranceUs = 500, cutoff1 = 0, cutoff2 = 0;
    bool frozen = false;
};
