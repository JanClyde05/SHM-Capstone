# Changes in version 2: the instrument becomes three ADXL335 accelerometers

Written 2026-11-28 by Claude (AI assistant). Source: `SHM_Research_Claude_Revision_v1.docx` (not modified).
Result: `SHM_Research_Claude_Revision_v2_ADXL335.docx` and `.pdf`, 80 pages, 15,384 words.

42 paragraphs differ from version 1: 39 in the text and tables, 3 in the reference list (one entry removed, two added). Paragraph numbers are positions in version 1's file, as in
`CHANGES_BEFORE_AFTER.md` and `HARDWARE_ADDENDUM.md`. Six figures were replaced; they are listed at the end.

## Paragraph 177 (ABSTRACT)

**Before**

> This developmental study aims to develop and field-evaluate a localized system for recording roadway-deck vibration-frequency indicators on Buntun Bridge in Tuguegarao City, Cagayan. The design uses one PCB carrying an ESP32-S3 and three co-located triaxial MPU-6050 IMU ICs, secured at one predeclared roadway-deck station subject to survey, safe mounting, and site authorization. Each field session will last 10 minutes while a separate observer tallies vehicles from a safe viewpoint. Pilot counts will define and freeze the site-specific NEAR_ZERO, MEDIUM, and HEAVY traffic groups before formal collection. Each vibration record will be divided into ten 60-second analysis windows. Arduino IDE firmware will poll the three channels sequentially, timestamp the X, Y, and Z readings, and apply mean removal, a Hann window, FFT magnitude, and selection of the largest positive-frequency bin within a predeclared band. Each session will be summarized per channel and axis by the median of its ten valid window estimates. The mean and sample standard deviation of the accepted sessions will describe the baseline spread, and a separate two-standard-deviation band will prompt review only. The study evaluates acquisition, repeatability, and visualization; it does not diagnose damage or assess bridge safety.

**After**

> This developmental study aims to develop and field-evaluate a localized system for recording roadway-deck vibration-frequency indicators on Buntun Bridge in Tuguegarao City, Cagayan. The design uses one PCB carrying an ESP32-S3 and three co-located triaxial ADXL335 MEMS accelerometers, each digitized by its own 24-bit converter on a common clock, secured at one predeclared roadway-deck station subject to survey, safe mounting, and site authorization. Each field session will last 10 minutes while a separate observer tallies vehicles from a safe viewpoint. Pilot counts will define and freeze the site-specific NEAR_ZERO, MEDIUM, and HEAVY traffic groups before formal collection. Each vibration record will be divided into ten 60-second analysis windows. Arduino IDE firmware will read the three channels at the same sampling instants, reduce the converter output to about 100 samples per second, timestamp the X, Y, and Z readings, and apply mean removal, a Hann window, FFT magnitude, and selection of the largest positive-frequency bin within a predeclared band. Each session will be summarized per channel and axis by the median of its ten valid window estimates. The mean and sample standard deviation of the accepted sessions will describe the baseline spread, and a separate two-standard-deviation band will prompt review only. The study evaluates acquisition, repeatability, and visualization; it does not diagnose damage or assess bridge safety.

## Paragraph 179 (ABSTRACT)

**Before**

> Keywords: Buntun Bridge; roadway-deck vibration; dominant spectral frequency; FFT; MEMS IMU

**After**

> Keywords: Buntun Bridge; roadway-deck vibration; dominant spectral frequency; FFT; MEMS accelerometer

## Paragraph 189 (1.1 Introduction)

**Before**

> Published bridge-monitoring studies describe varied sensor, data-acquisition, embedded-processing, and communication architectures, including low-cost MEMS-based field systems (Komarizadehasl et al., 2022a; Hidalgo-Fort et al., 2024; Giermann et al., 2025). Measurement limitations and deployment conditions need to be evaluated for each implementation. This study develops and field-evaluates a localized prototype using MEMS IMUs, an ESP32-S3, Arduino IDE firmware, and web visualization on Buntun Bridge. It characterizes dominant spectral-frequency indicators under the observed NEAR_ZERO, MEDIUM, and HEAVY traffic categories; it does not evaluate existing inspection practices or claim to replace structural inspection.

**After**

> Published bridge-monitoring studies describe varied sensor, data-acquisition, embedded-processing, and communication architectures, including low-cost MEMS-based field systems (Komarizadehasl et al., 2022a; Hidalgo-Fort et al., 2024; Giermann et al., 2025). Measurement limitations and deployment conditions need to be evaluated for each implementation. This study develops and field-evaluates a localized prototype using MEMS accelerometers, an ESP32-S3, Arduino IDE firmware, and web visualization on Buntun Bridge. It characterizes dominant spectral-frequency indicators under the observed NEAR_ZERO, MEDIUM, and HEAVY traffic categories; it does not evaluate existing inspection practices or claim to replace structural inspection.

## Paragraph 190 (1.1 Introduction)

**Before**

> To address this applied development need, this study proposes a localized real-time frequency-monitoring system using one PCB with an ESP32-S3 and three co-located triaxial MEMS IMU ICs. The single board will be mounted at one fixed roadway-deck station. Arduino IDE firmware will poll the three channels sequentially, process each channel-axis record using the thesis’s FFT peak-selection method, and send session summaries to a web interface. A concurrent visual vehicle tally will describe the traffic observed during fixed-duration sessions. The system will characterize local dominant spectral-frequency indicators without claiming a bridge-wide modal survey, structural diagnosis, or explanation of previous bridge failures.

**After**

> To address this applied development need, this study proposes a localized real-time frequency-monitoring system using one PCB with an ESP32-S3 and three co-located triaxial MEMS accelerometer ICs, each read by its own analog-to-digital converter. The single board will be mounted at one fixed roadway-deck station. Arduino IDE firmware will read the three channels at the same sampling instants, process each channel-axis record using the thesis’s FFT peak-selection method, and send session summaries to a web interface. A concurrent visual vehicle tally will describe the traffic observed during fixed-duration sessions. The system will characterize local dominant spectral-frequency indicators without claiming a bridge-wide modal survey, structural diagnosis, or explanation of previous bridge failures.

## Paragraph 199 (1.3 Objective of the Study)

**Before**

> Develop and document a single-board prototype with three co-located triaxial MEMS IMU channels, embedded acquisition and frequency processing, session storage, and web-based reporting for one fixed roadway-deck station.

**After**

> Develop and document a single-board prototype with three co-located triaxial MEMS accelerometer channels, embedded acquisition and frequency processing, session storage, and web-based reporting for one fixed roadway-deck station.

## Paragraph 207 (1.4 Conceptual Framework of the Study)

**Before**

> In the Input stage, naturally occurring traffic and other ambient excitation produce roadway-deck vibration at the predefined Buntun Bridge station. One rigid sensing PCB carrying three co-located triaxial IMUs records that local response. A separate observer tallies vehicle passages during the same 10-minute session.

**After**

> In the Input stage, naturally occurring traffic and other ambient excitation produce roadway-deck vibration at the predefined Buntun Bridge station. One rigid sensing PCB carrying three co-located triaxial accelerometers records that local response. A separate observer tallies vehicle passages during the same 10-minute session.

## Paragraph 208 (1.4 Conceptual Framework of the Study)

**Before**

> During processing, the ESP32-S3 polls onboard IMU channels in the fixed sequence 1, 2, 3; each reading is tagged by channel, axis, sample index, timestamp, and scan-cycle ID. The session is divided into ten 60-second analysis windows. Each channel-axis window is timing-checked and processed using the fixed FFT settings. The system associates its valid window estimates with the session’s pilot-defined traffic-count group and compares the session summary with the matching baseline; a value outside the review band is flagged for human review only.

**After**

> During processing, the ESP32-S3 reads the three onboard accelerometer channels at each common sampling instant; each reading is tagged by channel, axis, sample index, timestamp, and sampling-cycle ID. The session is divided into ten 60-second analysis windows. Each channel-axis window is timing-checked and processed using the fixed FFT settings. The system associates its valid window estimates with the session’s pilot-defined traffic-count group and compares the session summary with the matching baseline; a value outside the review band is flagged for human review only.

## Paragraph 212 (1.5 Significance of the Study)

**Before**

> This study contributes a developmental prototype for localized roadway-deck vibration-frequency monitoring in the Philippines. One PCB with three co-located triaxial MEMS IMUs and an ESP32-S3 will acquire and process vibration data for web-based display. Its field reliability, long-term performance, and suitability as an alternative to existing SHM systems remain to be evaluated.

**After**

> This study contributes a developmental prototype for localized roadway-deck vibration-frequency monitoring in the Philippines. One PCB with three co-located triaxial MEMS accelerometers and an ESP32-S3 will acquire and process vibration data for web-based display. Its field reliability, long-term performance, and suitability as an alternative to existing SHM systems remain to be evaluated.

## Paragraph 217 (1.5 Significance of the Study)

**Before**

> For the academic and engineering research community, this thesis documents a localized single-board prototype and field procedure for collecting and summarizing roadway-deck vibration-frequency indicators at one fixed Buntun Bridge station using three co-located triaxial IMU channels, embedded FFT processing, and web visualization. Future work may evaluate other structures, spatial sensor arrangements, or damage-related indicators; these are outside this study.

**After**

> For the academic and engineering research community, this thesis documents a localized single-board prototype and field procedure for collecting and summarizing roadway-deck vibration-frequency indicators at one fixed Buntun Bridge station using three co-located triaxial accelerometer channels, embedded FFT processing, and web visualization. Future work may evaluate other structures, spatial sensor arrangements, or damage-related indicators; these are outside this study.

## Paragraph 220 (1.6 Scope and Delimitation)

**Before**

> This study develops and evaluates a localized frequency-monitoring system using one PCB carrying an ESP32-S3 and three co-located triaxial MEMS IMU ICs. The single board will be installed at the predefined roadway-deck station shown by the red map marker in Figure 1.2. The external field supply connects through the board’s USB-C receptacle, which also provides the ESP32-S3 USB programming connection; field summaries use the separate wireless path. Firmware polls channel 1, channel 2, and channel 3 in that order. Timestamp and scan-cycle fields support traceability; the readings are sequential, not simultaneous, and the co-located channels do not form a spatial bridge array.

**After**

> This study develops and evaluates a localized frequency-monitoring system using one PCB carrying an ESP32-S3, three co-located triaxial ADXL335 MEMS accelerometer ICs, and three ADS131M04 analog-to-digital converters, one for each accelerometer. The single board will be installed at the predefined roadway-deck station shown by the red map marker in Figure 1.2. The external field supply connects through the board’s USB-C receptacle, which also provides the ESP32-S3 USB programming connection; field summaries use the separate wireless path. The three converters run from one clock and are synchronized at start-up, so that channel 1, channel 2, and channel 3 are converted at the same instants. Timestamp and sampling-cycle fields support traceability; simultaneous conversion is a property of the design that will be confirmed on the bench, and the co-located channels do not form a spatial bridge array. The accelerometers measure acceleration only; the system has no gyroscope.

## Paragraph 226 (1.6 Scope and Delimitation)

**Before**

> The system is further limited by hardware constraints such as processing speed, memory capacity, sensor resolution, sequential acquisition, and the fact that the three IMUs are co-located on one PCB. Environmental factors such as temperature, humidity, wind, electromagnetic interference, roadway-surface condition, and vehicle-pavement interaction are not fully incorporated into the analysis; relevant conditions will be recorded as context when practicable. Data collection is also limited to the specific station, dates, and traffic sessions observed and will not capture the full range of seasonal, weather-related, spatial, or long-term structural variation.

**After**

> The system is further limited by hardware constraints such as processing speed, memory capacity, sensor resolution and noise, the part-to-part tolerance of the analog accelerometers’ sensitivity and zero-g output, and the fact that the three accelerometers are co-located on one PCB. Environmental factors such as temperature, humidity, wind, electromagnetic interference, roadway-surface condition, and vehicle-pavement interaction are not fully incorporated into the analysis; relevant conditions will be recorded as context when practicable. Data collection is also limited to the specific station, dates, and traffic sessions observed and will not capture the full range of seasonal, weather-related, spatial, or long-term structural variation.

## Paragraph 235 (1.7 Definition of Terms)

**Before**

> MEMS IMU (Micro-Electro-Mechanical Systems Inertial Measurement Unit): A device containing inertial sensors. In this study, each MPU-6050 IC provides triaxial acceleration and angular-rate channels; the frequency analysis uses acceleration data from three co-located ICs on one PCB.

**After**

> MEMS Accelerometer (Micro-Electro-Mechanical Systems Accelerometer): A micromachined sensor whose output follows the acceleration it experiences. In this study, each ADXL335 IC provides three analog acceleration outputs (X, Y, and Z) that a separate 24-bit converter digitizes; the frequency analysis uses acceleration data from three co-located ICs on one PCB. The registered title of the study uses the broader term “MEMS IMUs”; the instrument measures acceleration only and has no gyroscope.

## Paragraph 274 (2.4.3 Low-Cost MEMS Accelerometers for Bridge Monitoring)

**Before**

> Compact MEMS accelerometers have been incorporated into low-cost bridge-monitoring systems, but reported performance depends on the specific sensor, acquisition circuit, sampling, synchronization, and installation (InvenSense, 2013; Komarizadehasl et al., 2022a, 2022b; Ribeiro & Lameiras, 2019). Other studies report particular laboratory or field applications, including pedestrian-bridge monitoring and modal tests (Ali et al., 2019; El Dahr et al., 2022; Soria et al., 2016; Villacorta et al., 2021; Komarizadehasl et al., 2024). Ribeiro and Lameiras describe an MPU-6050-based device, a relevant precedent; none of these studies validates this assembled PCB, its sequential co-located channels, or its exact FFT settings.

**After**

> Compact MEMS accelerometers have been incorporated into low-cost bridge-monitoring systems, but reported performance depends on the specific sensor, acquisition circuit, sampling, synchronization, and installation (Komarizadehasl et al., 2022a, 2022b; Ribeiro & Lameiras, 2019). Other studies report particular laboratory or field applications, including pedestrian-bridge monitoring and modal tests (Ali et al., 2019; El Dahr et al., 2022; Soria et al., 2016; Villacorta et al., 2021; Komarizadehasl et al., 2024). Ribeiro and Lameiras describe an MPU-6050-based device, a related low-cost precedent; none of these studies validates this assembled PCB, its ADXL335 channels and converters, or its exact FFT settings.

## Paragraph 298 (2.6. Synthesis and Study Gap)

**Before**

> The present study uses FFT-based peak selection to produce a dominant-frequency indicator for each onboard channel-axis series at the fixed roadway-deck station. Repeated 10-minute field sessions will be grouped using locally defined NEAR_ZERO, MEDIUM, and HEAVY vehicle-count bands derived from pilot observations. Each session’s traffic count and category will be retained with the vibration data. The empirical baseline describes the observed response at the marked station during the study period; it is not an absolute structural-safety threshold or a traffic-load class. The three MPU-6050 ICs are co-located on one PCB and are polled sequentially, so their outputs are not a spatial mode-shape array or simultaneous measurements. The current code’s mean removal, symmetric Hann window, Bluestein FFT, and largest positive in-band bin are implementation facts; calibration, timing performance, repeatability, and field accuracy remain to be demonstrated.

**After**

> The present study uses FFT-based peak selection to produce a dominant-frequency indicator for each onboard channel-axis series at the fixed roadway-deck station. Repeated 10-minute field sessions will be grouped using locally defined NEAR_ZERO, MEDIUM, and HEAVY vehicle-count bands derived from pilot observations. Each session’s traffic count and category will be retained with the vibration data. The empirical baseline describes the observed response at the marked station during the study period; it is not an absolute structural-safety threshold or a traffic-load class. The three ADXL335 accelerometers are co-located on one PCB and are sampled at the same instants, but they lie within a few centimeters of one another, so their outputs are three readings at one station and not a spatial mode-shape array. The current code’s mean removal, symmetric Hann window, Bluestein FFT, and largest positive in-band bin are implementation facts; calibration, timing performance, repeatability, and field accuracy remain to be demonstrated.

## Paragraph 304 (CHAPTER III)

**Before**

> This chapter presents the methodology for developing and field-evaluating a localized real-time frequency-monitoring system for roadway-deck vibration. The proposed instrument is one PCB carrying an ESP32-S3 and three co-located triaxial IMU ICs at a fixed station. Ten-minute field sessions pair sequential vibration acquisition with a concurrent visual traffic tally; ten 60-second windows per session provide the FFT analysis records. The procedure evaluates acquisition, timing, repeatability, and visualization while remaining within the stated scope of frequency characterization rather than structural diagnosis or load-capacity assessment.

**After**

> This chapter presents the methodology for developing and field-evaluating a localized real-time frequency-monitoring system for roadway-deck vibration. The proposed instrument is one PCB carrying an ESP32-S3 and three co-located triaxial MEMS accelerometer ICs with their converters at a fixed station. Ten-minute field sessions pair simultaneous three-channel vibration acquisition with a concurrent visual traffic tally; ten 60-second windows per session provide the FFT analysis records. The procedure evaluates acquisition, timing, repeatability, and visualization while remaining within the stated scope of frequency characterization rather than structural diagnosis or load-capacity assessment.

## Paragraph 307 (3.1 General Overview)

**Before**

> The methodological sequence consists of: (1) securing site permission and safety clearance; (2) bench-checking the single PCB, USB-C power/programming path, and three onboard IMU channels; (3) installing that board at the approved, predeclared roadway-deck station in Figure 1.2; (4) collecting fixed 10-minute sessions while a separate observer tallies vehicle passages; (5) dividing each session into ten 60-second analysis windows and checking acquisition timing; (6) processing each channel-axis window with the fixed FFT peak-selection rule; (7) classifying the session from count cutoffs frozen after pilot work; (8) summarizing valid window estimates at the session level and constructing descriptive baselines; and (9) evaluating record completeness, timing, repeatability, and dashboard output. The traffic cutoffs, sampling settings, and site details will be documented before formal collection.

**After**

> The methodological sequence consists of: (1) securing site permission and safety clearance; (2) bench-checking the single PCB, USB-C power/programming path, and three onboard accelerometer channels, and recording the static +1 g and −1 g response of each axis; (3) installing that board at the approved, predeclared roadway-deck station in Figure 1.2; (4) collecting fixed 10-minute sessions while a separate observer tallies vehicle passages; (5) dividing each session into ten 60-second analysis windows and checking acquisition timing; (6) processing each channel-axis window with the fixed FFT peak-selection rule; (7) classifying the session from count cutoffs frozen after pilot work; (8) summarizing valid window estimates at the session level and constructing descriptive baselines; and (9) evaluating record completeness, timing, repeatability, and dashboard output. The traffic cutoffs, sampling settings, and site details will be documented before formal collection.

## Paragraph 311 (3.2 Study Area)

**Before**

> The red map marker identifies the proposed roadway-deck station but is not a surveyed coordinate. One PCB carrying all three IMUs will be attached only after the responsible bridge authority approves the exact safe mounting point, lane offset, attachment method, and work procedure. The site sketch and photographs will document the approved board position and axis orientation. If the marked station is not approved as safe or accessible, a replacement roadway-deck station will be selected, mapped, and fixed before formal collection; the board will not be moved between comparison sessions. Written authorization for access, measurement, and safety procedures is required before deployment. Verbal coordination is not final authorization.

**After**

> The red map marker identifies the proposed roadway-deck station but is not a surveyed coordinate. One PCB carrying all three accelerometers will be attached only after the responsible bridge authority approves the exact safe mounting point, lane offset, attachment method, and work procedure. The site sketch and photographs will document the approved board position and axis orientation. If the marked station is not approved as safe or accessible, a replacement roadway-deck station will be selected, mapped, and fixed before formal collection; the board will not be moved between comparison sessions. Written authorization for access, measurement, and safety procedures is required before deployment. Verbal coordination is not final authorization.

## Paragraph 314 (3.3 Research Design)

**Before**

> The study uses a single-site, repeated-session observational field design. Each 10-minute session is one measurement occasion in which the three co-located onboard IMU channels record roadway-deck vibration from the same fixed station, board orientation, scan order, and acquisition settings. Each channel-axis stream is divided into fixed 60-second FFT windows; the median of valid window estimates is the session-level response. Traffic category is assigned from the concurrent vehicle count, not experimentally imposed.

**After**

> The study uses a single-site, repeated-session observational field design. Each 10-minute session is one measurement occasion in which the three co-located onboard accelerometer channels record roadway-deck vibration from the same fixed station, board orientation, and acquisition settings. Each channel-axis stream is divided into fixed 60-second FFT windows; the median of valid window estimates is the session-level response. Traffic category is assigned from the concurrent vehicle count, not experimentally imposed.

## Paragraph 319 (3.4 System Architecture and Materials)

**Before**

> The preliminary monitoring design is one rigid PCB carrying one ESP32-S3 and three co-located MPU-6050 triaxial IMU ICs. The single board is mounted at the fixed roadway-deck station. Its USB-C receptacle accepts the external field supply and provides a USB programming connection to the ESP32-S3; USB is not the planned field dashboard data path. Arduino IDE firmware sequentially polls channel 1 X/Y/Z, channel 2 X/Y/Z, and channel 3 X/Y/Z, tagging readings with channel, axis, sample index, timestamp, and scan-cycle ID. The cycle ID links sequential records and does not indicate simultaneous acquisition. Each channel-axis series is processed in 60-second windows; session summaries and metadata are sent by the separate wireless connection to the web interface. The hardware labels follow the schematic; the assembled board and its channel addressing are verified on the bench before field use (Espressif Systems, n.d.; InvenSense, 2013).

**After**

> The monitoring design is one rigid PCB carrying one ESP32-S3 module, three co-located ADXL335 triaxial MEMS accelerometer ICs, and three ADS131M04 24-bit delta-sigma analog-to-digital converters, one for each accelerometer. The single board is mounted at the fixed roadway-deck station. Its USB-C receptacle accepts the external field supply and provides a USB programming connection to the ESP32-S3; USB is not the planned field dashboard data path. Each accelerometer output passes a single-pole low-pass filter, formed by the sensor’s internal output resistance and a 100 nF capacitor with a calculated corner near 54 Hz, before it reaches its converter. The three converters share one 8 MHz clock generated by the ESP32-S3 and are synchronized at start-up, so that the nine axis signals are converted at the same instants, 3,906.25 times per second. The ESP32-S3 reads the converters over SPI, and the Arduino IDE firmware applies a 352-coefficient digital low-pass filter and keeps one sample in 39, which gives about 100.16 samples per second for each axis. Readings are tagged with channel, axis, sample index, timestamp, and sampling-cycle ID; the cycle ID identifies readings that belong to the same sampling instant. Each channel-axis series is processed in 60-second windows; session summaries and metadata are sent by the separate wireless connection to the web interface. Because the ADXL335 is an analog sensor whose sensitivity and zero-g output vary from part to part, each axis is placed at +1 g and −1 g with respect to gravity on the bench and its scale and offset are recorded before field use. The hardware labels follow the schematic; the assembled board is verified on the bench before field use (Analog Devices, 2010; Espressif Systems, n.d.; Texas Instruments, 2021).

## Paragraph 320 (3.4 System Architecture and Materials)

**Before**

> The configuration fields in Table 1 are taken from the final board inspection, the bench record, the survey and site-approval record, the frozen pilot protocol, and the source-controlled software configuration, and not from the schematic alone. The 3D view in Figure 3.3 is a CAD preview with approximate MPU-6050 package models.

**After**

> The configuration fields in Table 1 are taken from the final board inspection, the bench record, the survey and site-approval record, the frozen pilot protocol, and the source-controlled software configuration, and not from the schematic alone. The 3D view in Figure 3.3 is a CAD preview drawn from the component models of the design software; it is not a photograph of an assembled board.

## Paragraph 325 (Table 1. Required documentation of the final monitoring-system configuration)

**Before**

> One rigid board carrying the ESP32-S3 and three co-located MPU-6050 triaxial IMU ICs. Documented: board revision, component markings, and channel identifiers.

**After**

> One rigid board carrying the ESP32-S3, three co-located ADXL335 triaxial accelerometer ICs, and three ADS131M04 converters. Documented: board revision, component markings, channel identifiers, and the scale and offset of each axis from the +1 g and −1 g check.

## Paragraph 327 (Table 1. Required documentation of the final monitoring-system configuration)

**Before**

> Polls and timestamps the three onboard channels sequentially and divides each fixed 600-second session into ten consecutive 60-second windows. Documented: frozen analysis band, estimator and window settings, Arduino IDE and library versions, and measured per-channel sampling rate.

**After**

> Reads the three converters at each common sampling instant, low-pass filters the data and reduces them to about 100 samples per second, timestamps the readings, and divides each fixed 600-second session into ten consecutive 60-second windows. Documented: frozen analysis band, estimator and window settings, decimation-filter coefficients, Arduino IDE and library versions, and measured per-channel sampling rate.

## Paragraph 347 (3.5 Field Measurement Units and Sampling Plan)

**Before**

> For this study, the operational unit of observation is one valid 10-minute measurement session; this duration is a study-defined protocol choice, not an adequacy claim supported by prior literature. A session contains timestamped records from all three co-located IMU channels, polled in the same order at the fixed station and board orientation. The vibration stream is divided into ten consecutive 60-second analysis windows. Each channel-axis window is processed separately; the median of its ten valid window-level dominant-frequency estimates is retained as the session-level response, and a channel-axis with fewer than ten valid windows has no session value. One-minute windows have been used in ambient bridge vibration analysis; their adequacy for this sensor, frequency band, and field site will be checked during the pilot (Oth & Picozzi, 2012).

**After**

> For this study, the operational unit of observation is one valid 10-minute measurement session; this duration is a study-defined protocol choice, not an adequacy claim supported by prior literature. A session contains timestamped records from all three co-located accelerometer channels, sampled at the same instants at the fixed station and board orientation. The vibration stream is divided into ten consecutive 60-second analysis windows. Each channel-axis window is processed separately; the median of its ten valid window-level dominant-frequency estimates is retained as the session-level response, and a channel-axis with fewer than ten valid windows has no session value. One-minute windows have been used in ambient bridge vibration analysis; their adequacy for this sensor, frequency band, and field site will be checked during the pilot (Oth & Picozzi, 2012).

## Paragraph 349 (3.5 Field Measurement Units and Sampling Plan)

**Before**

> Session metadata will include date, start and end time, session ID, total vehicle count and rate for the fixed 10-minute window, assigned pilot-derived group, weather and roadway-surface notes, the surveyed station and board orientation, each channel’s status, measured sampling intervals, and unusual events. For the traffic-count portion, FHWA guidance describes station, date, traffic-volume, and time-increment fields; it does not prescribe this study's 10-minute vibration-session duration or the other listed metadata (Federal Highway Administration, 2022a). The same board, station, poll order, and processing settings will be retained across sessions.

**After**

> Session metadata will include date, start and end time, session ID, total vehicle count and rate for the fixed 10-minute window, assigned pilot-derived group, weather and roadway-surface notes, the surveyed station and board orientation, each channel’s status, measured sampling intervals, and unusual events. For the traffic-count portion, FHWA guidance describes station, date, traffic-volume, and time-increment fields; it does not prescribe this study's 10-minute vibration-session duration or the other listed metadata (Federal Highway Administration, 2022a). The same board, station, acquisition settings, and processing settings will be retained across sessions.

## Paragraph 361 (Table 2. Minimum field information recorded for each measurement session)

**Before**

> Sensor/scan

**After**

> Sensor/sampling

## Paragraph 362 (Table 2. Minimum field information recorded for each measurement session)

**Before**

> Onboard channel, station, axis, sequential scan order, timestamp, sample index, scan-cycle ID, and board orientation.

**After**

> Onboard channel, station, axis, timestamp, sample index, sampling-cycle ID, and board orientation.

## Paragraph 367 (3.6 Research Instrument and Sensor Installation)

**Before**

> The single-board monitoring unit is the primary research instrument. Before deployment, the external USB-C power path, USB programming connection, ESP32-S3, each of the three MPU-6050 channels, sequential poll order, timestamp and scan-cycle continuity, per-channel sampling intervals, raw-data recording, FFT output, and web-interface update will undergo functionality checks. The Arduino IDE firmware and library configuration will be recorded and held constant during field sessions.

**After**

> The single-board monitoring unit is the primary research instrument. Before deployment, the external USB-C power path, USB programming connection, ESP32-S3, each of the three ADXL335 channels and its converter, the common converter clock and start-up synchronization, timestamp and sampling-cycle continuity, per-channel sampling intervals, raw-data recording, FFT output, and web-interface update will undergo functionality checks. The Arduino IDE firmware and library configuration will be recorded and held constant during field sessions.

## Paragraph 368 (3.6 Research Instrument and Sensor Installation)

**Before**

> The complete PCB, with all three IMU ICs co-located on the board, shall be installed at the approved roadway-deck station shown in Figure 1.2 using a mechanically stable attachment method authorized for the site. The board’s location and X/Y/Z orientation will be recorded and kept unchanged across sessions; the three onboard ICs are not sensors distributed across the bridge. The installation must provide stable coupling to the roadway deck while preventing movement and avoiding interference with bridge operations.

**After**

> The complete PCB, with all three accelerometer ICs co-located on the board, shall be installed at the approved roadway-deck station shown in Figure 1.2 using a mechanically stable attachment method authorized for the site. The board’s location and X/Y/Z orientation will be recorded and kept unchanged across sessions; the three onboard ICs are not sensors distributed across the bridge. The installation must provide stable coupling to the roadway deck while preventing movement and avoiding interference with bridge operations.

## Paragraph 369 (3.6 Research Instrument and Sensor Installation)

**Before**

> A zero-offset or static-bias check shall be conducted before each field run, and the device shall be inspected for looseness or cable movement. Where possible, a short stationary record shall be collected before acquisition to establish whether a large offset, clipping, or abnormal noise is present. These checks support repeatability but do not constitute calibration against a commercial reference instrument.

**After**

> Before field use, each accelerometer axis shall be placed at +1 g and at −1 g with respect to gravity and its scale and offset recorded, because the sensitivity and zero-g output of an analog accelerometer vary from part to part (Analog Devices, 2010). A zero-offset or static-bias check shall be conducted before each field run, and the device shall be inspected for looseness or cable movement. Where possible, a short stationary record shall be collected before acquisition to establish whether a large offset, clipping, or abnormal noise is present. The gravity check fixes the scale of each axis at zero frequency only; these checks support repeatability but do not constitute calibration against a commercial reference instrument.

## Paragraph 373 (3.7 Data Gathering Procedure)

**Before**

> Pre-field preparation. Connect the external supply through USB-C, verify the Arduino IDE firmware and recorded library configuration, check all three onboard IMU channels, confirm the poll order and acquisition settings, synchronize the system clock, and prepare the session log and handheld vehicle counter.

**After**

> Pre-field preparation. Connect the external supply through USB-C, verify the Arduino IDE firmware and recorded library configuration, check all three onboard accelerometer channels, confirm the acquisition settings and the recorded +1 g and −1 g calibration, synchronize the system clock, and prepare the session log and handheld vehicle counter.

## Paragraph 375 (3.7 Data Gathering Procedure)

**Before**

> Board installation. Attach the single PCB securely at the approved roadway-deck station, record its location and orientation, and verify that the three onboard IMU axes match the stated analysis directions.

**After**

> Board installation. Attach the single PCB securely at the approved roadway-deck station, record its location and orientation, and verify that the board’s marked X, Y, and Z axes match the stated analysis directions.

## Paragraph 378 (3.7 Data Gathering Procedure)

**Before**

> Vibration acquisition. Record for exactly 600 seconds while polling channel 1 X/Y/Z, channel 2 X/Y/Z, and channel 3 X/Y/Z sequentially. Timestamp and tag each reading. Divide the acquisition into ten consecutive 60-second analysis windows; do not extend a session to reach a target vehicle count or change the station, board orientation, scan order, or software settings.

**After**

> Vibration acquisition. Record for exactly 600 seconds while reading X/Y/Z of channel 1, channel 2, and channel 3 at the same sampling instants. Timestamp and tag each reading. Divide the acquisition into ten consecutive 60-second analysis windows; do not extend a session to reach a target vehicle count or change the station, board orientation, acquisition settings, or software settings.

## Paragraph 379 (3.7 Data Gathering Procedure)

**Before**

> Session closure. Stop the vehicle tally and vibration acquisition together at 600 seconds. Save the raw timestamped records, channel and axis identifiers, sample indices, scan-cycle IDs, total vehicle count, count rate, traffic group, field-log metadata, and valid window-level frequency outputs. Inspect the record against the predefined technical acceptance criteria and log any exclusion reason.

**After**

> Session closure. Stop the vehicle tally and vibration acquisition together at 600 seconds. Save the raw timestamped records, channel and axis identifiers, sample indices, sampling-cycle IDs, total vehicle count, count rate, traffic group, field-log metadata, and valid window-level frequency outputs. Inspect the record against the predefined technical acceptance criteria and log any exclusion reason.

## Paragraph 385 (Table 3. Vibration-acquisition protocol summary)

**Before**

> The record lasts exactly 600 seconds, with X/Y/Z polled from channels 1, 2, and 3 in sequence and every reading timestamped and tagged. It is divided into ten consecutive 60-second windows. A session is not extended, and the station, board orientation, scan order, and software settings are not changed.

**After**

> The record lasts exactly 600 seconds, with X/Y/Z of channels 1, 2, and 3 read at the same sampling instants and every reading timestamped and tagged. It is divided into ten consecutive 60-second windows. A session is not extended, and the station, board orientation, acquisition settings, and software settings are not changed.

## Paragraph 389 (Table 3. Vibration-acquisition protocol summary)

**Before**

> One PCB at one fixed station with three co-located MPU-6050 channels; the board location and orientation are recorded.

**After**

> One PCB at one fixed station with three co-located ADXL335 channels; the board location and orientation are recorded.

## Paragraph 427 (3.9 Signal Processing and Dominant-Frequency Extraction)

**Before**

> The Fast Fourier Transform computes the Discrete Fourier Transform efficiently. For each uniformly sampled channel-axis record with measured sampling frequency f_s and N samples, the frequency-bin spacing is given in Equation (1). For a 60-second record with uniform timing, the nominal spacing is 1/60 Hz, approximately 0.0167 Hz; the actual sample rate, N, timing tolerance, and resulting resolution will be checked during the pilot. Each channel’s measured sampling frequency is used rather than the overall three-channel scan rate.

**After**

> The Fast Fourier Transform computes the Discrete Fourier Transform efficiently. For each uniformly sampled channel-axis record with measured sampling frequency f_s and N samples, the frequency-bin spacing is given in Equation (1). For a 60-second record with uniform timing, the nominal spacing is 1/60 Hz, approximately 0.0167 Hz; the actual sample rate, N, timing tolerance, and resulting resolution will be checked during the pilot. Each channel’s measured sampling frequency is used rather than the nominal design rate.

## Paragraph 464 (Data Quality Control and Acceptance Criteria)

**Before**

> A session is admitted only when the board remained fixed at the approved station, all three onboard IMU channels have complete timestamped records for the required 10-minute session, the fixed scan order and timing tolerance are met, the ten 60-second windows and metadata are present, and the signals are suitable for the predefined FFT procedure. Sessions with saturation, severe clipping, unrecoverable missing or irregular samples, corrupted files, or documented hardware failure are excluded, and the reason is recorded in a data-quality log.

**After**

> A session is admitted only when the board remained fixed at the approved station, all three onboard accelerometer channels have complete timestamped records for the required 10-minute session, the sample-index continuity and timing tolerance are met, the ten 60-second windows and metadata are present, and the signals are suitable for the predefined FFT procedure. Sessions with saturation, severe clipping, unrecoverable missing or irregular samples, corrupted files, or documented hardware failure are excluded, and the reason is recorded in a data-quality log.

## Paragraph 470 (Summary of the Methodological Framework)

**Before**

> The methodology links vibration response at one fixed roadway-deck station to system output through repeated 10-minute sessions. One PCB carries three co-located triaxial IMUs. Firmware polls channel 1 X/Y/Z, channel 2 X/Y/Z, and channel 3 X/Y/Z sequentially; a separate observer tallies vehicle passages during the same 600 seconds. Each session contains ten 60-second analysis windows. Each valid window is processed separately, and the median of the ten valid window estimates gives the session-level result for each channel-axis. Pilot-frozen vehicle-count cutoffs assign the local traffic label. Baselines use independent session-level estimates; x-bar plus/minus s describes spread and a separate default two-s band prompts review only. The system evaluation covers record completeness, timing, DSP agreement, repeatability, and dashboard output; it does not diagnose damage or assess safety.

**After**

> The methodology links vibration response at one fixed roadway-deck station to system output through repeated 10-minute sessions. One PCB carries three co-located triaxial MEMS accelerometers, each with its own converter. Firmware reads X/Y/Z of channel 1, channel 2, and channel 3 at the same sampling instants and reduces the data to about 100 samples per second; a separate observer tallies vehicle passages during the same 600 seconds. Each session contains ten 60-second analysis windows. Each valid window is processed separately, and the median of the ten valid window estimates gives the session-level result for each channel-axis. Pilot-frozen vehicle-count cutoffs assign the local traffic label. Baselines use independent session-level estimates; x-bar plus/minus s describes spread and a separate default two-s band prompts review only. The system evaluation covers record completeness, timing, DSP agreement, repeatability, and dashboard output; it does not diagnose damage or assess safety.

## Paragraph 481 (4.2 System Acquisition and Processing Performance)

**Before**

> System-evaluation results will include session completion and validity, channel-axis sample completeness, measured scan timing, embedded-versus-offline FFT agreement, repeatability, and dashboard/session-log updates, based on completed bench and field records.

**After**

> System-evaluation results will include session completion and validity, channel-axis sample completeness, measured sampling timing, embedded-versus-offline FFT agreement, repeatability, and dashboard/session-log updates, based on completed bench and field records.

## Paragraph 496 (REFERENCES)

**Before**

> (new entry after: Ali, A., Sandhu, T. Y., & Usman, M. (2019). Ambient vibratio...)

**After**

> Analog Devices, Inc. (2010). ADXL335: Small, low power, 3-axis ±3 g accelerometer (Data sheet, Rev. B). https://www.analog.com/media/en/technical-documentation/data-sheets/ADXL335.pdf

## Paragraph 541 (REFERENCES)

**Before**

> InvenSense Inc. (2013). MPU-6000/MPU-6050 product specification (Revision 3.4). https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/mpu-6000-datasheet1.pdf

**After**

> (entry removed)

## Paragraph 586 (REFERENCES)

**Before**

> (new entry after: Spencer, B. F., Jr., Ruiz-Sandoval, M. E., & Kurata, N. (200...)

**After**

> Texas Instruments Inc. (2021). ADS131M04 4-channel, simultaneously-sampling, 24-bit, delta-sigma ADC (Data sheet SBAS890D). https://www.ti.com/lit/ds/symlink/ads131m04.pdf

## Figures

| Figure | File in the document | What was done |
| --- | --- | --- |
| 1.1 Conceptual framework | `word/media/image2.png` | One line of the INPUT box: "triaxial MPU-6050s" became "triaxial ADXL335 sensors". The rest of the picture is version 1's |
| 3.1 System and firmware data path | `word/media/image4.png` | Redrawn in the same style: three ADXL335, three ADS131M04 on one clock, the ESP32-S3 acquisition task with the filter and the 1-in-39 reduction, then the same storage and dashboard path as before |
| 3.2 Device schematic | `word/media/image5.png` | The schematic of the JLCPCB board, revision C, exported from KiCad 10.0.6 |
| 3.3 PCB layout and 3D view | `word/media/image6.png` | Front copper and silkscreen of the JLCPCB board and KiCad's 3D rendering of it, in version 1's two-panel frame |
| 3.4 Firmware flowchart | `word/media/image7.png` | One box: "Read sequential X/Y/Z samples from the three sensors" became "Read X/Y/Z of the three sensors at the same sampling instants" |
| 3.5 Field data collection | `word/media/image8.png` | One box: "Record sequential IMU samples" became "Record three-channel acceleration samples" |

Every new picture has the pixel size of the one it replaces, so the page layout did not move. The pictures are
kept in `work/v2_figures/`; version 1's are in `work/v1_media/`.

**Figure 3.3 was made again on 2026-11-28 at about 16:25.** One silkscreen label on the board was wrong (a test
pad marked "DRDY" that is the SYNC/RESET line) and was corrected; both panels of the figure were replaced by
pictures of the corrected board, at the same size and place. Only `word/media/image6.png` differs in the
`.docx`; the PDF was exported again and has the same 80 pages with the same text on every page. The earlier
files are `work/v2_before_figure_3_3_label_fix.docx` and `.pdf`, the earlier picture
`work/v2_figures/image6_before_label_fix.png`.
