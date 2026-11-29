#pragma once
#include "measurement_types.h"
struct AcquisitionStatus {
    bool ready;
    uint32_t counts[3], clips[3];
    uint64_t firstUs[3], lastUs[3];
    double fsEstimateHz[3];
    int16_t latest[3][3]; // node frame, as stored
    const char *error;
};
using AcquisitionSink = void (*)(const RawRecord &);
bool acquisitionBegin(AcquisitionSink sink);
AcquisitionStatus acquisitionGetStatus();

void acquisitionSuspend();
bool acquisitionResume();

// Additions for the Claude Build front end.
uint32_t acquisitionLostConversions();        // converter samples the task was too late to read
// Mean and standard deviation of the next `samples` stored samples (100.16 per second), in counts, node frame.
// Blocks the caller for that long. False when the front end is not running.
bool acquisitionMean(uint32_t samples, float mean[3][3], float deviation[3][3]);
// ADXL335 self-test shift per sensor in the CHIP's own axes (as the data sheet gives it), in g at the nominal scale.
bool acquisitionSelfTest(float shiftG[3][3]);
