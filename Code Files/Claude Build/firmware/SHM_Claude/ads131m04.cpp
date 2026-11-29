#include "config.h"
#if !defined(SHM_SIMULATED_FRONTEND) // sim_frontend.cpp supplies these functions in a simulated build
#include <Arduino.h>
#include <SPI.h>
#include "soc/gpio_sig_map.h"
#include "esp32-hal-matrix.h"
#include "ads131m04.h"
#include "board.h"

namespace {
SPIClass bus(FSPI);
const SPISettings busSettings(SHM_SPI_HZ, MSBFIRST, SPI_MODE1);
char lastError[112] = "";
uint32_t crcErrors = 0, framesWithoutNewData = 0;
bool busOpen = false;

constexpr uint16_t CMD_NULL = 0x0000;
constexpr uint8_t REG_ID = 0x00, REG_MODE = 0x02, REG_CLOCK = 0x03, REG_GAIN = 0x04;
constexpr uint16_t MODE_RUN = 0x0110;      // reset value 0510h with the RESET flag (bit 10) cleared: 24-bit words, CCITT CRC
constexpr uint16_t STATUS_RESET = 1u << 10;
constexpr uint16_t STATUS_NEW_DATA = 0x000F; // DRDY3 to DRDY0: new data available, one bit per channel
constexpr unsigned FRAME_BYTES = 18;       // six 24-bit words

uint16_t readRegisterCommand(uint8_t address) {
    return 0xA000 | (uint16_t(address) << 7);
}
uint16_t writeRegisterCommand(uint8_t address) {
    return 0x6000 | (uint16_t(address) << 7);
}

uint16_t crcCcitt(const uint8_t *data, size_t length) {
    uint16_t crc = 0xFFFF;
    for (size_t i = 0; i < length; ++i) {
        crc ^= uint16_t(data[i]) << 8;
        for (int bit = 0; bit < 8; ++bit)
            crc = (crc & 0x8000) ? uint16_t((crc << 1) ^ 0x1021) : uint16_t(crc << 1);
    }
    return crc;
}

void setSync(bool level) {
    // One line on the shared-bus board; three lines written back to back on the other (well inside one clock period apart).
    for (unsigned adc = 0; adc < 3; ++adc)
        if (adc == 0 || SHM_ADC[adc].sync != SHM_ADC[0].sync)
            digitalWrite(SHM_ADC[adc].sync, level);
}

void exchange(unsigned adc, uint16_t command, uint16_t value, uint8_t *received) {
    uint8_t out[FRAME_BYTES] = {uint8_t(command >> 8), uint8_t(command), 0, uint8_t(value >> 8), uint8_t(value), 0};
    if (!SHM_SHARED_BUS)
        pinMatrixInAttach(SHM_ADC[adc].miso, FSPIQ_IN_IDX, false);
    digitalWrite(SHM_ADC[adc].cs, LOW);
    bus.transferBytes(out, received, FRAME_BYTES);
    digitalWrite(SHM_ADC[adc].cs, HIGH);
}

uint16_t readRegister(unsigned adc, uint8_t address) {
    uint8_t in[FRAME_BYTES];
    exchange(adc, readRegisterCommand(address), 0, in);
    exchange(adc, CMD_NULL, 0, in); // the answer comes in the first word of the next frame
    return uint16_t(in[0]) << 8 | in[1];
}

void writeRegister(unsigned adc, uint8_t address, uint16_t value) {
    uint8_t in[FRAME_BYTES];
    exchange(adc, writeRegisterCommand(address), value, in);
}

bool fail(const char *format, unsigned adc, unsigned value) {
    snprintf(lastError, sizeof lastError, format, char('A' + adc), value);
    return false;
}
} // namespace

const char *adsLastError() {
    return lastError;
}
uint32_t adsCrcErrors() {
    return crcErrors;
}
uint32_t adsFramesWithoutNewData() {
    return framesWithoutNewData;
}

void adsSelfTest(bool on) {
    for (int8_t pin : SHM_PIN_SELF_TEST)
        digitalWrite(pin, on);
}

void adsSynchronise() {
    setSync(LOW);
    delayMicroseconds(4); // 32 clock periods at 8 MHz: more than 1, fewer than 2048
    setSync(HIGH);
}

bool adsBeginAll() {
    lastError[0] = 0;
    for (unsigned adc = 0; adc < 3; ++adc) {
        pinMode(SHM_ADC[adc].cs, OUTPUT);
        digitalWrite(SHM_ADC[adc].cs, HIGH);
        pinMode(SHM_ADC[adc].sync, OUTPUT);
        digitalWrite(SHM_ADC[adc].sync, HIGH);
        pinMode(SHM_PIN_SELF_TEST[adc], OUTPUT);
        digitalWrite(SHM_PIN_SELF_TEST[adc], LOW);
    }
    pinMode(SHM_PIN_DRDY, INPUT);

    // Converter clock: LEDC channel 0 at one-bit resolution divides the 80 MHz bus clock by exactly ten.
    if (!ledcAttachChannel(SHM_ADC[0].clk, SHM_ADC_CLOCK_HZ, 1, 0)) {
        snprintf(lastError, sizeof lastError, "converter clock: LEDC could not make %lu Hz", (unsigned long)SHM_ADC_CLOCK_HZ);
        return false;
    }
    ledcWrite(SHM_ADC[0].clk, 1);
    if (!busOpen) {
        bus.begin(SHM_ADC[0].sclk, SHM_ADC[0].miso, SHM_ADC[0].mosi, -1);
        bus.beginTransaction(busSettings); // the bus has no other user: it stays claimed
        busOpen = true;
    }
    if (!SHM_SHARED_BUS) {
        for (unsigned adc = 1; adc < 3; ++adc) {
            pinMode(SHM_ADC[adc].clk, OUTPUT);
            pinMatrixOutAttach(SHM_ADC[adc].clk, LEDC_LS_SIG_OUT0_IDX, false, false);
            pinMode(SHM_ADC[adc].sclk, OUTPUT);
            pinMatrixOutAttach(SHM_ADC[adc].sclk, FSPICLK_OUT_IDX, false, false);
            pinMode(SHM_ADC[adc].mosi, OUTPUT);
            pinMatrixOutAttach(SHM_ADC[adc].mosi, FSPID_OUT_IDX, false, false);
            pinMode(SHM_ADC[adc].miso, INPUT);
        }
    }

    setSync(LOW);
    delay(2); // 16000 clock periods: a reset needs 2048
    setSync(HIGH);
    delay(10);

    for (unsigned adc = 0; adc < 3; ++adc) {
        uint16_t id = readRegister(adc, REG_ID);
        if ((id >> 8) != 0x24)
            return fail("converter %c: no ADS131M04 answered (ID register 0x%04X, expected 0x24xx)", adc, id);
        uint16_t clock = readRegister(adc, REG_CLOCK);
        if (clock != 0x0F0E) {
            writeRegister(adc, REG_CLOCK, 0x0F0E);
            clock = readRegister(adc, REG_CLOCK);
            if (clock != 0x0F0E)
                return fail("converter %c: CLOCK register reads 0x%04X, expected 0x0F0E", adc, clock);
        }
        writeRegister(adc, REG_GAIN, 0x0000); // gain 1 on every channel
        writeRegister(adc, REG_MODE, MODE_RUN);
        uint16_t mode = readRegister(adc, REG_MODE);
        if (mode != MODE_RUN)
            return fail("converter %c: MODE register reads 0x%04X, expected 0x0110", adc, mode);
    }
    adsSynchronise();
    return true;
}

void adsStopAll() {
    adsSelfTest(false);
}

bool adsReadAll(AdsFrame frames[3]) {
    bool ok = true;
    for (unsigned adc = 0; adc < 3; ++adc) {
        uint8_t in[FRAME_BYTES];
        exchange(adc, CMD_NULL, 0, in);
        AdsFrame &frame = frames[adc];
        frame.status = uint16_t(in[0]) << 8 | in[1];
        for (unsigned channel = 0; channel < 3; ++channel) {
            const uint8_t *word = in + 3 + 3 * channel;
            int32_t value = int32_t(uint32_t(word[0]) << 16 | uint32_t(word[1]) << 8 | word[2]);
            frame.counts[channel] = (value & 0x800000) ? value - 0x1000000 : value;
        }
        frame.crcOk = crcCcitt(in, 15) == (uint16_t(in[15]) << 8 | in[16]);
        if (!frame.crcOk)
            ++crcErrors;
        if (!(frame.status & STATUS_NEW_DATA))
            ++framesWithoutNewData;
        if (frame.status & STATUS_RESET) {
            fail("converter %c reset itself while running (status 0x%04X): supply or clock fault", adc, frame.status);
            ok = false;
        }
    }
    return ok;
}
#endif // !SHM_SIMULATED_FRONTEND
