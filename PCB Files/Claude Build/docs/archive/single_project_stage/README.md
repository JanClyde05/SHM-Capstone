> **Archive note, 2026-11-28.** This is the README of the single-project stage, kept as it was written on
> 2026-11-27, with the project's first name and the library's first name (`SHM_Opus`). The files beside it are
> that stage's schematic drafts, netlist, reports and previews; their content was not changed, only six preview
> files and the project files were renamed. The current project is two folders up: `../../../README.md`.

# Claude Opus Build - SHM frequency-acquisition node (ADXL335)

Started 2026-11-27. **Status: schematic revision C drawn, checked in CAD and simulated. The PCB is not laid out.
Not a fabrication release. Nothing has been built or measured.**

One board: ESP32-S3-WROOM-1-N16R8, three ADXL335 analog triaxial accelerometers, one USB-C port for power and
programming (native USB, no USB-UART bridge). Each accelerometer feeds its own 24-bit ADS131M04 converter; the
three converters share one clock and one sync line, so all nine axes are sampled at the same instants.

This is a design candidate. It does not replace `PCB Files/GPT Build - PCB` (three MPU-6050) as the project's
recorded hardware source of truth until the owner says so. The current firmware targets the MPU-6050 board and
does not run on this one.

## Start here

| To learn | Read |
| --- | --- |
| What the circuit is, how it works, what the datasheets ask for, why it finds a bridge's frequencies | `docs/05_SCHEMATIC_DESIGN_SUMMARY.md` |
| Every simulation and calculation, with graphs | `docs/06_SIMULATIONS_AND_CALCULATIONS.md` |
| Everything that was done, in order, and what is not done | `docs/07_ACTIVITY_LOG.md` |
| Pins for firmware, nets, parts list, what to buy | `docs/04_PINMAP_AND_BOM.md` |
| What went wrong and what fixed it | `docs/02_ERROR_LOG.md` (E-01 to E-33) |
| Sources read, and sources only reported | `docs/03_RESEARCH_LEDGER.md` |
| The first design decisions and how revisions B and C changed them | `docs/01_DESIGN_LOG.md` |

## Files

| File | What it is |
| --- | --- |
| `Claude Opus Build.kicad_sch` | KiCad 10.0.6 schematic, revision C, one A3 sheet |
| `Claude Opus Build.kicad_pro`, `.kicad_dru` | Project with the design rules for DOST-ASTI EPDC (two layers, 0.30 mm track, 0.254 mm gap, 0.40 mm drill) |
| `Claude Opus Build.kicad_pcb` | **Empty placeholder.** No board yet |
| `SHM_Opus.kicad_sym`, `sym-lib-table` | Project symbol library: ADXL335 |
| `SHM_Opus.pretty/`, `fp-lib-table` | Project footprints: module without vias, TSSOP-20 with narrower pads, USB-C with 1.0 mm slots |
| `Claude Opus Build.net`, `BOM.csv` | Netlist and grouped parts list exported from the published schematic |
| `reports/erc_rev_C.json` | Electrical rules check: 0 errors, 0 warnings (revisions A and B are beside it) |
| `previews/` | Schematic PDF, SVG and PNG of revision C; revision A's are kept |
| `docs/figures/`, `docs/simulations/` | Graphs; simulation netlists, curves and results |
| `docs/datasheets/` | The datasheet PDFs that were read |
| `docs/archive/` | Superseded documents |
| `tools/build_schematic_vector.py` | The generator that drew the schematic (runs inside Vector's KiCad tool) |
| `tools/sim_circuits_vector.py` | Circuit simulations S1 to S5 (runs inside Vector's KiCad tool, uses KiCad's ngspice) |
| `tools/sim_signal_chain.py` | Graphs, calculations, S6, S7: `python tools/sim_signal_chain.py` |
| `vector-drafts/` | Numbered schematic drafts with their ERC reports (draft 16 is the published one); `board/` holds two unrouted placement trials |

## Hashes (SHA-256) at the end of the revision C stage

- schematic `f140a618068bee1c5f21d64b17803d562b36f3571785098696f3772bd63e0abd`
- netlist `e4904068b055f7b1fe0ac82aa76f25688860bc1b69f5119b82d1683509eb731e`
- BOM.csv `05699e383c0cd61ff2bcfe09c5a142e09ba79eae12b4ef310ca03d344d058bec`
- symbol library `0b3c6c3dd447b3f8585d28f86acf72de08ea05c4a0f25b84031c27bc9785aa1c`
- generator `52e14ce8173ba79901b9520b97c891fac6d358f3565be26da78100df8e5174e5`

Revision A, for the record: schematic `b881b35386d7d068bc65c5cd93a5a6c09adfa03fbf5f00161aa1a4ad0f55883c`,
netlist `a08ff03f04afe46f9826796c246ee371ae549e298083ca9baad1853af9cad43c`.

## Cautions

- Do not regenerate with the generator script after hand-editing the schematic in KiCad: the script rebuilds the
  sheet from an empty base and would not contain those edits.
- The pin table may still change with the board layout. See `docs/07_ACTIVITY_LOG.md`, finding F-1.
- KiCad's project manager window that was opened first may write an empty project file when it is closed. If
  `Claude Opus Build.kicad_pro` shrinks to a few bytes, the EPDC limits are still in `Claude Opus Build.kicad_dru`.
