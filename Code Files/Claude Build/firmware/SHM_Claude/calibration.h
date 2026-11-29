#pragma once
#include <Arduino.h>
#include <ArduinoJson.h>
// Static calibration of each axis against gravity: the node is rested in six positions, each node axis pointing
// up once and down once. For every sensor and axis that gives an offset (the mean of the two readings) and a scale
// (half their difference, in counts per g). Kept in /calibration.json on the node's own storage.
// It changes how counts are shown in g. It does not change the stored counts or any frequency.
struct Calibration {
    bool valid;
    float offset[3][3];     // counts, node frame, [sensor][axis]
    float countsPerG[3][3];
    uint64_t epochSeconds;  // when it was made, 0 when the node had no calendar time
};
void calibrationBegin();
const Calibration &calibrationGet();
double calibrationToG(unsigned sensor, unsigned axis, double counts); // nominal scale and no offset while uncalibrated
String calibrationCommand(const String &arguments);                   // "", "POSE +X", "SOLVE", "CLEAR"
void calibrationJson(JsonObject o);
