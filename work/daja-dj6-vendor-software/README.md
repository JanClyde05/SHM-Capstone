---
title: Working files of the DAJA DJ6 study
type: working-folder-note
project: SHM-Capstone / Claude Build
updated: 2026-11-29
---

# Working files of the DAJA DJ6 study

> **Input**: the installer on the laser maker's USB drive, `Laser_ble_64_v2.2.0(230320).exe`.  
> **Output**: what `PCB Files/Claude Build/Prototype/fabrication/laser/daja-dj6-study/DAJA_DJ6_STUDY.md` rests on.

Nothing here was run except the open-source DXF library, with the check in `dxf-check/`.

| File | What it is |
| --- | --- |
| `unpacked/bin/diao.jar` | The maker's program, unpacked from the installer with `UnRAR.exe`. Not run |
| `unpacked/bin/Laser.bat` | Its start script: `javaws.exe -jar diao.jar` |
| `unpacked/bin/lib/kabeja-0.4.jar` | The DXF library the program uses |
| `javap_all_app_classes.txt` | `javap -p -c -constants` of the program's own 158 classes (packages `examples` and `up`) |
| `javap_She_bei.txt`, `javap_Quan_ju.txt`, `javap_Gu_jian.txt` | The same for the device class, the status class and the unused update window |
| `dxf-check/CheckDxf.java` | Reads a DXF with the library by the calls the program makes and counts what it finds: `java -cp unpacked/bin/lib/kabeja-0.4.jar dxf-check/CheckDxf.java file.dxf` |

The names in the listings are Chinese words in Latin letters: `She_bei` device, `ming_ling` command, `diao_ke`
engrave, `yu_lan` preview, `jiao_yan` checksum, `kuan_du` width, `gao_du` height, `fen_bian_lv` resolution,
`gong_lv` power, `shen_du` depth, `Gu_jian` firmware, `jie_xi` parse.
