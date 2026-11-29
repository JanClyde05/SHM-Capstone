#include <Arduino.h>
#include <ArduinoJson.h>
#include <LittleFS.h>
#include "calibration.h"
#include "acquisition.h"
#include "board.h"
#include "config.h"
#include "storage.h"
#include "timebase.h"
#include "version.h"

namespace {
const char *const PATH = "/calibration.json";
const char *const POSES[6] = {"+X", "-X", "+Y", "-Y", "+Z", "-Z"};
const char *const SENSORS = "ABC";
const char *const AXES = "XYZ";
constexpr uint32_t POSE_SAMPLES = 200;        // two seconds
constexpr float STILL_LIMIT_G = 0.010f;       // more scatter than this and the node was not at rest
constexpr float SCALE_TOLERANCE = 0.25f;      // a scale further than this from nominal is refused

Calibration calibration{};
bool poseTaken[6] = {false, false, false, false, false, false};
float poseMean[6][3][3];

int poseIndex(const String &name) {
    for (int i = 0; i < 6; ++i)
        if (name.equalsIgnoreCase(POSES[i]))
            return i;
    return -1;
}

String table() {
    String s;
    for (unsigned sensor = 0; sensor < 3; ++sensor) {
        s += String("  sensor ") + SENSORS[sensor] + ":";
        for (unsigned axis = 0; axis < 3; ++axis)
            s += String("  ") + AXES[axis] + " offset " + String(calibration.offset[sensor][axis], 1) + " counts (" +
                 String(calibration.offset[sensor][axis] / calibration.countsPerG[sensor][axis] * 1000.0f, 1) +
                 " mg), " + String(calibration.countsPerG[sensor][axis], 1) + " counts/g";
        s += "\n";
    }
    return s;
}

bool save() {
    if (!storageReady())
        return false;
    JsonDocument d;
    d["schema"] = 1;
    d["fw_version"] = SHM_FW_VERSION;
    d["board"] = SHM_BOARD_NAME;
    d["simulated"] = SHM_SIMULATED;
    d["epoch_s"] = calibration.epochSeconds;
    d["method"] = "six rest positions: +1 g and -1 g on each node axis, two seconds each";
    d["nominal_counts_per_g"] = SHM_COUNTS_PER_G;
    for (unsigned sensor = 0; sensor < 3; ++sensor)
        for (unsigned axis = 0; axis < 3; ++axis) {
            d["offset_counts"][sensor][axis] = calibration.offset[sensor][axis];
            d["counts_per_g"][sensor][axis] = calibration.countsPerG[sensor][axis];
        }
    File file = LittleFS.open(String(PATH) + ".tmp", "w");
    if (!file)
        return false;
    const bool written = serializeJson(d, file) > 0;
    file.close();
    return written && (!LittleFS.exists(PATH) || LittleFS.remove(PATH)) && LittleFS.rename(String(PATH) + ".tmp", PATH);
}

String takePose(const String &name) {
    const int pose = poseIndex(name);
    if (pose < 0)
        return "Say which node axis points up: CAL POSE +X, -X, +Y, -Y, +Z or -Z.";
    float mean[3][3], deviation[3][3];
    if (!acquisitionMean(POSE_SAMPLES, mean, deviation))
        return "The front end is not running.";
    float worst = 0;
    for (unsigned sensor = 0; sensor < 3; ++sensor)
        for (unsigned axis = 0; axis < 3; ++axis)
            worst = max(worst, deviation[sensor][axis] / float(SHM_COUNTS_PER_G));
    if (worst > STILL_LIMIT_G)
        return "Not stored: the readings moved by " + String(worst * 1000.0f, 1) +
               " mg rms. Rest the node on something firm and repeat.";
    // Sensor A's axes are the node's own, so it tells which axis carries gravity.
    unsigned strongest = 0;
    for (unsigned axis = 1; axis < 3; ++axis)
        if (fabsf(mean[0][axis]) > fabsf(mean[0][strongest]))
            strongest = axis;
    if (int(strongest) != pose / 2)
        return String("Not stored: gravity is mostly on node ") + AXES[strongest] + ", not on " + AXES[pose / 2] +
               ". Check the position.";
    memcpy(poseMean[pose], mean, sizeof mean);
    poseTaken[pose] = true;
    String missing;
    for (int i = 0; i < 6; ++i)
        if (!poseTaken[i])
            missing += String(" ") + POSES[i];
    String reply = String("Stored ") + POSES[pose] + ": sensor A reads " +
                   String(mean[0][0] / SHM_COUNTS_PER_G, 3) + " / " + String(mean[0][1] / SHM_COUNTS_PER_G, 3) + " / " +
                   String(mean[0][2] / SHM_COUNTS_PER_G, 3) + " g at the nominal scale, scatter " +
                   String(worst * 1000.0f, 2) + " mg rms.";
    if (missing.length())
        return reply + " Still needed:" + missing + ".";
    return reply + " All six are in: CAL SOLVE.";
}

String solve() {
    for (int i = 0; i < 6; ++i)
        if (!poseTaken[i])
            return String("Position ") + POSES[i] + " has not been taken yet.";
    Calibration found{};
    String problems;
    for (unsigned sensor = 0; sensor < 3; ++sensor)
        for (unsigned axis = 0; axis < 3; ++axis) {
            const float up = poseMean[2 * axis][sensor][axis], down = poseMean[2 * axis + 1][sensor][axis];
            found.offset[sensor][axis] = (up + down) / 2.0f;
            found.countsPerG[sensor][axis] = (up - down) / 2.0f;
            const float ratio = found.countsPerG[sensor][axis] / float(SHM_COUNTS_PER_G);
            if (ratio < 0)
                problems += String("  sensor ") + SENSORS[sensor] + " axis " + AXES[axis] +
                            " reads the other way round: its entry in SHM_NODE_AXES (board.h) has the wrong sign\n";
            else if (fabsf(ratio - 1.0f) > SCALE_TOLERANCE)
                problems += String("  sensor ") + SENSORS[sensor] + " axis " + AXES[axis] + ": scale is " +
                            String(ratio, 3) + " of nominal, outside what the ADXL335 allows\n";
        }
    if (problems.length())
        return "Not saved:\n" + problems + "Check the positions (CAL POSE) and the wiring.";
    found.valid = true;
    found.epochSeconds = timebaseEpochSeconds();
    calibration = found;
    return String(save() ? "Calibration saved to " : "Calibration in use but NOT saved (storage) to ") + PATH + ":\n" + table();
}
} // namespace

void calibrationBegin() {
    calibration = {};
    if (!storageReady() || !LittleFS.exists(PATH))
        return;
    File file = LittleFS.open(PATH, "r");
    JsonDocument d;
    if (!file || deserializeJson(d, file))
        return;
    // A calibration made by a simulated build describes made-up sensors: it is ignored on real ones, and the reverse.
    if (d["schema"].as<int>() != 1 || d["simulated"].as<bool>() != SHM_SIMULATED)
        return;
    bool usable = true;
    for (unsigned sensor = 0; sensor < 3; ++sensor)
        for (unsigned axis = 0; axis < 3; ++axis) {
            calibration.offset[sensor][axis] = d["offset_counts"][sensor][axis] | 0.0f;
            calibration.countsPerG[sensor][axis] = d["counts_per_g"][sensor][axis] | 0.0f;
            usable = usable && calibration.countsPerG[sensor][axis] > 0.5f * float(SHM_COUNTS_PER_G);
        }
    calibration.epochSeconds = d["epoch_s"] | uint64_t(0);
    calibration.valid = usable;
}

const Calibration &calibrationGet() {
    return calibration;
}

double calibrationToG(unsigned sensor, unsigned axis, double counts) {
    if (!calibration.valid || sensor > 2 || axis > 2)
        return counts / SHM_COUNTS_PER_G;
    return (counts - calibration.offset[sensor][axis]) / calibration.countsPerG[sensor][axis];
}

String calibrationCommand(const String &arguments) {
    String rest = arguments;
    rest.trim();
    String upper = rest;
    upper.toUpperCase();
    if (upper.startsWith("POSE")) {
        String pose = rest.substring(4);
        pose.trim();
        return takePose(pose);
    }
    if (upper == "SOLVE")
        return solve();
    if (upper == "CLEAR") {
        calibration = {};
        for (bool &taken : poseTaken)
            taken = false;
        if (storageReady() && LittleFS.exists(PATH))
            LittleFS.remove(PATH);
        return "Calibration removed: readings in g use the nominal 8134.7 counts per g and no offset.";
    }
    String s;
    if (calibration.valid)
        s = String("Calibration in use:\n") + table();
    else
        s = "No calibration: readings in g use the nominal scale and no offset.\n";
    s += "Positions taken:";
    bool any = false;
    for (int i = 0; i < 6; ++i)
        if (poseTaken[i]) {
            s += String(" ") + POSES[i];
            any = true;
        }
    s += any ? "\n" : " none\n";
    s += "To calibrate: rest the node with one node axis pointing up and send CAL POSE +X (then -X, +Y, -Y, +Z, -Z),\n"
         "then CAL SOLVE. CAL CLEAR removes it. The arrows on the lid and on the back of the board show the node axes.";
    return s;
}

void calibrationJson(JsonObject o) {
    o["valid"] = calibration.valid;
    if (!calibration.valid)
        return;
    o["epoch_s"] = calibration.epochSeconds;
    for (unsigned sensor = 0; sensor < 3; ++sensor)
        for (unsigned axis = 0; axis < 3; ++axis) {
            o["offset_counts"][sensor][axis] = calibration.offset[sensor][axis];
            o["counts_per_g"][sensor][axis] = calibration.countsPerG[sensor][axis];
        }
}
