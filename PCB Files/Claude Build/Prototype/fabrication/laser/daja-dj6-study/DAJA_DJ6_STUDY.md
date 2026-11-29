---
title: DAJA DJ6 laser - its USB port, its maker's program and manual (study, nothing changed)
type: study-note
project: SHM-Capstone / Claude Build
status: read-only study on 2026-11-29; no byte was sent to the laser; firmware not copied; the maker's program read but not run
updated: 2026-11-29
tags: [shm-capstone, claude-build, laser, daja-dj6, pcb-fabrication, serial-protocol]
---

# DAJA DJ6: what its USB port, its maker's program and its manual show

> **Input**: the owner's DAJA DJ6 laser engraver on USB and the maker's USB drive (E:), 2026-11-29, with his word:
> "study it first, you can copy the firmware, but do not do anything directly to it that will break it."  
> **Output**: this note, one capture file, and the working files named under "Where the evidence is".
> **Nothing on the laser was changed. No byte was sent to it. The maker's program was not run.**

**The maker's drive was altered by a worm on this laptop the moment it was plugged in.** Its files are intact but now
sit in a hidden folder, `E:\USB Drive\DJ6 BT\`. Do not open the shortcut `E:\USB Drive.lnk`. See
`USB_WORM_FOUND_ON_THIS_LAPTOP.md` in this folder.

## In short

| Question | Answer | Basis |
| --- | --- | --- |
| Does it speak GRBL (LaserGRBL, LightBurn)? | No. Its own binary frames at 921,600 baud | heard on the port; the same frames are in the maker's program |
| Could the firmware be copied? | No. Nothing in the port's language or in the maker's program reads the firmware out, and the USB bridge's control lines do not put the chip in a boot mode | pulse test; the program's command list |
| Is there a firmware file from the maker for it? | None found. The program holds web addresses of firmware files for other models (K6, JL1 to JL4, L1, L3, Z2 to Z4), none named for the DJ6 | read in the program; not downloaded |
| Does it have to trace paths like the DJ7 to be fast? | **It already can.** One job holds a picture burned line by line and, beside it, a list of points traced as a path. The programs call that mode "Outline", "Contour" or "Cutting" | read in the program and in the manual; **not tried on the laser** |
| Can a path file be given to it? | The maker's Windows program (v2.2.0) opens **DXF** and **HPGL** (`.plt`, `.hpgl`) beside pictures. DXF is read in millimetres | read in the program; a test DXF was read with the program's own DXF library |
| Working area | **80 x 75 mm** as the laser itself reports and as the program assumes; 80 x 80 mm in the manual | the status frame; the program |
| Step | 0.05 mm: 1,600 x 1,500 points over the area | the status frame; the program |
| Is a firmware change advised? | **No.** No copy, no file to go back to, and no need | all of the above |

## What was done

| Step | How | Sent to the laser |
| --- | --- | --- |
| Which port, which USB chip | Windows device list | nothing |
| Listening at 15 speeds from 9,600 to 2,000,000 baud, a few seconds each | PowerShell, `System.IO.Ports.SerialPort`, DTR and RTS off | nothing |
| One 120 ms pulse on RTS, then one on DTR, while listening | the same | no data; only the two control lines moved |
| 24 s capture at 921,600 baud | the same; saved as `heartbeat_capture_921600_listen_only.tsv` (SHA-256 `4aef3696c0e463ac588064e1b20e0dd6f9617ce458a463cfebd9bdf2867279ec`) | nothing |
| Three web searches for the DJ6's controller, protocol and firmware | search service | - |
| The maker's drive listed; the English manual (23 pages, pictures only) looked at page by page | file listing; the pictures taken out of the PDF with pypdf | - |
| The maker's installer listed and three files unpacked from it: the program (`bin\diao.jar`), its start script, and the DXF library | WinRAR's `UnRAR.exe`; the installer is a self-extracting RAR 5 archive. **It was not run** | - |
| The program's own 158 classes turned into readable listings | `javap -p -c` of JDK 17. The classes were read, not run | - |
| A test DXF read with the program's DXF library, by the same calls the program makes | a 60-line Java file, `java -cp kabeja-0.4.jar` | - |

## The laser's status frame, now read

The laser sends this frame about every 1.5 s without being asked (1.48 to 1.53 s over 16 frames, all identical).
The program's class `She_bei`, method `jie_xi_shu_ju`, takes it apart as follows. Two-byte numbers have the high
byte first.

```
BA 01 | 00 1C | 01 | 00 07 | 00 50 | 00 4B | 00 00 | 00 00 | 00 | 0A | 64 | 0F | 00 00 | 00 | 00 | 01 | C8 | 02 | 02 C2
```

| Bytes | Field (the program's name) | Captured | Meaning |
| --- | --- | --- | --- |
| 0 | start | `BA` | every frame from the laser starts with BA; every frame to it with AB |
| 1 | frame kind | 1 | status |
| 2-3 | length | 28 | of the whole frame |
| 4 | `ying_jian` | 1 | hardware version |
| 5-6 | `ruan_jian` | 7 | firmware version |
| 7-8 | `kuan_du` | 80 | width of the working area, mm |
| 9-10 | `gao_du` | 75 | height of the working area, mm |
| 11-12, 13-14 | `x`, `y` | 0, 0 | head position, in steps |
| 15 | `jin_du` | 0 | progress, per cent |
| 16 | `shen_du` | 10 | depth setting |
| 17 | `gong_lv` | 100 | power setting |
| 18 | `dai_ji` | 15 | weak light (the pointer beam) |
| 19-20 | `bao_xu_hao` | 0 | number of the data packet it expects |
| 21 | `zhuang_tai1` | 0 | state bits: 0x10 engraving, 0x02 paused, 0x40 previewing, 0x80 roller; the value 1 means update mode |
| 22 | `zhuang_tai2` | 0 | bits 0-2 a state number, bits 3-4 accuracy, 0x40 infrared head |
| 23 | `ji_xing` | 1 | machine type (bits switch buttons on in the program) |
| 24 | - | 200 | the step: 10 / 200 = 0.05 mm |
| 25 | `xing_hao` | 2 | model number |
| 26-27 | sum | 706 | all bytes before it, added up |

The length and the sum were recomputed from the capture and agree. What was a guess in the first version of this
note (80 and 75 as travel, 100 and 15 as power and weak light) is now read from the program. The program starts
with the same 80, 75 and 0.05 before any laser is connected.

## The commands, as the maker's program builds them

Read in class `She_bei`. **None of these was sent.** Each frame is `AB`, a command byte, the frame's length as two
bytes, the content, and the sum of all bytes before as two bytes. The bytes are as the program builds them; what
each is for is read from the program's own names and from where it calls them, not from a trial.

| Command byte | The program's name | What it is for |
| --- | --- | --- |
| `01` | `cha_xun` | ask for the status frame |
| `02`, `03` | `gun_zhou`, `guan_gun_zhou` | roller attachment on, off |
| `04` | `yu_lan` | show the frame of the job with the weak beam: x, y, width, height |
| `06` | `ting_zhi_yu_lan` | stop showing it |
| `07` | `ting_zhi` | stop |
| `08`, `09` | `zan_ting`, `ji_xu` | pause, go on |
| `0A` | `IAP` | **put the firmware in update mode.** No button or menu of the program leads to it |
| `0B` | `gl_sd` | power and depth |
| `0C` | `she_zhi` | weak light and number of passes |
| `0D` | `chu_shi_hua` | initialise; the program sends it before it announces a job |
| `10` | `diao_ke` | start the job that was loaded |
| `16`, `17` | `1064`, `guan_1064` | infrared head on, off |
| `64` | `qing_flash` with 18 values | clear the job memory and announce a job (below) |
| `67` | `qing_flash` | clear the job memory. Not used by the program |
| `69` | `fu_wei` | restart. Not used by the program |

**A job**, from `mainJFrame.diao_ke`: a picture at one bit per point, eight points to a byte, row after row; then a
list of points for the path, four bytes each (x and y in steps). The announcement (`64`) carries 18 values. Read
with certainty: the number of data packets, the picture's width and height in points, where the picture and the
path's points begin in the data (34 and 34 plus the picture's bytes), a power and a depth for each of the two, the
number of points, and the number of passes. Six more values are taken to be the picture's place and the path's
frame, from their order only. The data follow in packets of 4,094 bytes. Then `10` starts it.

How the laser treats the gaps between points of a path (where the beam is off) was **not** worked out.

## What the maker's programs take in

| Item | Value | Where it is from |
| --- | --- | --- |
| Windows program on the drive | `Laser_ble_64_v2.2.0(230320).exe`: a self-extracting archive of a Java 8 runtime and the program `diao.jar` (dated 2023-03-20), started by `javaws.exe -jar diao.jar` | the archive's listing |
| Files it opens | `.bmp, .jpg, .png, .jpeg, .gif, .xj, .plt, .hpgl, .dxf` | the text of its file window |
| The manual shows an older version (1.4) with | `.nc, .bmp, .jpg, .png, .jpeg, .gif, .xj, .plt, .hpgl` | manual page 16. `.nc` is not in v2.2.0's list |
| DXF | lines, polylines, circles, arcs, ellipses, splines (`CIRCLE, LINE, LWPOLYLINE, POLYLINE, ELLIPSE, SPLINE, MLINE, ARC`); every coordinate is divided by 0.05, so **the file is read in millimetres** | class `jie_xi_dxf` |
| HPGL | `PU, PD, PA, PR`; 40 units to the millimetre | class `jie_xi_PLT` |
| Picture modes | Black and white, Grayscale, **Outline** (the manual also says Contour; the phone app says Cutting), Sketch | manual pages 8 and 15 |
| Passes | "Number of times", which the manual says works in contour mode only | manual page 19 |
| On the picture | black and white invert, horizontal flip, vertical flip, centre; place and size typed in millimetres | manual page 14 |
| Phone app | the same four modes; separate power and depth for cutting; accuracy low, medium, high (high by default) | manual pages 4, 8, 9 |
| The maker's settings for "Metal Paint" | power 100, depth 30 to 40 (page 2); power 100, depth 50 to 60 in the phone app's table (page 9) | the manual. The two tables differ; neither was tried |

From the manual's data page: 450 nm, laser head 3 W, supply 12 V 2 A, engraving area 80 x 80 mm, resolution
0.05 mm, best focus 30 to 50 mm (the focus page says 3.5 to 6 cm), data port USB type B, control "PWM".

## Firmware

1. **Not copied, and no way found to copy it.** The command list has no "read memory". The update command (`0A`)
   takes a firmware in; nothing gives one out.
2. **There is an update mode**, so a firmware could be written through this same port. That is exactly the step
   not to take: there is no copy of what is in the laser now and no DJ6 firmware file to return to.
3. The program holds an older update window (class `Gu_jian`) that the program never opens. It speaks an older
   command style and fetches `K6.bin`, `JL1.bin` and so on from `jiakuo25.0594.bftii.com`. No file is named for
   the DJ6. Nothing was fetched.
4. **The controller chip is still unknown.** A test that could name it without opening the case and without
   sending anything: listening at 115,200 baud while the owner switches the laser off and on. Some chips print a
   few lines of text at that moment. Not done.
5. LaserGRBL and LightBurn cannot drive it. But since its language is now known, a small program on the PC could
   take G-code or DXF and speak the laser's frames. That is a translator beside the laser, not a change to it.
   **Not written.** Its first run would be a real engraving and needs the owner's word.

## Ways forward, safest first

| Way | State | Risk to the laser |
| --- | --- | --- |
| A. Better input: pictures straight from KiCad, already negative, flipped, to scale and on the laser's own 0.05 mm grid | **Done** for the prototype board: `../` (the laser folder) | none |
| B. Path work with the maker's own program: a DXF of the isolation paths in Outline mode | To try: `../Laser_vector_test_30.0x15.0mm.dxf` on a painted scrap | none: an ordinary engraving |
| C. A translator on the PC for G-code or DXF | Possible now; not written | none to the firmware; a wrong frame could start an unwanted job, so first runs on scrap at the lowest power |
| D. Looking at the controller board (which chip, which pads) | Not done | none if nothing is unplugged under power |
| E. New firmware | **Not advised** | permanent if it goes wrong |

## Working area

The laser reports 80 x 75 mm and the program draws that. The manual and the box say 80 x 80 mm. The prototype
board is 72 x 59 mm: 4 mm to spare on each side across and 8 mm along, with its 72 mm along the 80 mm axis.

## Where the evidence is

| What | Where |
| --- | --- |
| The capture | `heartbeat_capture_921600_listen_only.tsv` in this folder |
| The manual's pages as pictures | `work/daja-dj6-manual-view/` at the repository root (page 4 data, 7 parameters, 15 modes, 16 file types) |
| The three files unpacked from the installer | `work/daja-dj6-vendor-software/unpacked/bin/` (`diao.jar` SHA-256 `ba936339620e5e2a351b54926a4d55c7b31684239789fb6eba7a3d85058d6c2e`) |
| The listings of the program's classes | `work/daja-dj6-vendor-software/javap_all_app_classes.txt`; `She_bei` and `Quan_ju` also on their own |
| The DXF check | `work/daja-dj6-vendor-software/dxf-check/CheckDxf.java` |
| The installer itself | `E:\USB Drive\DJ6 BT\1.EN\01_Windows\software\Laser_ble_64_v2.2.0(230320).exe`, SHA-256 `0243e7fc0fb3a46fc100869297d23b908ff35dd9409543ec5c30d485c5657d2c`, 69,445,027 bytes |

## Not done, not known

- Nothing was sent to the laser. No engraving, no movement, no setting was started or changed. The case was not
  opened.
- The maker's program was not installed and not run. What is said about it is read from its files and its manual.
  Whether its DXF and Outline modes burn a clean line in black paint, and how fast, is **not known**.
- The commands were read, not tried. A command's name in the program is the only basis for what it does.
- Whether the installer on the drive is byte for byte the maker's own cannot be shown here: there is no published
  checksum to compare with. Its archive unpacked without a checksum error and its files carry dates of 2020 to
  2023.
