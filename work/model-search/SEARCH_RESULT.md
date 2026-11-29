# Search for existing 3D models of the prototype's modules (2026-11-28)

Two passes. The first looked at file names; the second, after the owner said a model should be on the PC and
that models can be downloaded, read file contents and went through more of the internet.

## On the PC

Pass 1, file names only, on `C:\` and `D:\`: supermini, super mini, super_mini, super-mini, s3*mini, s3*zero,
adxl335, gy-61, gy61.

Pass 2, both drives again (Windows' own folders, KiCad's installed library and browser caches left out):

- 15,492 model files by name (STEP, STP, WRL, IGES, F3D, X_T, FCStd, SLDPRT, 3MF, STL, OBJ and others);
- the header of each of the 545 STEP files that are not copies of KiCad's own library, read for the words above;
- the contents list of 1,540 zip archives (26 could not be opened); 10 rar and 7z archives by name only.

### Found

- ESP32-**C3** SuperMini models (2 x 8 pins, not the S3): `D:\KiCad things\3D Models\esp32-c3-supermini-1.snapshot.2\ESP32-C3 supermini v5.step`,
  `D:\KiCad things\ESP32-C3_SUPERMINI_TH\ESP32-C3_SUPERMINI_TH.step`, the same two under
  `C:\Users\Jan Clyde Talosig\Documents\KiCad\9.0\footprints\`, and the first one again inside
  `D:\KiCad things\3D Models\ZIP\esp32-c3-supermini-1.snapshot.2.zip`.
- An ESP32-S3 board that is not the SuperMini: `D:\KiCad things\3D Models\YD-ESP32-S3_CAD Model\YD-ESP32-S3 v34.step` (a DevKitC-sized board).
- An ESP32-S3 SuperMini **footprint** with no 3D model attached: `D:\KiCad things\Footprints\ESP32S3 SUPERMINI\ESP32-S3-SuperMini.kicad_mod`
  (pads 1.508 mm round with 1.0 mm holes: a 0.25 mm ring, too thin to etch and drill by hand). Its pad names, their
  order and the spacing are the same as in the prototype's footprint.
- A symbol with empty pin numbers, drawn for the Waveshare ESP32-S3-Zero (a different pin order):
  `D:\KiCad things\Symbols\ESP32S3 Supermini\waveshare_esp32_s3_mini_zero.kicad_sym`.
- Two older boards, `D:\KiCad things\FCS\DMS - PCB\DMS - PCB.kicad_pcb` and `...\DMS Receiver\DMS Receiver.kicad_pcb`, name the model
  `D:/JCTalosig/KiCAD/3D Models/ESP32/ESP32 S3 Supermini/ESP32S3 Super Mini.step`. The folder `D:\JCTalosig` is not on this PC now,
  and no file of that name is anywhere on either drive or in any zip archive.
- The 46 folders named `...snapshot.N` in `D:\KiCad things\3D Models\` are GrabCAD downloads. None is an S3 SuperMini or a GY-61.

### Not found

- Any ESP32-S3 SuperMini model, and any GY-61 or ADXL335 module model.

## On the internet, without an account

| Where | Result |
| --- | --- |
| EasyEDA's public library (the addresses its editor uses) | **An S3 SuperMini model, downloaded and now in use:** "SuperMini ESP32-S3_TrueSize", attached to the user footprint "S3SUPERMINIPADS" by shadowtechdefender. No licence stated. LCSC's own footprints `COMM-SMD_ESP32-S3-SUPERMINI` and `COMM-TH_ESP32S3-SUPERMINI` have no model but give the board size (18.00 x 23.50 mm) and the pin grid. For the GY-61: 136 user footprints looked at; nine carry a 3D model, none of them of the module |
| Waveshare | A STEP file of its ESP32-S3-Zero is public (`files.waveshare.com/wiki/ESP32-S3-Zero/`). Not used: the Zero is a different board with a different pin order (5V, GND, 3V3, 1 to 6 on one side) |
| GitHub (repository search) | Two S3 SuperMini footprints, no 3D model: `9veedz/esp32s3supermini` (MIT), `pakolicztamas/esp32-s3-supermini-c1101-pcb` (MIT). The first one confirmed the pin order and the 15.24 mm row spacing; copies are in this folder. Seven repositories for "gy-61 adxl335": code, no models |
| Printables (public API) | Only enclosures for the S3 SuperMini; the two STEP files tried held case parts and no board |
| GrabCAD, Cults3D, SnapMagic | They list board models and want a signed-in account to download |

## What follows from it

- The SuperMini is shown with the downloaded model; a plain FreeCAD solid of the same size stands in for it when
  a board is exported as STEP. Details: `3D Files/Claude Build/prototype-modules/downloaded/SOURCE.md`.
- The GY-61 is still a stand-in drawn in FreeCAD. With the owner's GrabCAD account a real one can be had in a
  minute: save it into `PCB Files/Claude Build/Prototype/Proto_Etch.3dshapes/` and its offset and rotation are set in the footprint.
- The board length that sellers print (22.5 mm) is not what the CAD sources draw (23.5 mm): the footprint and the
  stand-in were changed to 23.5 mm. To be measured on the real module.

Working files of the search: `easyeda/` (the mesh as downloaded and a preview picture), the two GitHub footprints,
`ESP32-S3_SuperMini_standin_rev1_22.52mm.step` (the stand-in before the change).
