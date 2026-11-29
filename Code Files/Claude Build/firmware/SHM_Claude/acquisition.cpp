#include <Arduino.h>
#include <atomic>
#include <esp_timer.h>
#include "acquisition.h"
#include "ads131m04.h"
#include "board.h"
#include "config.h"
#include "decimator_coeffs.h"

// Front end of the Claude Build boards: three ADXL335, each read by its own ADS131M04.
// Every data-ready edge of converter A (3906.25 per second) the three converters are read; a 352-tap low-pass
// divides that by 39. Each output instant gives three RawRecords (sensor 1, 2, 3) with the same time stamp, the
// MCU time of the data-ready edge of the newest sample in the filter. The filter's delay (44.9 ms) is constant and
// is not removed from the time stamp. Each record is turned into the node frame (board.h) before it is stored.
// The record format is the GPT Build's SHMRAW2, so session.cpp is unchanged.
//
// In a simulated build (SHM_SIMULATED_FRONTEND) there is no data-ready line. The conversions that are due are
// counted from the microsecond clock, one every 256 microseconds, and sim_frontend.cpp supplies their values.
namespace {
constexpr unsigned CHANNELS = 9;
AcquisitionStatus status{};
portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
AcquisitionSink sink = nullptr;
std::atomic<bool> pauseRequested{false}, pauseAck{false};
TaskHandle_t handle = nullptr;

volatile uint64_t edgeUs = 0;
volatile uint32_t edgeCount = 0;
uint32_t handledEdges = 0, lostEdges = 0;

float history[CHANNELS][SHM_FIR_TAPS];
unsigned writeAt = 0, sinceOutput = 0, primed = 0;
bool blockClipped[3] = {false, false, false};
uint32_t sampleIndex[3] = {0, 0, 0};
uint32_t cycle = 0;

// Averaging on request (self-test, calibration). The caller clears the sums while `wanted` is zero, then sets it;
// the task adds the next `wanted` stored samples, clears `wanted` and gives the semaphore.
struct {
    std::atomic<uint32_t> wanted{0};
    uint32_t taken = 0;
    double sum[3][3], squares[3][3];
} averaging;
SemaphoreHandle_t averagingDone = nullptr;

#if defined(SHM_SIMULATED_FRONTEND)
constexpr uint64_t SIM_CONVERSION_US = 256; // 1 / 3906.25 s exactly
esp_timer_handle_t simTimer = nullptr;
uint64_t simStartUs = 0, simProduced = 0;
void onSimulatedTick(void *) {
    if (handle)
        xTaskNotifyGive(handle);
}
#else
void IRAM_ATTR onDataReady() {
    edgeUs = esp_timer_get_time();
    edgeCount = edgeCount + 1;
    BaseType_t woken = pdFALSE;
    if (handle)
        vTaskNotifyGiveFromISR(handle, &woken);
    if (woken)
        portYIELD_FROM_ISR();
}
#endif

void restartFilter() {
    memset(history, 0, sizeof history);
    writeAt = sinceOutput = primed = 0;
    for (unsigned s = 0; s < 3; ++s) {
        blockClipped[s] = false;
        sampleIndex[s] = 0;
    }
    portENTER_CRITICAL(&mux);
    handledEdges = edgeCount;
    portEXIT_CRITICAL(&mux);
}

float filtered(unsigned channel) {
    // history[writeAt - 1] is the newest sample; SHM_FIR is symmetric, so the order of the taps does not matter.
    double sum = 0;
    unsigned at = writeAt;
    for (unsigned tap = 0; tap < SHM_FIR_TAPS; ++tap) {
        at = at ? at - 1 : SHM_FIR_TAPS - 1;
        sum += double(SHM_FIR[tap]) * history[channel][at];
    }
    return float(sum);
}

void fault(const char *message) {
    portENTER_CRITICAL(&mux);
    status.ready = false;
    status.error = message;
    portEXIT_CRITICAL(&mux);
    pauseRequested = true;
    digitalWrite(SHM_PIN_LED_STATUS, LOW);
}

// One conversion of the three converters: into the filter, and every 39th time out as three records.
bool handleConversion(uint64_t stamp) {
    AdsFrame frames[3];
    if (!adsReadAll(frames)) {
        fault(adsLastError());
        return false;
    }
    for (unsigned s = 0; s < 3; ++s)
        for (unsigned a = 0; a < 3; ++a) {
            int32_t value = frames[s].counts[a];
            history[3 * s + a][writeAt] = float(value);
            if (abs(value >> 8) >= SHM_CLIP_COUNTS)
                blockClipped[s] = true;
        }
    writeAt = (writeAt + 1) % SHM_FIR_TAPS;
    if (primed < SHM_FIR_TAPS)
        ++primed;
    if (++sinceOutput < SHM_DECIMATION)
        return true;
    sinceOutput = 0;
    if (primed < SHM_FIR_TAPS)
        return true; // the filter is still filling after a start

    uint64_t readUs = esp_timer_get_time();
    int16_t stored[3][3];
    for (unsigned s = 0; s < 3; ++s) {
        long chip[3];
        for (unsigned a = 0; a < 3; ++a) {
            long counts = lroundf(filtered(3 * s + a) / 256.0f); // 24-bit code to the 16-bit record
            chip[a] = constrain(counts, -32767L, 32767L);       // symmetric, so that a sign change cannot overflow
        }
        RawRecord r{};
        r.timestampUs = stamp;
        r.readTimestampUs = readUs;
        r.sampleIndex = sampleIndex[s]++;
        r.cycleId = cycle;
        r.sensorId = uint8_t(s + 1);
        for (unsigned i = 0; i < 3; ++i) // chip axes to the node frame
            stored[s][i] = r.xyz[i] = int16_t(SHM_NODE_AXES[s].sign[i] * chip[SHM_NODE_AXES[s].source[i]]);
        if (blockClipped[s])
            r.flags |= 1;
        blockClipped[s] = false;
        portENTER_CRITICAL(&mux);
        ++status.counts[s];
        if (r.flags)
            ++status.clips[s];
        if (!status.firstUs[s])
            status.firstUs[s] = r.timestampUs;
        status.lastUs[s] = r.timestampUs;
        for (unsigned a = 0; a < 3; ++a)
            status.latest[s][a] = r.xyz[a];
        if (status.counts[s] > 1)
            status.fsEstimateHz[s] = double(status.counts[s] - 1) * 1e6 / double(status.lastUs[s] - status.firstUs[s]);
        portEXIT_CRITICAL(&mux);
        if (sink)
            sink(r);
    }
    const uint32_t wanted = averaging.wanted.load();
    if (wanted) {
        for (unsigned s = 0; s < 3; ++s)
            for (unsigned a = 0; a < 3; ++a) {
                averaging.sum[s][a] += stored[s][a];
                averaging.squares[s][a] += double(stored[s][a]) * stored[s][a];
            }
        if (++averaging.taken >= wanted) {
            averaging.wanted = 0;
            xSemaphoreGive(averagingDone);
        }
    }
    ++cycle;
    if ((cycle & 31) == 0)
        digitalWrite(SHM_PIN_LED_ACT, (cycle >> 5) & 1);
    return true;
}

void task(void *) {
    for (;;) {
        if (pauseRequested) {
            pauseAck = true;
            vTaskDelay(1);
            continue;
        }
        pauseAck = false;
        if (!ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(100))) {
            fault(SHM_SIMULATED ? "the simulated conversion clock stopped for 100 ms"
                                : "no data-ready edge from converter A for 100 ms");
            continue;
        }
#if defined(SHM_SIMULATED_FRONTEND)
        const uint64_t due = (uint64_t(esp_timer_get_time()) - simStartUs) / SIM_CONVERSION_US;
        if (due - simProduced > 400) { // held up for a tenth of a second: those conversions are gone, as on hardware
            lostEdges += uint32_t(due - simProduced - 1);
            simProduced = due - 1;
        }
        while (simProduced < due && !pauseRequested) {
            ++simProduced;
            if (!handleConversion(simStartUs + simProduced * SIM_CONVERSION_US))
                break;
        }
#else
        portENTER_CRITICAL(&mux);
        uint64_t stamp = edgeUs;
        uint32_t edges = edgeCount;
        portEXIT_CRITICAL(&mux);
        uint32_t pending = edges - handledEdges;
        handledEdges = edges;
        if (pending > 1)
            lostEdges += pending - 1; // the task was late: those conversions are gone
        handleConversion(stamp);
#endif
    }
}

bool startFrontEnd() {
    pinMode(SHM_PIN_LED_STATUS, OUTPUT);
    pinMode(SHM_PIN_LED_ACT, OUTPUT);
    digitalWrite(SHM_PIN_LED_ACT, LOW);
    bool ok = adsBeginAll();
    if (ok) {
        restartFilter();
#if defined(SHM_SIMULATED_FRONTEND)
        if (!simTimer) {
            esp_timer_create_args_t arguments = {};
            arguments.callback = onSimulatedTick;
            arguments.dispatch_method = ESP_TIMER_TASK;
            arguments.name = "shm-sim";
            arguments.skip_unhandled_events = true;
            ok = esp_timer_create(&arguments, &simTimer) == ESP_OK;
        }
        if (ok) {
            esp_timer_stop(simTimer); // not running after a suspend; the error that gives is of no interest
            simStartUs = uint64_t(esp_timer_get_time());
            simProduced = 0;
            ok = esp_timer_start_periodic(simTimer, 1000) == ESP_OK; // wakes the task; the conversions come from the clock
        }
#else
        attachInterrupt(digitalPinToInterrupt(SHM_PIN_DRDY), onDataReady, FALLING);
#endif
    }
    digitalWrite(SHM_PIN_LED_STATUS, ok);
    return ok;
}
} // namespace

bool acquisitionBegin(AcquisitionSink callback) {
    sink = callback;
    status = {};
    status.error = "";
    if (!averagingDone)
        averagingDone = xSemaphoreCreateBinary();
    if (!averagingDone || xTaskCreatePinnedToCore(task, "shm-acquisition", 6144, nullptr, 20, &handle, 1) != pdPASS) {
        status.error = "acquisition task allocation";
        return false;
    }
    pauseRequested = true; // the task idles until the converters answer
    status.ready = startFrontEnd();
    if (!status.ready) {
        status.error = adsLastError();
        return false;
    }
    pauseAck = false;
    pauseRequested = false;
    return true;
}

AcquisitionStatus acquisitionGetStatus() {
    portENTER_CRITICAL(&mux);
    auto copy = status;
    portEXIT_CRITICAL(&mux);
    return copy;
}

uint32_t acquisitionLostConversions() {
    return lostEdges;
}

void acquisitionSuspend() {
    if (!handle)
        return;
    pauseRequested = true;
    while (!pauseAck)
        vTaskDelay(1);
#if defined(SHM_SIMULATED_FRONTEND)
    if (simTimer)
        esp_timer_stop(simTimer);
#else
    detachInterrupt(digitalPinToInterrupt(SHM_PIN_DRDY));
#endif
    adsStopAll();
}

bool acquisitionResume() {
    if (!handle)
        return false;
    bool ok = startFrontEnd();
    portENTER_CRITICAL(&mux);
    status = {};
    status.ready = ok;
    status.error = ok ? "" : adsLastError();
    portEXIT_CRITICAL(&mux);
    if (ok) {
        pauseAck = false;
        pauseRequested = false;
    }
    return ok;
}

bool acquisitionMean(uint32_t samples, float mean[3][3], float deviation[3][3]) {
    if (!averagingDone || !samples || !acquisitionGetStatus().ready)
        return false;
    averaging.wanted = 0;
    xSemaphoreTake(averagingDone, 0); // drop a signal left by a request that timed out
    memset(averaging.sum, 0, sizeof averaging.sum);
    memset(averaging.squares, 0, sizeof averaging.squares);
    averaging.taken = 0;
    averaging.wanted = samples;
    if (xSemaphoreTake(averagingDone, pdMS_TO_TICKS(samples * 10 + 2000)) != pdTRUE) {
        averaging.wanted = 0;
        return false;
    }
    for (unsigned s = 0; s < 3; ++s)
        for (unsigned a = 0; a < 3; ++a) {
            const double m = averaging.sum[s][a] / samples;
            const double variance = averaging.squares[s][a] / samples - m * m;
            mean[s][a] = float(m);
            deviation[s][a] = float(sqrt(variance > 0 ? variance : 0));
        }
    return true;
}

bool acquisitionSelfTest(float shiftG[3][3]) {
    // ADXL335 self-test: with ST high each output moves (data sheet, typical at 3 V: -1.08 g on X, +1.08 g on Y,
    // +1.83 g on Z, within about half to double; in g it grows with the square of the supply, so about 1.2 times that
    // at 3.3 V). Reported for a person to judge; nothing is rejected on it.
    float before[3][3], during[3][3], spread[3][3];
    if (!acquisitionMean(30, before, spread))
        return false;
    adsSelfTest(true);
    vTaskDelay(pdMS_TO_TICKS(250)); // the output filter and the 90 ms of the decimation filter settle
    const bool ok = acquisitionMean(30, during, spread);
    adsSelfTest(false);
    if (!ok)
        return false;
    for (unsigned s = 0; s < 3; ++s)
        for (unsigned i = 0; i < 3; ++i) // the records are in the node frame: turn the shift back to the chip's axes
            shiftG[s][SHM_NODE_AXES[s].source[i]] =
                SHM_NODE_AXES[s].sign[i] * (during[s][i] - before[s][i]) / float(SHM_COUNTS_PER_G);
    return true;
}
