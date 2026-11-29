# 04 - Pin map, nets and parts list (schematic revision A)

Taken from the netlist exported from the published schematic on 2026-11-27.

## ESP32-S3-WROOM-1-N16R8 pin contract for firmware

| Net | GPIO | Module pad | Direction | Goes to |
| --- | --- | --- | --- | --- |
| ADC_DRDY_A / B / C | 4 / 5 / 6 | 4 / 5 / 6 | in | DRDY of U5 / U6 / U7 (active low) |
| ACC_ST | 7 | 7 | out | self-test of all three ADXL335 (1 k each, 100 k pull-down) |
| ADC_CS_B | 9 | 17 | out | U6 chip select (10 k pull-up) |
| ADC_CS_A | 10 | 18 | out | U5 chip select (10 k pull-up) |
| MCU_MOSI -> ADC_MOSI | 11 | 19 | out | DIN of all three converters, through R9 33R |
| MCU_SCLK -> ADC_SCLK | 12 | 20 | out | SCLK of all three, through R8 33R |
| ADC_MISO | 13 | 21 | in | DOUT of all three (high impedance unless selected) |
| ADC_CS_C | 14 | 22 | out | U7 chip select (10 k pull-up) |
| MCU_ADC_CLK -> ADC_CLK | 21 | 23 | out | CLKIN of all three, through R10 33R; 8.000 MHz, 50 % duty |
| ADC_SYNC | 47 | 24 | out | SYNC/RESET of all three (10 k pull-up, active low) |
| LED_STATUS | 2 | 38 | out | D2 through 1 k, high = on |
| USB_DM / USB_DP | 19 / 20 | 13 / 14 | - | USB-C through 22R and the ESD array |
| UART_TX / UART_RX | 43 / 44 | 37 / 36 | - | J2 pins 2 / 3 (pin 1 = GND) |
| BOOT | 0 | 27 | in | SW2 to GND, 10 k pull-up |
| EN | - | 3 | in | SW1 to GND, 10 k / 1 uF |

Not connected on purpose: GPIO1, 3, 8, 15-18, 35-42, 45, 46, 48. GPIO35/36/37 belong to the module's PSRAM.
The old MPU-6050 profile (I2C on GPIO8-11) does not apply to this board.

Firmware outline for the converters: drive 8 MHz on GPIO21 (LEDC, 80 MHz / 10), pulse ADC_SYNC low for more than
2048 clock periods once to reset all three, set OSR and gain 1 on each over SPI (mode 1, CPOL 0 / CPHA 1), pulse
ADC_SYNC low for one to 2047 clock periods to align them, then on each ADC_DRDY_A falling edge read U5, U6 and
U7 in turn. Channels 0, 1, 2 are X, Y, Z; channel 3 is grounded and can be disabled. The reset and sync pulse
lengths are from the ADS131M04 timing table (6.6). SPI mode 1 follows from the same table (DIN is sampled on the
falling SCLK edge, DOUT changes on the rising edge); confirm it against the datasheet's interface section when
the driver is written. None of this has been run on hardware.

## Sensor channel nets (A shown; B and C are the same with U3/U6 and U4/U7)

| Net | Members |
| --- | --- |
| VS_A | R11 (from +3.3VA), C11, C12, U2 pins 14 and 15, R12 |
| VMID_A | R12, R13, C16, U5 AIN0N (4), AIN1N (5), AIN2N (8) |
| ACC_A_X | U2 XOUT (12), C13, TP11, U5 AIN0P (3) |
| ACC_A_Y | U2 YOUT (10), C14, TP12, U5 AIN1P (6) |
| ACC_A_Z | U2 ZOUT (8), C15, TP13, U5 AIN2P (7) |
| GND | U2 COM (3, 5, 6, 7) and exposed pad (17), U5 AGND, DGND, AIN3P, AIN3N |

## Test pads

| Pad | Net | Pad | Net |
| --- | --- | --- | --- |
| TP1 | +5V | TP9 | ADC_CLK |
| TP2 | +3.3V | TP10 | ADC_SYNC |
| TP3 | +3.3VA | TP11 / 12 / 13 | sensor A X / Y / Z |
| TP4, TP5 | GND | TP21 / 22 / 23 | sensor B X / Y / Z |
| TP6 | ADC_SCLK | TP31 / 32 / 33 | sensor C X / Y / Z |
| TP7 | ADC_MOSI | | |
| TP8 | ADC_MISO | | |

The analog pads sit on 32 kOhm nodes: probe them with a 10 MOhm probe, not a 1 MOhm input.

## Parts list (from `BOM.csv`)

83 assembled parts, 19 test pads and 3 mounting holes. Stock is unconfirmed; see the research ledger.

| References | Qty | Value | Rating | Footprint | Manufacturer | MPN | LCSC |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| C1, C6 | 2 | 4.7uF | X5R 25V 10% | C_0805_2012Metric | Murata | GRM21BR61E475KA12L |  |
| C2 | 1 | 10uF | X5R 25V 10% | C_0805_2012Metric | Murata | GRM21BR61E106KA73L |  |
| C3 | 1 | 22uF | X5R 10V 20% | C_0805_2012Metric | Murata | GRM21BR61A226ME44L |  |
| C4, C12, C22, C32 | 4 | 100nF | X7R 50V 10% | C_0603_1608Metric | Murata | GRM188R71H104KA93D |  |
| C5, C7, C11, C16, C17, C18, C21, C26, C27, C28, C31, C36, C37, C38 | 14 | 1uF | X7R 25V 10% | C_0603_1608Metric | Murata | GRM188R71E105KA12D |  |
| C13, C14, C15, C23, C24, C25, C33, C34, C35 | 9 | 100nF C0G | C0G/NP0 50V 5% - do not substitute X7R | C_0805_2012Metric | Murata | GRM21B5C1H104JA01L |  |
| C19, C29, C39 | 3 | 220nF | X7R 16V 10% | C_0603_1608Metric | Murata | GRM188R71C224KA01D |  |
| D1 | 1 | PWR green |  | LED_0603_1608Metric | Wurth Elektronik | 150060GS75000 |  |
| D2 | 1 | STATUS red |  | LED_0603_1608Metric | Wurth Elektronik | 150060RS75000 |  |
| F1 | 1 | 0.75A hold PTC | 0.75 A hold, 1.5 A trip, 16 V | Fuse_1206_3216Metric | Littelfuse | 1206L075/16WR | C371166 |
| H1, H2, H3 | 3 | M3 |  | MountingHole_3.2mm_M3 |  |  |  |
| J1 | 1 | USB4105-GF-A |  | USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal | GCT | USB4105-GF-A |  |
| J2 | 1 | UART 3V3 |  | PinHeader_1x03_P2.54mm_Vertical | Wurth Elektronik | 61300311121 |  |
| R1, R2 | 2 | 5k1 | 1% 0.1W | R_0603_1608Metric | Yageo | RC0603FR-075K1L |  |
| R3, R4 | 2 | 22R | 1% 0.1W | R_0603_1608Metric | Yageo | RC0603FR-0722RL |  |
| R5 | 1 | 4R7 | 1% 0.1W | R_0603_1608Metric | Yageo | RC0603FR-074R7L |  |
| R6, R7, R41, R42, R43, R44 | 6 | 10k | 1% 0.1W | R_0603_1608Metric | Yageo | RC0603FR-0710KL |  |
| R8, R9, R10 | 3 | 33R | 1% 0.1W | R_0603_1608Metric | Yageo | RC0603FR-0733RL |  |
| R11, R21, R31 | 3 | 10R | 1% 0.1W | R_0603_1608Metric | Yageo | RC0603FR-0710RL |  |
| R12, R13, R14, R22, R23, R24, R32, R33, R34, R47 | 10 | 1k | 1% 0.1W | R_0603_1608Metric | Yageo | RC0603FR-071KL |  |
| R45, R48, R49, R50 | 4 | 100k | 1% 0.1W | R_0603_1608Metric | Yageo | RC0603FR-07100KL |  |
| R46 | 1 | 2k2 | 1% 0.1W | R_0603_1608Metric | Yageo | RC0603FR-072K2L |  |
| SW1 | 1 | RESET |  | SW_SPST_TL3342 | E-Switch | TL3342F160QG |  |
| SW2 | 1 | BOOT |  | SW_SPST_TL3342 | E-Switch | TL3342F160QG |  |
| TP1 | 1 | +5V |  | TestPoint_Pad_D1.5mm |  |  |  |
| TP2 | 1 | +3.3V |  | TestPoint_Pad_D1.5mm |  |  |  |
| TP3 | 1 | +3.3VA |  | TestPoint_Pad_D1.5mm |  |  |  |
| TP4, TP5 | 2 | GND |  | TestPoint_Pad_D1.5mm |  |  |  |
| TP6 | 1 | ADC_SCLK |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP7 | 1 | ADC_MOSI |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP8 | 1 | ADC_MISO |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP9 | 1 | ADC_CLK |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP10 | 1 | ADC_SYNC |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP11 | 1 | A_X |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP12 | 1 | A_Y |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP13 | 1 | A_Z |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP21 | 1 | B_X |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP22 | 1 | B_Y |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP23 | 1 | B_Z |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP31 | 1 | C_X |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP32 | 1 | C_Y |  | TestPoint_Pad_D1.0mm |  |  |  |
| TP33 | 1 | C_Z |  | TestPoint_Pad_D1.0mm |  |  |  |
| U1 | 1 | ESP32-S3-WROOM-1-N16R8 |  | ESP32-S3-WROOM-1 | Espressif Systems | ESP32-S3-WROOM-1-N16R8 |  |
| U2, U3, U4 | 3 | ADXL335BCPZ |  | Analog_LFCSP-16-1EP_4x4mm_P0.65mm_EP2.35x2.35mm | Analog Devices | ADXL335BCPZ-RL7 | C34439 |
| U5, U6, U7 | 3 | ADS131M04IPWR |  | TSSOP-20_4.4x6.5mm_P0.65mm | Texas Instruments | ADS131M04IPWR | C2862562 |
| U8 | 1 | AP7361C-33E-13 |  | SOT-223-3_TabPin2 | Diodes Incorporated | AP7361C-33E-13 | C500795 |
| U9 | 1 | LP5907MFX-3.3/NOPB |  | SOT-23-5 | Texas Instruments | LP5907MFX-3.3/NOPB | C80670 |
| U10 | 1 | USBLC6-2SC6 |  | SOT-23-6 | STMicroelectronics | USBLC6-2SC6 | C7519 |
