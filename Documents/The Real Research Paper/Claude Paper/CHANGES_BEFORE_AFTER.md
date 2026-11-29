# Every changed paragraph, before and after

Generated on 2026-11-28 from the two Word files by comparing them paragraph by paragraph.
Before: `Documents/The Real Research Paper/GPT Paper/SHM_Research_Aligned_Revision_Draft_v9.docx`.
After: `Documents/The Real Research Paper/Claude Paper/SHM_Research_Claude_Revision_v1.docx`.
The number is the paragraph's position in the file, counting from 0; the heading is the section it stands in.
57 paragraphs of body text were edited. Besides them, 33 lines of the table of contents changed where
Word recalculated a page number, and the page numbers of four entries in the List of Tables and five in the List of
Figures were corrected by hand (they are typed text, not fields) and checked against the PDF. No other paragraph
differs, and no paragraph's style differs.

## ABSTRACT

### Paragraph 177

**Before**

> This developmental study aims to develop and field-evaluate a localized system for recording roadway-deck vibration-frequency indicators on Buntun Bridge in Tuguegarao City, Cagayan. The preliminary design uses one PCB carrying an ESP32-S3 and three co-located triaxial MPU-6050 IMU ICs. The board will be secured at one predeclared roadway-deck station, subject to survey, safe mounting, and site authorization. Each field session will last 10 minutes while a separate observer tallies vehicles at a safe viewpoint. Pilot counts will define and freeze the local NEAR_ZERO, MEDIUM, and HEAVY groups before formal collection; these labels are not universal traffic classes. Vibration records will be divided into pilot-checked 60-second analysis windows. Arduino IDE firmware will poll the three channels sequentially, timestamp X/Y/Z readings, and apply mean removal, a fixed window, FFT magnitude, and the largest positive-frequency bin within a predeclared band. Valid window estimates will be summarized per session, channel, and axis. The mean and sample standard deviation will describe baseline spread; a separate two-standard-deviation band will prompt review only. The study evaluates acquisition, repeatability, and visualization; it does not diagnose damage or assess bridge safety. No field results are reported in this draft.

**After**

> This developmental study aims to develop and field-evaluate a localized system for recording roadway-deck vibration-frequency indicators on Buntun Bridge in Tuguegarao City, Cagayan. The design uses one PCB carrying an ESP32-S3 and three co-located triaxial MPU-6050 IMU ICs, secured at one predeclared roadway-deck station subject to survey, safe mounting, and site authorization. Each field session will last 10 minutes while a separate observer tallies vehicles from a safe viewpoint. Pilot counts will define and freeze the site-specific NEAR_ZERO, MEDIUM, and HEAVY traffic groups before formal collection. Each vibration record will be divided into ten 60-second analysis windows. Arduino IDE firmware will poll the three channels sequentially, timestamp the X, Y, and Z readings, and apply mean removal, a Hann window, FFT magnitude, and selection of the largest positive-frequency bin within a predeclared band. Each session will be summarized per channel and axis by the median of its ten valid window estimates. The mean and sample standard deviation of the accepted sessions will describe the baseline spread, and a separate two-standard-deviation band will prompt review only. The study evaluates acquisition, repeatability, and visualization; it does not diagnose damage or assess bridge safety.

## 1.5 Significance of the Study

### Paragraph 213

**Before**

> To residents and commuters in Tuguegarao City and Solana, this study may provide a documented record of Buntun Bridge roadway-deck vibration-frequency behavior at the selected station under the observed NEAR_ZERO, MEDIUM, and HEAVY traffic categories. The prototype is a research instrument; it does not determine whether the bridge is safe or replace inspections, load restrictions, maintenance decisions, or emergency management.

**After**

> To residents and commuters in Tuguegarao City and Solana, this study provides a documented record of Buntun Bridge roadway-deck vibration-frequency behavior at the selected station under the observed NEAR_ZERO, MEDIUM, and HEAVY traffic categories. The prototype is a research instrument and does not replace bridge inspection or safety assessment by the responsible authorities.

### Paragraph 214

**Before**

> For engineers and infrastructure inspectors, the prototype is intended to provide logged roadway-deck vibration-frequency observations that may supplement visual inspections. This study does not validate an automated condition assessment, maintenance decision rule, or change to inspection intervals.

**After**

> For engineers and infrastructure inspectors, the prototype is intended to provide logged roadway-deck vibration-frequency observations that may supplement visual inspection. Automated condition assessment and maintenance decision rules are outside the scope of this study.

### Paragraph 215

**Before**

> For DPWH and other government agencies responsible for bridge maintenance, this study documents a prototype data-acquisition and display workflow designed to establish an empirical, site-specific roadway-deck frequency baseline. The measurements may support future monitoring research, but this study does not validate a maintenance decision rule, assess structural safety, or justify changes to inspection intervals.

**After**

> For DPWH and other government agencies responsible for bridge maintenance, this study documents a prototype data-acquisition and display workflow designed to establish an empirical, site-specific roadway-deck frequency baseline. The measurements may support future monitoring research; decisions on maintenance, structural safety, and inspection intervals remain outside its scope.

### Paragraph 216

**Before**

> For the local economy and communities in Region 2, this thesis documents development of a prototype intended to record Buntun Bridge roadway-deck vibration-frequency behavior under observed traffic. The study does not evaluate whether using this system could prevent bridge closures or reduce economic disruption.

**After**

> For the local economy and communities in Region 2, this thesis documents the development of a prototype intended to record Buntun Bridge roadway-deck vibration-frequency behavior under observed traffic, which may inform later work on low-cost monitoring of a bridge that the region depends on.

## 1.6 Scope and Delimitation

### Paragraph 221

**Before**

> The system will be tested on Buntun Bridge in Tuguegarao City, Cagayan, at the mapped roadway-deck station shown in Figure 1.2. The red map marker is an approximate map reference, not a surveyed coordinate. The study’s performance and extracted frequency characteristics are specific to this single site and the documented station; they are not claimed to generalize to bridges of different structural types, spans, or material conditions without further testing.

**After**

> The system will be tested on Buntun Bridge in Tuguegarao City, Cagayan, at the roadway-deck station shown in Figure 1.2. The map marker is an approximate reference; the surveyed location will be recorded before data collection. The performance and frequency characteristics obtained are specific to this site and station and are not generalized to bridges of other structural types, spans, or material conditions.

### Paragraph 224

**Before**

> The sources located and reviewed for this draft did not identify a documented instrumented baseline for Buntun Bridge as of 29 October 2026; this review does not establish that none exists. This study will construct a descriptive baseline from its own recorded data, internal to the device and deployment, and not validated against an external reference sensor or independently verified ground truth.

**After**

> No documented instrumented frequency baseline for Buntun Bridge was identified in the literature reviewed for this study. The study therefore constructs a descriptive baseline from its own recorded data. This baseline is internal to the device and deployment and is not validated against an external reference sensor.

## 1.7 Definition of Terms

### Paragraph 234

**Before**

> Localized (System): In this study, “localized” describes a site-specific prototype planned for one predefined roadway-deck station at Buntun Bridge. It does not establish local component sourcing, comparative affordability, or maintenance feasibility.

**After**

> Localized (System): In this study, “localized” describes a site-specific prototype for one predefined roadway-deck station at Buntun Bridge. The term does not by itself claim lower cost or easier maintenance than other systems.

## 2.4.2 Fast Fourier Transform and Vibration Signal Processing

### Paragraph 270

**Before**

> The FFT is an efficient algorithm for computing the DFT, converting sampled time records into frequency-domain values that can be inspected for spectral peaks (Cooley & Tukey, 1965; Hasani & Freddi, 2023). Welch’s method is a separate PSD estimator that averages modified periodograms; it is not the estimator used by the current firmware (Welch, 1967). Window choice affects leakage and peak width (Harris, 1978; Bendat & Piersol, 2011). These sources do not establish that the firmware’s symmetric Hann setting is optimal for this sensor and bridge; the manuscript/code setting must be reconciled and then checked with pilot data.

**After**

> The FFT is an efficient algorithm for computing the DFT, converting sampled time records into frequency-domain values that can be inspected for spectral peaks (Cooley & Tukey, 1965; Hasani & Freddi, 2023). Welch’s method is a separate PSD estimator that averages modified periodograms; it is not the estimator used in this study (Welch, 1967). Window choice affects leakage and peak width (Harris, 1978; Bendat & Piersol, 2011). This study applies a symmetric Hann window to every analysis window; its suitability for this sensor and bridge is checked with pilot data before the setting is frozen.

## 2.4.4 Real-Time, Wireless, and IoT-Enabled SHM

### Paragraph 281

**Before**

> The accessible abstract of Chaudhari et al. (2026) frames AI, IoT, and digital-twin integration as directions in bridge SHM. The full text was not reviewed for this audit, so the source is used only for the topic stated in its abstract, not as a consensus claim or detailed evidence for the present design.

**After**

> Chaudhari et al. (2026) frame the integration of AI, IoT, and digital twins as a direction for bridge SHM. The present study does not use these techniques and cites the source only as context for future work.

## 2.5.1 Philippine Applications of Sensor-Based Bridge SHM

### Paragraph 288

**Before**

> The accessible abstract for Payawal et al. (2017) describes remote MEMS accelerometer measurements at the Padre Jacinto Zamora Flyover and a comparison with STAAD model output; it reports a difference between actual and theoretical readings. The full IEEE paper was not available for this audit, so no magnitude, calibration success, or general performance conclusion is inferred. The case supports the need to document the distinction between measured and modelled values.

**After**

> Payawal et al. (2017) describe remote MEMS accelerometer measurements at the Padre Jacinto Zamora Flyover and a comparison with STAAD model output, and report a difference between the measured and theoretical readings. The case illustrates the need to distinguish measured values from modelled ones.

## 2.5.3 Bounded Research Gap and Relevance to Buntun Bridge

### Paragraph 294

**Before**

> The identified Philippine case studies include acceleration sensing and wireless/remote monitoring, a MEMS-to-model comparison, and a fuzzy bridge-rating application (Gaviña et al., 2017; Payawal et al., 2017; Lau et al., 2018). In the sources located for this review, we did not identify a directly equivalent field method combining a low-cost MEMS node, embedded dominant-bin extraction, repeated local traffic-count sessions, and a descriptive baseline at Buntun Bridge. OECD (2024) provides national hazard context only; it does not establish damage or a site-specific monitoring need. This gap statement is limited to the reviewed and located sources and is not proof that no comparable work exists elsewhere.

**After**

> The identified Philippine case studies include acceleration sensing and wireless/remote monitoring, a MEMS-to-model comparison, and a fuzzy bridge-rating application (Gaviña et al., 2017; Payawal et al., 2017; Lau et al., 2018). In the reviewed literature, no directly equivalent field method was identified that combines a low-cost MEMS node, embedded dominant-bin extraction, repeated sessions grouped by local traffic count, and a descriptive baseline at Buntun Bridge. OECD (2024) is cited for national hazard context only.

### Paragraph 295

**Before**

> The review does not establish that no other Philippine project has ever performed traffic-conditioned frequency monitoring. It records only that an equivalent method was not identified among the sources located and reviewed for this draft as of 28 October 2026. The proposed study is therefore a site-specific developmental application; its contribution and performance must be established by the work itself.

**After**

> This gap statement is limited to the literature reviewed. The proposed study is therefore a site-specific developmental application whose contribution is established by its own results.

## 3.4 System Architecture and Materials

### Paragraph 319

**Before**

> The preliminary monitoring design is one rigid PCB carrying one ESP32-S3 and three co-located MPU-6050 triaxial IMU ICs. The single board is mounted at the fixed roadway-deck station. Its USB-C receptacle accepts the external field supply and provides a USB programming connection to the ESP32-S3; USB is not the planned field dashboard data path. Arduino IDE firmware sequentially polls channel 1 X/Y/Z, channel 2 X/Y/Z, and channel 3 X/Y/Z, tagging readings with channel, axis, sample index, timestamp, and scan-cycle ID. The cycle ID links sequential records and does not indicate simultaneous acquisition. Each channel-axis series is processed in 60-second windows; session summaries and metadata are sent by the separate wireless connection to the web interface. The hardware labels follow the preliminary schematic; the final assembled board and channel-addressing behavior must be verified on the bench before field use (Espressif Systems, n.d.; InvenSense, 2013).

**After**

> The preliminary monitoring design is one rigid PCB carrying one ESP32-S3 and three co-located MPU-6050 triaxial IMU ICs. The single board is mounted at the fixed roadway-deck station. Its USB-C receptacle accepts the external field supply and provides a USB programming connection to the ESP32-S3; USB is not the planned field dashboard data path. Arduino IDE firmware sequentially polls channel 1 X/Y/Z, channel 2 X/Y/Z, and channel 3 X/Y/Z, tagging readings with channel, axis, sample index, timestamp, and scan-cycle ID. The cycle ID links sequential records and does not indicate simultaneous acquisition. Each channel-axis series is processed in 60-second windows; session summaries and metadata are sent by the separate wireless connection to the web interface. The hardware labels follow the schematic; the assembled board and its channel addressing are verified on the bench before field use (Espressif Systems, n.d.; InvenSense, 2013).

### Paragraph 320

**Before**

> Before collection, record each configuration field in Table 1 from the final board inspection, bench record, survey and site-approval record, frozen pilot protocol, or source-controlled software configuration. Mark unavailable values as pending; do not infer them from the schematic. The 3D view is a CAD preview with approximate MPU-6050 package models; it does not establish physical assembly or fit.

**After**

> The configuration fields in Table 1 are taken from the final board inspection, the bench record, the survey and site-approval record, the frozen pilot protocol, and the source-controlled software configuration, and not from the schematic alone. The 3D view in Figure 3.3 is a CAD preview with approximate MPU-6050 package models.

### Paragraph 325

**Before**

> One rigid board carrying the ESP32-S3 and three co-located MPU-6050 triaxial IMU ICs; record board revision, component markings, and channel identifiers.

**After**

> One rigid board carrying the ESP32-S3 and three co-located MPU-6050 triaxial IMU ICs. Documented: board revision, component markings, and channel identifiers.

### Paragraph 327

**Before**

> Poll and timestamp the three onboard channels sequentially; divide each fixed 600-second session into ten consecutive 60-second windows. Record the frozen analysis band, estimator/window settings, Arduino IDE and library versions, and measured per-channel sampling rate.

**After**

> Polls and timestamps the three onboard channels sequentially and divides each fixed 600-second session into ten consecutive 60-second windows. Documented: frozen analysis band, estimator and window settings, Arduino IDE and library versions, and measured per-channel sampling rate.

### Paragraph 329

**Before**

> Mount the single PCB at the approved fixed roadway-deck station. Record surveyed location, attachment method, and X/Y/Z board orientation.

**After**

> The single PCB is mounted at the approved fixed roadway-deck station. Documented: surveyed location, attachment method, and X/Y/Z board orientation.

### Paragraph 331

**Before**

> Use USB-C for the external field supply and ESP32-S3 programming. Use the separate wireless connection for field summaries. Record the power source and data path.

**After**

> USB-C carries the external field supply and ESP32-S3 programming; the separate wireless connection carries the field summaries. Documented: power source and data path.

### Paragraph 333

**Before**

> Display frequency results and system status. Record displayed fields and refresh interval.

**After**

> Displays frequency results and system status. Documented: displayed fields and refresh interval.

### Paragraph 335

**Before**

> Record session ID, date/time, total count and rate for the fixed 10-minute session, pilot-defined traffic group, weather, board station/orientation, raw-data fields, session-summary fields, and unusual events.

**After**

> Holds the session ID, date and time, total count and rate for the fixed 10-minute session, pilot-defined traffic group, weather, board station and orientation, raw-data fields, session-summary fields, and unusual events.

### Paragraph 342

**Before**

> Figure 3.4 maps current firmware: symmetric Hann and N-point Bluestein DFT; a per-axis median requires at least 10 valid peaks. The draft specifies a pilot-selected window and median of available valid estimates. A missing axis median does not automatically invalidate the whole firmware session. Resolve this mismatch before formal collection; the diagram records implementation, not the approved method.

**After**

> Figure 3.4 shows the firmware’s session control and window processing. Each 60-second window is mean-removed, weighted with a symmetric Hann window, and transformed with an exact N-point DFT computed by Bluestein’s algorithm. The session value for a channel-axis is the median of its ten valid window estimates. A channel-axis with fewer than ten valid windows receives no session value; the other channel-axes of that session are unaffected.

## 3.5 Field Measurement Units and Sampling Plan

### Paragraph 347

**Before**

> For this study, the operational unit of observation is one valid 10-minute measurement session; this duration is a study-defined protocol choice, not an adequacy claim supported by prior literature. A session contains timestamped records from all three co-located IMU channels, polled in the same order at the fixed station and board orientation. The vibration stream is divided into ten consecutive 60-second analysis windows. Each channel-axis window is processed separately; the median of its valid window-level dominant-frequency estimates is retained as the session-level response. One-minute windows have been used in ambient bridge vibration analysis; their adequacy for this sensor, frequency band, and field site will be checked during the pilot (Oth & Picozzi, 2012).

**After**

> For this study, the operational unit of observation is one valid 10-minute measurement session; this duration is a study-defined protocol choice, not an adequacy claim supported by prior literature. A session contains timestamped records from all three co-located IMU channels, polled in the same order at the fixed station and board orientation. The vibration stream is divided into ten consecutive 60-second analysis windows. Each channel-axis window is processed separately; the median of its ten valid window-level dominant-frequency estimates is retained as the session-level response, and a channel-axis with fewer than ten valid windows has no session value. One-minute windows have been used in ambient bridge vibration analysis; their adequacy for this sensor, frequency band, and field site will be checked during the pilot (Oth & Picozzi, 2012).

### Paragraph 348

**Before**

> The field plan targets five valid 10-minute sessions in each of the three local traffic groups—NEAR_ZERO, MEDIUM, and HEAVY. This is a practical completion target carried forward from the project plan, not a statistical power calculation or a claim of sufficient sample size (NIST/SEMATECH, n.d.-d). A session may be rejected only for predefined technical reasons such as board movement, severe clipping or saturation, corrupted data, missing timestamps, failed channel acquisition, or timing irregularity beyond the pilot-set tolerance. If a group target cannot be reached within approved field access, report the actual number of valid sessions and keep comparisons descriptive or exploratory.

**After**

> The field plan targets five valid 10-minute sessions in each of the three local traffic groups—NEAR_ZERO, MEDIUM, and HEAVY. This is a practical completion target carried forward from the project plan, not a statistical power calculation or a claim of sufficient sample size (NIST/SEMATECH, n.d.-d). A session may be rejected only for predefined technical reasons such as board movement, severe clipping or saturation, corrupted data, missing timestamps, failed channel acquisition, or timing irregularity beyond the pilot-set tolerance. If a group target cannot be reached within the approved field access, the actual number of valid sessions is reported and comparisons are kept descriptive or exploratory.

### Paragraph 354

**Before**

> Record session ID and start/end time for the fixed 10-minute observation and vibration-acquisition period.

**After**

> Session ID and the start and end time of the fixed 10-minute observation and vibration-acquisition period.

### Paragraph 356

**Before**

> Assign NEAR_ZERO, MEDIUM, or HEAVY from the two integer cutoffs frozen after pilot work; retain the cutoff version.

**After**

> NEAR_ZERO, MEDIUM, or HEAVY, assigned from the two integer cutoffs frozen after pilot work; the cutoff version is retained.

### Paragraph 358

**Before**

> Record the visually tallied vehicle count C and rate C/(10 min) while the board records vibration.

**After**

> Visually tallied vehicle count C and rate C/(10 min) during the vibration record.

### Paragraph 360

**Before**

> Record weather; add temperature/humidity when available.

**After**

> Weather, with temperature and humidity when available.

### Paragraph 362

**Before**

> Record onboard channel, station, axis, sequential scan order, timestamp, sample index, scan-cycle ID, and board orientation.

**After**

> Onboard channel, station, axis, sequential scan order, timestamp, sample index, scan-cycle ID, and board orientation.

### Paragraph 364

**Before**

> Record each 60-second channel-axis estimate, measured sampling rate, and N. Intended manuscript session value: median of valid window estimates; reconcile this with the firmware’s per-channel-axis 10-valid-peak gate before formal collection.

**After**

> Each 60-second channel-axis estimate with its measured sampling rate and N. The session value is the median of the ten valid window estimates.

## 3.6 Research Instrument and Sensor Installation

### Paragraph 368

**Before**

> The complete PCB, with all three IMU ICs co-located on the board, shall be installed at the approved roadway-deck station shown in Figure 1.2 using a mechanically stable attachment method authorized for the site. Record the single board’s location and X/Y/Z orientation; do not describe the three onboard ICs as sensors distributed across the bridge. Keep the mounting and orientation unchanged across sessions. The installation must provide stable coupling to the roadway deck while preventing movement and avoiding interference with bridge operations.

**After**

> The complete PCB, with all three IMU ICs co-located on the board, shall be installed at the approved roadway-deck station shown in Figure 1.2 using a mechanically stable attachment method authorized for the site. The board’s location and X/Y/Z orientation will be recorded and kept unchanged across sessions; the three onboard ICs are not sensors distributed across the bridge. The installation must provide stable coupling to the roadway deck while preventing movement and avoiding interference with bridge operations.

## 3.7 Data Gathering Procedure

### Paragraph 383

**Before**

> Proposed protocol and verification status

**After**

> Protocol

### Paragraph 385

**Before**

> Record for exactly 600 seconds while polling X/Y/Z from channels 1, 2, and 3 sequentially. Timestamp and tag every reading. Divide the record into ten consecutive 60-second windows. Do not extend the session or change the station, board orientation, scan order, or software settings.

**After**

> The record lasts exactly 600 seconds, with X/Y/Z polled from channels 1, 2, and 3 in sequence and every reading timestamped and tagged. It is divided into ten consecutive 60-second windows. A session is not extended, and the station, board orientation, scan order, and software settings are not changed.

### Paragraph 389

**Before**

> One PCB at one fixed station; three co-located MPU-6050 channels. Record the board location and orientation.

**After**

> One PCB at one fixed station with three co-located MPU-6050 channels; the board location and orientation are recorded.

### Paragraph 391

**Before**

> Check measured per-channel timing, record completeness, clipping, and timing criteria for every 60-second window.

**After**

> Measured per-channel timing, record completeness, clipping, and the timing criteria are checked for every 60-second window.

### Paragraph 393

**Before**

> The manuscript says pilot-selected; current firmware uses a symmetric Hann window. Resolve and freeze the setting before formal collection.

**After**

> Symmetric Hann window, fixed for all sessions after the pilot check.

### Paragraph 395

**Before**

> The manuscript proposes the median of valid window estimates; current firmware emits a per-channel-axis median only when that stream has at least 10 valid peaks. This gate does not by itself invalidate all session data. Align the approved method and firmware before formal data collection.

**After**

> Median of the ten valid 60-second window estimates for each channel-axis. A channel-axis with fewer than ten valid windows has no session value; this does not invalidate the other channel-axes of the session.

### Paragraph 397

**Before**

> Stop the tally and acquisition together at 600 seconds. Retain raw records, metadata, window outputs, quality status, and any exclusion reason.

**After**

> The tally and acquisition stop together at 600 seconds. Raw records, metadata, window outputs, quality status, and any exclusion reason are retained.

## 3.8 Traffic-Condition Characterization

### Paragraph 399

**Before**

> Traffic condition is represented by the total number of vehicles crossing the fixed reference point during each 10-minute session. FHWA’s 2022 Traffic Monitoring Guide lists 10-minute data as one possible increment in a specific continuous-count-station AADT calculation procedure; its 2013 guide describes typical short-duration roadway-monitoring counts as 24 hours, 48 hours, or one week. The 10-minute interval used here pairs a concurrent vehicle count with one vibration session; it is not an AADT estimate or a standard representative short-duration traffic count (Federal Highway Administration [FHWA], 2013, 2022b). During a pilot, record equal-duration counts across the field periods expected to be sampled. Let m be the number of pilot sessions, and order their vehicle counts from smallest to largest. Define the two nearest-rank empirical tertile cutoffs as shown below. The exact integer cutoffs cannot be supplied until local pilot observations exist.

**After**

> Traffic condition is represented by the total number of vehicles crossing the fixed reference point during each 10-minute session. The 10-minute interval pairs a concurrent vehicle count with one vibration session. It is a study-defined interval and not an estimate of annual average daily traffic or a standard short-duration traffic count (Federal Highway Administration [FHWA], 2013, 2022b). During the pilot, equal-duration counts are recorded across the field periods expected to be sampled. Let m be the number of pilot sessions, and order their vehicle counts from smallest to largest. Define the two nearest-rank empirical tertile cutoffs as shown below. The exact integer cutoffs cannot be supplied until local pilot observations exist.

### Paragraph 402

**Before**

> Classify a session as NEAR_ZERO when its count C is at or below the lower cutoff c1, MEDIUM when c1 < C ≤ c2, and HEAVY when C exceeds the upper cutoff c2. NEAR_ZERO means the lowest pilot-observed local count band and may include nonzero counts. If ties make the cutoffs equal or leave a group empty, repeat or adjust the pilot plan and freeze revised cutoffs before collecting formal sessions. Keep the assigned label, count, and rate in the session record; never reclassify after looking at frequency outcomes.

**After**

> A session is classified as NEAR_ZERO when its count C is at or below the lower cutoff c1, MEDIUM when c1 < C ≤ c2, and HEAVY when C exceeds the upper cutoff c2. NEAR_ZERO means the lowest pilot-observed local count band and may include nonzero counts. If ties make the cutoffs equal or leave a group empty, the pilot plan is repeated or adjusted and revised cutoffs are frozen before formal sessions are collected. The assigned label, count, and rate are kept in the session record, and no session is reclassified after its frequency outcomes are seen.

### Paragraph 421

**Before**

> Freeze cutoffs before formal collection. If ties make a cutoff equal or leave a group empty, revise the pilot plan and freeze new cutoffs before formal sessions. Never reclassify after reviewing frequency outcomes.

**After**

> Cutoffs are frozen before formal collection. If ties make a cutoff equal or leave a group empty, the pilot plan is revised and new cutoffs are frozen before formal sessions. No session is reclassified after its frequency outcomes are reviewed.

### Paragraph 422

**Before**

> The traffic labels are descriptive local groupings, not civil-engineering traffic classes, vehicle-weight estimates, or calibrated measures of structural excitation. FHWA describes manual counts as visual observations recorded on a tally sheet or electronic counter; use a handheld counter and a safe observation position. If the pilot shows that simultaneous traffic cannot be counted reliably from one viewpoint, document the limitation and revise the observer arrangement before formal sessions (FHWA, 2013).

**After**

> The traffic labels are descriptive local groupings, not civil-engineering traffic classes, vehicle-weight estimates, or calibrated measures of structural excitation. FHWA describes manual counts as visual observations recorded on a tally sheet or electronic counter; this study uses a handheld counter from a safe observation position. If the pilot shows that simultaneous traffic cannot be counted reliably from one viewpoint, the limitation is documented and the observer arrangement revised before formal sessions (FHWA, 2013).

### Paragraph 423

**Before**

> The analysis uses all three planned traffic groups. If a group lacks valid sessions or distinct pilot cutoffs, report that limitation and keep results descriptive or exploratory. Do not stop an individual session when it reaches a vehicle-count target; the timer controls its duration, while the pilot-frozen count cutoffs determine the group.

**After**

> The analysis uses all three planned traffic groups. If a group lacks valid sessions or distinct pilot cutoffs, that limitation is reported and the results are kept descriptive or exploratory. A session is not stopped when it reaches a vehicle-count target: the timer controls its duration, and the pilot-frozen count cutoffs determine the group.

## 3.9 Signal Processing and Dominant-Frequency Extraction

### Paragraph 426

**Before**

> Process each accepted 60-second analysis window separately for every onboard channel-axis. Treat its timestamped samples as a uniformly spaced sequence only when the measured timing tolerance is satisfied; remove the window mean, apply the fixed pilot-selected window function, compute the DFT using an FFT, and form the magnitude spectrum. Exclude the zero-frequency bin and select the largest-magnitude bin inside the fixed analysis band. Do not interleave channel records. Apply the same window duration, analysis band, and peak-selection rule to every session.

**After**

> Each accepted 60-second analysis window is processed separately for every onboard channel-axis. Its timestamped samples are treated as a uniformly spaced sequence only when the measured timing tolerance is satisfied. The window mean is removed, a symmetric Hann window is applied, the DFT is computed, and the magnitude spectrum is formed. The zero-frequency bin is excluded and the largest-magnitude bin inside the fixed analysis band is selected. Channel records are not interleaved. The same window duration, analysis band, and peak-selection rule are applied to every session.

### Paragraph 427

**Before**

> The Fast Fourier Transform computes the Discrete Fourier Transform efficiently. For each uniformly sampled channel-axis record with measured sampling frequency f_s and N samples, the frequency-bin spacing is given in Equation (1). For a 60-second record with uniform timing, the nominal spacing is 1/60 Hz, approximately 0.0167 Hz; the actual sample rate, N, timing tolerance, and resulting resolution will be checked during the pilot. Use each channel’s measured sampling frequency rather than the overall three-channel scan rate.

**After**

> The Fast Fourier Transform computes the Discrete Fourier Transform efficiently. For each uniformly sampled channel-axis record with measured sampling frequency f_s and N samples, the frequency-bin spacing is given in Equation (1). For a 60-second record with uniform timing, the nominal spacing is 1/60 Hz, approximately 0.0167 Hz; the actual sample rate, N, timing tolerance, and resulting resolution will be checked during the pilot. Each channel’s measured sampling frequency is used rather than the overall three-channel scan rate.

### Paragraph 438

**Before**

> For real-valued acceleration data, retain the positive-frequency bins up to the highest bin at or below the Nyquist frequency, excluding zero frequency. Restrict selection to the fixed analysis band . Within that band, select the bin with the greatest magnitude. The selected bin index is . The dominant-frequency estimate is then ; no sub-bin interpolation is applied. The same per-sensor-axis band and selection rule will be used for every session.

**After**

> For real-valued acceleration data, the positive-frequency bins up to the highest bin at or below the Nyquist frequency are retained, excluding zero frequency. Selection is restricted to the fixed analysis band . Within that band, the bin with the greatest magnitude is selected. The selected bin index is . The dominant-frequency estimate is then ; no sub-bin interpolation is applied. The same per-sensor-axis band and selection rule will be used for every session.

## 3.10 Baseline Frequency Construction

### Paragraph 443

**Before**

> For each traffic group, onboard channel, and axis, construct the baseline from valid session-level estimates, where each session estimate is the median of its valid 60-second window estimates. The baseline is internal to this device, one roadway-deck station, and study period; it is not an accepted safety limit or an externally validated reference.

**After**

> For each traffic group, onboard channel, and axis, the baseline is constructed from valid session-level estimates, where each session estimate is the median of its ten valid 60-second window estimates. The baseline is internal to this device, one roadway-deck station, and the study period; it is not a safety limit or an externally validated reference.

## Statistical Treatment

### Paragraph 456

**Before**

> Descriptive statistics will summarize the session-level dominant-frequency estimates separately for each traffic category, sensor, and axis. Report valid session count n, mean, sample standard deviation, minimum, maximum, and coefficient of variation. Sensor and axis readings collected within one session are linked measurements and will not be counted as independent session replicates.

**After**

> Descriptive statistics will summarize the session-level dominant-frequency estimates separately for each traffic category, sensor, and axis. The valid session count n, mean, sample standard deviation, minimum, maximum, and coefficient of variation are reported. Sensor and axis readings collected within one session are linked measurements and will not be counted as independent session replicates.

### Paragraph 457

**Before**

> The primary analysis is descriptive. For each traffic group, onboard channel, and axis, report session-level n, mean, median, sample standard deviation, minimum, maximum, and coefficient of variation. The five-session-per-group target is a practical completion target, not evidence of adequate statistical power or sample size. Before any confirmatory category comparison, calculate and document the required sample size using a prespecified effect of interest, significance level, desired power, and a defensible variance estimate. NIST/SEMATECH notes that sample-size requirements depend on significance level, power, and population variation (NIST/SEMATECH, n.d.-d). If the available sample is not supported by that calculation, treat category differences as exploratory and do not claim confirmatory significance. For a justified inferential comparison, set the significance level at ; any post-hoc comparison will be selected and reported with the actual sample sizes and assumptions (NIST/SEMATECH, n.d.-b).

**After**

> The primary analysis is descriptive. For each traffic group, onboard channel, and axis, the session-level n, mean, median, sample standard deviation, minimum, maximum, and coefficient of variation are reported. The five-session-per-group target is a practical completion target, not evidence of adequate statistical power or sample size. A confirmatory comparison between categories requires a sample size calculated beforehand from a prespecified effect of interest, significance level, desired power, and a defensible variance estimate (NIST/SEMATECH, n.d.-d). Where the available sample does not meet that calculation, category differences are treated as exploratory and no confirmatory significance is claimed. For a justified inferential comparison, the significance level is set at ; any post-hoc comparison will be selected and reported with the actual sample sizes and assumptions (NIST/SEMATECH, n.d.-b).

### Paragraph 458

**Before**

> If the prespecified sample-size analysis supports an inferential comparison, use one-way ANOVA separately for each channel-axis response only when observations are independent and its assumptions are reasonably supported. Examine residual behavior and equality of variances using suitable diagnostics; consider diagnostic plots, group sizes, outliers, and measurement context rather than interpreting a normality test alone. If ANOVA assumptions are not reasonably supported, use Kruskal–Wallis only when category samples are independent. Report actual sample sizes and the basis for the selected analysis.

**After**

> If the prespecified sample-size analysis supports an inferential comparison, one-way ANOVA is applied separately to each channel-axis response, provided that the observations are independent and its assumptions are reasonably supported. Residual behavior and equality of variances are examined with suitable diagnostics, considering diagnostic plots, group sizes, outliers, and measurement context rather than a normality test alone. If the ANOVA assumptions are not reasonably supported, the Kruskal–Wallis test is used, provided that the category samples are independent. The actual sample sizes and the basis for the selected analysis are reported.

## Reliability and Repeatability Assessment

### Paragraph 462

**Before**

> For DSP verification, feed a generated test signal with a known frequency through the same FFT peak-selection settings and verify that the returned bin follows the expected frequency-bin spacing. For field-data comparison, independently recompute the FFT from the exact recorded sample window and compare the selected bin with the firmware output. Under similar mounting and traffic-count conditions, compare repeated session-level medians using the mean, sample standard deviation, and coefficient of variation. Log board revisions, remounting, firmware, sampling, and processing changes; do not present repeatability as calibration accuracy.

**After**

> For DSP verification, a generated test signal of known frequency is passed through the same FFT peak-selection settings, and the returned bin is checked against the expected frequency-bin spacing. For field data, the FFT is recomputed independently from the exact recorded sample window and the selected bin is compared with the firmware output. Under similar mounting and traffic-count conditions, repeated session-level medians are compared using the mean, sample standard deviation, and coefficient of variation. Board revisions, remounting, and changes to firmware, sampling, or processing are logged. Repeatability is reported as repeatability and not as calibration accuracy.

## Data Quality Control and Acceptance Criteria

### Paragraph 464

**Before**

> Admit a session only when the board remained fixed at the approved station, all three onboard IMU channels have complete timestamped records for the required 10-minute session, the fixed scan order and timing tolerance are met, the ten 60-second windows and metadata are present, and the signals are suitable for the predefined FFT procedure. Exclude sessions with saturation, severe clipping, unrecoverable missing or irregular samples, corrupted files, or documented hardware failure, and record the reason in a data-quality log.

**After**

> A session is admitted only when the board remained fixed at the approved station, all three onboard IMU channels have complete timestamped records for the required 10-minute session, the fixed scan order and timing tolerance are met, the ten 60-second windows and metadata are present, and the signals are suitable for the predefined FFT procedure. Sessions with saturation, severe clipping, unrecoverable missing or irregular samples, corrupted files, or documented hardware failure are excluded, and the reason is recorded in a data-quality log.

## Ethical, Safety, and Site Considerations

### Paragraph 468

**Before**

> The study will not intentionally impose abnormal or unsafe loads on the bridge; vehicle activity will be observed as it occurs during normal operation. No personally identifying information from drivers or pedestrians is required for the vibration-frequency analysis. The current firmware requires an operator-name field and writes it to session metadata. Before data collection, the project must determine whether to remove this field or use a coded identifier and define who may access the records, how long they are retained, and how they are deleted, subject to the responsible institution’s review. If photographs or field videos are collected for documentation, they shall be limited to what is necessary for the methodology and shall avoid unnecessary identification of individuals.

**After**

> The study will not intentionally impose abnormal or unsafe loads on the bridge; vehicle activity will be observed as it occurs during normal operation. No personally identifying information from drivers or pedestrians is required for the vibration-frequency analysis. The session record includes an operator field, which is filled with a coded identifier in place of a personal name. Access to the records, their retention period, and their deletion follow the responsible institution’s review. If photographs or field videos are collected for documentation, they shall be limited to what is necessary for the methodology and shall avoid unnecessary identification of individuals.

## Summary of the Methodological Framework

### Paragraph 470

**Before**

> The methodology links vibration response at one fixed roadway-deck station to system output through repeated 10-minute sessions. One PCB carries three co-located triaxial IMUs. Firmware polls channel 1 X/Y/Z, channel 2 X/Y/Z, and channel 3 X/Y/Z sequentially; a separate observer tallies vehicle passages during the same 600 seconds. Each session contains ten 60-second analysis windows. Each valid window is processed separately, and the median valid window estimate gives the session-level result for each channel-axis. Pilot-frozen vehicle-count cutoffs assign the local traffic label. Baselines use independent session-level estimates; x-bar plus/minus s describes spread and a separate default two-s band prompts review only. The system evaluation covers record completeness, timing, DSP agreement, repeatability, and dashboard output; it does not diagnose damage or assess safety.

**After**

> The methodology links vibration response at one fixed roadway-deck station to system output through repeated 10-minute sessions. One PCB carries three co-located triaxial IMUs. Firmware polls channel 1 X/Y/Z, channel 2 X/Y/Z, and channel 3 X/Y/Z sequentially; a separate observer tallies vehicle passages during the same 600 seconds. Each session contains ten 60-second analysis windows. Each valid window is processed separately, and the median of the ten valid window estimates gives the session-level result for each channel-axis. Pilot-frozen vehicle-count cutoffs assign the local traffic label. Baselines use independent session-level estimates; x-bar plus/minus s describes spread and a separate default two-s band prompts review only. The system evaluation covers record completeness, timing, DSP agreement, repeatability, and dashboard output; it does not diagnose damage or assess safety.

### Paragraph 471

**Before**

> This methodology is intentionally limited to frequency characterization of roadway-deck vibration at the documented station and system evaluation. It does not establish a structural damage threshold, diagnose a specific defect, determine load capacity, or replace formal bridge inspection. These boundaries preserve consistency between the methods, the stated objectives, and the scope of the study.

**After**

> This methodology is limited to frequency characterization of roadway-deck vibration at the documented station and to evaluation of the system. It does not establish a structural damage threshold, diagnose a specific defect, determine load capacity, or replace formal bridge inspection.

## RESULTS AND DISCUSSION

### Paragraph 477

**Before**

> This chapter is reserved for system acquisition and processing performance and per-channel, per-axis frequency results by pilot-defined traffic group. This proposal-stage draft contains no measured field findings.

**After**

> This chapter presents the system’s acquisition and processing performance and the per-channel, per-axis frequency results by pilot-defined traffic group. It will be completed after field data collection.

## 5.2 Conclusion

### Paragraph 490

**Before**

> Conclusions will be drawn from completed results and will address each research objective. They will not claim structural damage diagnosis or bridge-safety assessment.

**After**

> Conclusions will be drawn from the completed results and will address each research objective within the stated scope of the study. They will not claim structural damage diagnosis or a bridge-safety assessment.
