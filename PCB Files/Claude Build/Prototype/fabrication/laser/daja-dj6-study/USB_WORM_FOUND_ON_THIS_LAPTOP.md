---
title: A USB worm is running on this laptop (found while reading the laser maker's drive)
type: finding
project: SHM-Capstone
status: found and described on 2026-11-29; nothing removed, nothing stopped; cleaning is the owner's decision and needs administrator rights
updated: 2026-11-29
tags: [shm-capstone, security, usb-worm, laptop]
---

# A USB worm is running on this laptop

> **Input**: the laser maker's USB drive, plugged in as E: on 2026-11-29 at 08:24.  
> **Output**: this note. Everything in it was read without administrator rights. **Nothing was run from the
> drive, nothing was deleted, stopped or changed on the laptop.**

## In short

1. When the drive was plugged in, something on this laptop rewrote it within three seconds: the maker's files
   were moved into a hidden folder and a shortcut was put in their place that starts a hidden program.
2. That something is a Windows service installed on this laptop. Its files have been here since
   **5 December 2025**. It is running now.
3. The program it carries onto every USB drive is, byte for byte, a file that lies in `C:\Windows\System32\wsvcz\`.
4. By its file names and behaviour it matches published descriptions of a worm that spreads by USB drives and
   mines cryptocurrency. That match is by description only: the files were not analysed here.
5. Microsoft Defender is switched on and lists no threat.

## What to do first

- **Do not open the shortcut `USB Drive.lnk`**, on this or any other computer. On another computer it asks for
  administrator rights and, if given, installs the same thing there.
- The maker's files are intact in the hidden folder `E:\USB Drive\DJ6 BT\`.
- Until the laptop is clean, every USB drive and memory card plugged into it gets the same treatment. Drives
  used since December 2025 very probably carry it already: with hidden files shown, look for a folder `sysvolume`
  and a shortcut `USB Drive.lnk`.
- Back the project up over the network (git push, a cloud folder), not by USB drive.

## What was found on the drive

All created on 2026-11-29 between 08:24:53 and 08:24:56.

| Item | What it is |
| --- | --- |
| `E:\USB Drive\` (hidden, system) | everything that was on the drive before, moved here: the folder `DJ6 BT` |
| `E:\USB Drive.lnk` (1,316 bytes, drive icon) | a shortcut that starts `E:\sysvolume\u868841.vbs` |
| `E:\sysvolume\u868841.vbs` | starts itself again with administrator rights, then runs the batch file hidden |
| `E:\sysvolume\u208281.bat` (hidden, system) | opens the hidden folder so that all looks normal; tells Microsoft Defender to leave the drive's folder and `C:\Windows\System32` alone; copies the `.dat` to `C:\Windows\System32\` as a `.dll` and starts it with `rundll32` |
| `E:\sysvolume\u717418.dat` (12,874,752 bytes) | a Windows program (it begins with `MZ`). SHA-256 `6497176D125C695A4BCED5033761D81A6AE147CC3A5D9A8E95098F480CC5F892`. Its own date is 29 August 2026 |
| `E:\sysvolume\u847379.bin` (4 bytes) | `98 C2 0D 00` |

## What was found on the laptop

| Item | Facts | 
| --- | --- |
| Service `u565589` | Starts with Windows, runs as LocalSystem inside `svchost.exe -k DcomLaunch`, loads `C:\Windows\System32\u565589.dll`. **Running** (process 4404, alone in it). Its registry key was last written on 29 August 2026 at 09:51:56. It has added its name to Windows' own list of the `DcomLaunch` group |
| `C:\Windows\System32\u565589.dll` | 6,620,672 bytes, created 29 August 2026 09:51:56, not signed, no version information. SHA-256 `71803501CD05F3952E190E61BC15DF517209AEDE920EA686A5615173B510AA9A` |
| `C:\Windows\System32\svctrl64.exe` | 6,904,832 bytes, created 5 December 2025 08:19:50, changed 29 August 2026 09:51:41, not signed, no version information. SHA-256 `7174F848D68EF3A2A9DC16B21091C9319523438EA2EC2A4B74037BF0939AF269`. Not running when looked at |
| `C:\Windows\System32\wsvcz\` | folder created 5 December 2025 08:19:50 |
| `...\wsvcz\u166786.dat` | 12,874,752 bytes, 29 August 2026 10:00:56. SHA-256 `6497176D125C695A4BCED5033761D81A6AE147CC3A5D9A8E95098F480CC5F892`: **identical to the file put on the drive** |
| `...\wsvcz\u680012.exe` | 6,455,808 bytes, 30 December 2025. SHA-256 `63AA8DA1AEDB07D075C13F700877A7525DF5B4F434C5F24026A77365517CB225`. **Running** as process 7436 since the last start of Windows (23 November 2026, 22:48:39), started by the service's process |
| `...\wsvcz\WinRing0x64.sys` | 14,544 bytes, 30 December 2025, validly signed (Noriyuki MIYAZAKI). A hardware-access driver. SHA-256 `11BD2C9F9E2397C9A16E0990E4ED2CF0679498FE0FD418A3DFDAC60B5C160EE5` |
| `...\wsvcz\wlogz.dat` | 272 bytes, not readable text, rewritten at each start of Windows |
| What the running program does | In 129.7 hours since Windows started it had used 136,527 seconds of processor time: on average 29 % of one of the 8 processor threads. While it was watched it used 0 to 1.5 % and kept trying to open a connection to `2.58.56.239`, port 443, without an answer |
| Microsoft Defender | On, real-time protection on, tamper protection on, definitions of 28 November 2026, last quick scan 24 November 2026. **No threat listed.** Its list of exclusions cannot be read without administrator rights |
| Windows | Windows 10 Pro, build 19045 |

The dates say: first installed on 5 December 2025, renewed on 30 December 2025 and on 29 August 2026.

Checked and not present: `C:\Windows\System32\u717418.dll` (the name the drive's batch file would use on a new
computer), a folder `C:\Windows \System32` (with a space), `svcinsty64.exe`. No start-up entry and no scheduled
task visible to an ordinary user points to these files; tasks hidden from an ordinary user were not seen.

## What it is, as far as that can be said

The pattern (a hidden `sysvolume` folder, a shortcut `USB Drive.lnk`, files named with one letter and six digits,
a `.dat` started through `rundll32`, a service in the `DcomLaunch` group, the folder `wsvcz`, `svctrl64.exe`,
`WinRing0x64.sys`) is the one described in three reports that a search service returned on 2026-11-29:

- AhnLab ASEC, "CoinMiner Malware Being Continuously Distributed via USB", 2025-11-27, `asec.ahnlab.com/en/91415/`
- Google Cloud security community (Mandiant), "Finding Malware: DIRTYBULK and Friends - USB Infections To Fuel
  Cybercriminal Coinmining Operations", 2025-07-29
- CyberProof, "Uncovering a Multi-Stage USB Cryptomining Attack", 2025-08-15

They describe a worm that spreads by USB drives and installs a cryptocurrency miner. **These pages were not
opened here; the summary is the search service's.** The files on this laptop were not taken apart, so what else
they may do is not known. The program has had full rights on this laptop for almost a year.

## Cleaning: a proposal, not done

It needs an administrator and a restart. In this order:

1. Windows Security, Virus and threat protection, Manage settings, Exclusions: remove every entry you did not add
   yourself. `C:\Windows\System32` is expected to be there.
2. Windows Security, Virus and threat protection, Scan options, **Microsoft Defender Offline scan**. The laptop
   restarts and scans before Windows starts.
3. Look again for the service and the files above. If they are still there, in a PowerShell window opened as
   administrator:

   ```powershell
   sc.exe config u565589 start= disabled
   Stop-Process -Name u680012 -Force
   Restart-Computer
   ```

   and after the restart, again as administrator:

   ```powershell
   Get-Process u*                       # nothing named u + six digits should be listed
   sc.exe delete u565589
   Remove-Item -LiteralPath 'C:\Windows\System32\u565589.dll' -Force
   Remove-Item -LiteralPath 'C:\Windows\System32\svctrl64.exe' -Force
   Remove-Item -LiteralPath 'C:\Windows\System32\wsvcz' -Recurse -Force
   ```

   The name `u565589` then remains in the `DcomLaunch` list in the registry
   (`HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Svchost`). It does no harm there. If you remove it, remove
   that one name only: the other names in that list are Windows' own and Windows does not start without them.
4. Each USB drive: delete `sysvolume` and `USB Drive.lnk`, then make the folder visible again and move its content
   back: `attrib -h -s "E:\USB Drive"`.
5. Tell whoever owns a computer where one of your drives was opened by its shortcut.
6. From a clean device, change the passwords that matter (mail, GitHub, school accounts). The reports describe a
   miner, not a password thief, but that is a description of other copies, not an examination of this one.

These file names and the service name are this laptop's. After a restart or an update of the worm they can
differ: look for the pattern, not only for the names.

## How this was read

File listings, file dates, SHA-256 sums, the first bytes of files, the service list, the registry keys of the
service, the process list with processor times, the list of network connections, and Microsoft Defender's status,
all with PowerShell as an ordinary user. The two script files on the drive were read as text.
