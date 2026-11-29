#include <Arduino.h>
#include "app.h"
#include "version.h"
#include "session.h"
#include "storage.h"
#include "acquisition.h"
#include "ads131m04.h"
#include "board.h"
#include "calibration.h"
#include "config.h"
#include "sim_frontend.h"
#include "wifi_manager.h"
#include "web_server.h"
namespace {
bool download(const String &id, const String &kind, fs::File &f, String &mime, String &name) {
    if (sessionBusy() || !storageOpen(id, kind, f))
        return false;
    mime = kind == "raw"       ? "application/octet-stream"
           : kind == "windows" ? "text/csv"
                               : "application/json";
    name = id + "_" + kind + (kind == "raw" ? ".shmb" : kind == "windows" ? ".csv" : ".json");
    return true;
}

const char *const HELP =
    "Commands (only while no session runs):\n"
    "  FRONTEND                 board, front end, sample rates, lost conversions, CRC errors, stale frames, readings in g\n"
    "  SELFTEST                 ADXL335 self-test: the shift of each chip's X, Y, Z in g\n"
    "  AXES                     where each sensor points and how its axes become the node's\n"
    "  CAL | CAL POSE +X [FORCE] | CAL SOLVE | CAL CLEAR     the +-1 g calibration of every axis\n"
#if defined(SHM_SIMULATED_FRONTEND)
    "  SIM | SIM LEVEL 0.1 | SIM TONE 110 5 | SIM POSE +X     the made-up signal of this simulated build\n"
#endif
    "  FORMAT_ERASE_ALL         formats the storage: erases every recording\n"
    "  PURGE_RAW S123 CONFIRM   removes one session's raw file, keeps its summary";

const char *const AXES_TEXT =
    "Board seen from the front (component side), antenna up. +Z is out of the front face on all three.\n"
    "  sensor 1 = A (lower lobe):  chip +X right, +Y up\n"
    "  sensor 2 = B (right wing):  chip +X up,    +Y left\n"
    "  sensor 3 = C (left wing):   chip +X down,  +Y right\n"
    "Stored records are in the node frame, which is sensor A's own: X right, Y up (toward the antenna), Z out of the front.\n"
    "  A: node X = +chip X, node Y = +chip Y     B: node X = -chip Y, node Y = +chip X     C: node X = +chip Y, node Y = -chip X\n"
    "From the footprints and figure 23 of the ADXL335 data sheet; CAL SOLVE reports any axis that is the other way round.";

void printFrontEnd() {
    const AcquisitionStatus now = acquisitionGetStatus();
    Serial.printf("%s, %s\n", SHM_BOARD_NAME, SHM_FRONT_END_NAME);
    Serial.printf("  %s, rates %.3f / %.3f / %.3f Hz, lost conversions %lu, frame CRC errors %lu, "
                  "frames without new data %lu\n",
                  now.ready ? "running" : (now.error && now.error[0] ? now.error : "not running"), now.fsEstimateHz[0],
                  now.fsEstimateHz[1], now.fsEstimateHz[2], (unsigned long)acquisitionLostConversions(),
                  (unsigned long)adsCrcErrors(), (unsigned long)adsFramesWithoutNewData());
    if (!now.ready)
        return;
    for (unsigned s = 0; s < 3; ++s)
        Serial.printf("  sensor %c: X %+.4f  Y %+.4f  Z %+.4f g (%s)\n", char('A' + s),
                      calibrationToG(s, 0, now.latest[s][0]), calibrationToG(s, 1, now.latest[s][1]),
                      calibrationToG(s, 2, now.latest[s][2]),
                      calibrationGet().valid ? "calibrated" : "nominal scale, no offset removed");
}

#if defined(SHM_SIMULATED_FRONTEND)
void simulationCommand(String rest) {
    rest.trim();
    String upper = rest;
    upper.toUpperCase();
    if (upper.startsWith("LEVEL "))
        simSetLevel(rest.substring(6).toFloat());
    else if (upper.startsWith("TONE ")) {
        String values = rest.substring(5);
        values.trim();
        const int gap = values.indexOf(' ');
        simSetTone(values.toFloat(), gap > 0 ? values.substring(gap + 1).toFloat() : 5.0f);
    } else if (upper.startsWith("POSE ")) {
        String pose = rest.substring(5);
        pose.trim();
        if (!simSetPose(pose))
            Serial.println("Pose is +X, -X, +Y, -Y, +Z or -Z: the node axis that points up.");
    }
    Serial.println(simDescribe());
}
#endif

String command;
uint32_t retryAt = 0;
bool wasReady = false;

void serialCommands() {
    while (Serial.available()) {
        char c = Serial.read();
        if (c == '\r')
            continue;
        if (c != '\n') {
            if (command.length() < 100)
                command += c;
            continue;
        }
        command.trim();
        String upper = command;
        upper.toUpperCase();
        if (!command.length()) {
        } else if (sessionBusy()) {
            Serial.println("Command blocked during acquisition or processing.");
        } else if (upper == "SELFTEST") {
            float shift[3][3];
            if (acquisitionSelfTest(shift)) {
                for (int s = 0; s < 3; ++s)
                    Serial.printf("sensor %c self-test shift, chip axes: X %+.2f g, Y %+.2f g, Z %+.2f g\n", 'A' + s,
                                  shift[s][0], shift[s][1], shift[s][2]);
                Serial.println("Expected, typical: about -1.3 / +1.3 / +2.2 g (data sheet: -1.08 / +1.08 / +1.83 g at 3 V).");
            } else
                Serial.println("Self-test needs a running front end.");
        } else if (upper == "FRONTEND") {
            printFrontEnd();
        } else if (upper == "AXES") {
            Serial.println(AXES_TEXT);
        } else if (upper == "CAL" || upper.startsWith("CAL ")) {
            Serial.println(calibrationCommand(command.substring(3)));
#if defined(SHM_SIMULATED_FRONTEND)
        } else if (upper == "SIM" || upper.startsWith("SIM ")) {
            simulationCommand(command.substring(3));
            sessionInvalidatePrecheck();
#endif
        } else if (command == "FORMAT_ERASE_ALL") {
            acquisitionSuspend();
            bool ok = storageFormatConfirmed();
            sessionReloadBaseline();
            calibrationBegin();
            acquisitionResume();
            sessionInvalidatePrecheck();
            Serial.println(ok ? "Filesystem formatted." : "Format did not complete.");
        } else if (command.startsWith("PURGE_RAW ") && command.endsWith(" CONFIRM")) {
            String id = command.substring(10, command.length() - 8);
            acquisitionSuspend();
            bool ok = storagePurgeRawConfirmed(id);
            acquisitionResume();
            sessionInvalidatePrecheck();
            Serial.println(ok ? "Raw file removed; summary retained." : "Purge did not complete.");
        } else
            Serial.println(HELP);
        command = "";
    }
}

void keepFrontEndRunning() {
    // A converter that lost its supply or its clock for a moment answers again after a reset. While no session
    // runs this tries again every five seconds. A session in progress is left alone: it fails its own checks.
    if (sessionBusy())
        return;
    const AcquisitionStatus now = acquisitionGetStatus();
    if (now.ready) {
        if (!wasReady)
            Serial.println("Front end running.");
        wasReady = true;
        return;
    }
    if (millis() - retryAt < 5000)
        return;
    retryAt = millis();
    if (wasReady)
        Serial.printf("Front end stopped: %s. Trying again every 5 s.\n", now.error ? now.error : "");
    wasReady = false;
    acquisitionSuspend();
    if (acquisitionResume())
        sessionInvalidatePrecheck();
}
} // namespace
void appInit() {
    Serial.begin(115200);
    delay(300);
    Serial.printf("\nSHM %s, %s: N16R8, %s\n", SHM_FW_VERSION, SHM_BOARD_NAME, SHM_FRONT_END_NAME);
    if (SHM_SIMULATED)
        Serial.println("*** SIMULATED FRONT END: every reading is made up. Nothing this build records is a measurement. ***");
    storageBegin();
    calibrationBegin();
    sessionBegin();
    wasReady = acquisitionBegin(sessionOnSample);
    if (!wasReady)
        Serial.printf("Front end not running: %s\n", acquisitionGetStatus().error);
    retryAt = millis();
    wifiManagerBegin();
    WebApiCallbacks api{};
    api.getJson = sessionGetJson;
    api.postForm = sessionPost;
    api.openDownload = download;
    api.isCapturing = sessionBusy;
    webServerConfigure(api);
    webServerBegin();
    if (!storageReady())
        Serial.println("LittleFS not mounted. For a new/blank device, explicitly send "
                       "FORMAT_ERASE_ALL. This erases all recordings.");
    Serial.println("Send HELP for the serial commands.");
}
void appUpdate() {
    sessionUpdate();
    webServerUpdate();
    wifiManagerUpdate();
    serialCommands();
    keepFrontEndRunning();
    delay(1);
}
