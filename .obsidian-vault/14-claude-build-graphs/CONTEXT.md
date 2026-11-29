---
aliases: [Claude Build graphs, Claude Build graphify]
tags: [claude-build, graphs, mermaid, graphify, icm-l2]
updated: 2026-11-28
---

# Claude Build — Graphs (Graphify)

> Stage 14 | ICM L2 Contract  
> **Input**: Stages 09–13 and the folder READMEs  
> **Output**: Mermaid diagrams of the Claude Build: signal chain, folders, what is made from what, how far each part is checked

## 1. Signal Chain

```mermaid
flowchart LR
    BR["Bridge deck<br/>traffic vibration"] --> A["ADXL335 A<br/>lower lobe"]
    BR --> B["ADXL335 B<br/>right wing"]
    BR --> C["ADXL335 C<br/>left wing"]
    A --> FA["RC 54 Hz"] --> CA["ADS131M04 A"]
    B --> FB["RC 54 Hz"] --> CB["ADS131M04 B"]
    C --> FC["RC 54 Hz"] --> CC["ADS131M04 C"]
    CLK["8.000 MHz clock<br/>ESP32 LEDC"] --> CA & CB & CC
    CA & CB & CC -->|"SPI, 3906.25 SPS"| MCU["ESP32-S3<br/>FIR 352 taps, keep 1 in 39"]
    MCU -->|"100.16 SPS, node frame"| SES["Session<br/>10 windows of 60 s"]
    SES --> FFT["Hann + FFT<br/>peak 0.5–20 Hz"]
    FFT --> MED["Median of 10 windows"]
    MED --> FS["LittleFS<br/>summary, windows, raw"]
    FS --> AP["Wi-Fi AP 192.168.4.1<br/>dashboard"]
    AP --> APP["SPAN app<br/>Android"]

    style BR fill:#0d1117,stroke:#ffb300,color:#ffb300
    style MCU fill:#0d1117,stroke:#00e5ff,color:#00e5ff
    style APP fill:#0d1117,stroke:#00e676,color:#00e676
```

## 2. Folders of the Claude Build

```mermaid
graph TB
    ROOT["SHM-Capstone/"]
    PCB["PCB Files/Claude Build/"]
    CODE["Code Files/Claude Build/"]
    D3["3D Files/Claude Build/"]
    DOCS["Documents/"]
    VAULT[".obsidian-vault/ 09–14"]

    ROOT --> PCB & CODE & D3 & DOCS & VAULT
    PCB --> JLC["JLCPCB/<br/>4-layer project + fabrication"]
    PCB --> EPDC["EPDC/<br/>2-layer project + fabrication"]
    PCB --> PROTO["Prototype/<br/>hand-etch module board,<br/>layout by the owner"]
    PCB --> LIBS["libs/"]
    PCB --> PTOOLS["tools/<br/>schematic, router, layout, sims"]
    PCB --> PDOCS["docs/ 01–10<br/>figures, simulations, datasheets"]
    CODE --> FW["firmware/SHM_Claude/"]
    CODE --> SIM["simulator/"]
    CODE --> APP["android_app/"]
    CODE --> CTOOLS["tools/"]
    CODE --> BUILD["build/<br/>jlcpcb, epdc, simulated"]
    D3 --> ENC["enclosure/<br/>FCStd, export, renders"]
    D3 --> MODS["prototype-modules/<br/>SuperMini mesh + solids, GY-61"]
    DOCS --> PAPER["The Real Research Paper/<br/>Claude Paper/"]
    DOCS --> LET["Letters/<br/>DPWH Bridge Access Request/"]
    DOCS --> DOST["For PCB Ordering - DOST/"]

    style ROOT fill:#0d1117,stroke:#00e5ff,color:#00e5ff
    style PCB fill:#0d1117,stroke:#ff3d3d,color:#ff3d3d
    style CODE fill:#0d1117,stroke:#00e676,color:#00e676
    style D3 fill:#0d1117,stroke:#ffb300,color:#ffb300
    style DOCS fill:#0d1117,stroke:#a0cce0,color:#a0cce0
```

## 3. What Is Made From What

```mermaid
flowchart TB
    DS["Datasheets"] --> SCH["Schematics<br/>rev C, rev D"]
    REQ["Owner's requirements"] --> SCH
    SCH --> NET["Netlists"] --> BRD["Boards<br/>JLCPCB, EPDC"]
    LIM["Limits<br/>JLCPCB web, EPDC Annex A"] --> BRD
    BRD --> FAB["Gerbers, drill, BOM, positions"]
    BRD --> STEP["Board STEP models"] --> ENC["Enclosure<br/>FreeCAD"]
    BRD --> PINS["Pin map + axis map<br/>docs/04"]
    PINS --> FW["Firmware 0.4.0"]
    METH["Approved method<br/>GPT Build"] --> FW
    FW -->|"taps, rates, scale, axes,<br/>signal model, dashboard"| SIM["Simulator"]
    CIR["Circuit simulations S1–S5"] --> SIM
    FW -->|"web routes"| APP["SPAN app"]
    APP --> SIM
    BRD --> FIG["Paper figures 3.2, 3.3, 3.5"]
    FW --> PAPER["Paper v3"]
    FIG --> PAPER
    V1["Paper v1"] --> V2["Paper v2"] --> PAPER
    CIR --> PAPER
    SIM --> PAPER
    ENC --> PAPER
    APP --> PAPER
    REQ --> PSCH["Prototype schematic P2"] --> PBRD["Prototype board<br/>parts placed"]
    MESH["SuperMini mesh<br/>EasyEDA library"] --> PBRD
    PBRD --> PAPER
    INT["Engineer's reading<br/>sources, formulas"] --> APP
    INT --> PAPER
    PAPER --> LET["DPWH letters"]
    ENC --> LET

    style SCH fill:#0d1117,stroke:#ff3d3d,color:#ff3d3d
    style FW fill:#0d1117,stroke:#00e676,color:#00e676
    style PAPER fill:#0d1117,stroke:#a0cce0,color:#a0cce0
```

Read it as a rule: when a box changes, everything downstream of it is stale until made again.

## 4. How Far Each Part Is Checked

```mermaid
flowchart LR
    L1["designed"] --> L2["checked in CAD"] --> L3["compiles / builds"] --> L4["simulated"] --> L5["built"] --> L6["measured"] --> L7["validated in the field"]

    P1["Boards"] -.-> L2
    P2["Enclosure"] -.-> L2
    P3["Firmware"] -.-> L3
    P4["App on a phone,<br/>simulated node"] -.-> L4
    P5["Method on made-up data"] -.-> L4
    P6["Paper v3, letters"] -.-> L1
    P7["Prototype: schematic,<br/>parts placed"] -.-> L2

    style L5 fill:#1a0033,stroke:#ff3d3d,color:#ff3d3d
    style L6 fill:#1a0033,stroke:#ff3d3d,color:#ff3d3d
    style L7 fill:#1a0033,stroke:#ff3d3d,color:#ff3d3d
```

Nothing has reached "built".

## 5. One Session

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> PRECHECK: precheck
    PRECHECK --> IDLE: after 10 s, accepted or rejected
    IDLE --> ARMED: start, only after an accepted precheck
    ARMED --> RECORDING: 5 s countdown over
    ARMED --> PROCESSING: stop
    RECORDING --> PROCESSING: 600 s done, stop, or fault
    PROCESSING --> AWAITING_COUNT: windows processed, files stored
    PROCESSING --> ERROR: storage failed
    AWAITING_COUNT --> COMPLETE: finalize with vehicle tally
    AWAITING_COUNT --> ERROR: summary not saved
    COMPLETE --> PRECHECK: next session
    ERROR --> PRECHECK: next session
```

State names as in the firmware's `session.cpp`; the simulator uses the same.

## 6. Decisions Waiting

```mermaid
flowchart TB
    Q1{"EPDC accepts<br/>the 6 points?"} -->|yes| E["Build EPDC board<br/>firmware -DSHM_BOARD_EPDC"]
    Q1 -->|no / no answer| J["Build JLCPCB board"]
    J --> H["First hour checks<br/>FRONTEND, SELFTEST, CAL"]
    E --> H
    Q2{"Title change<br/>approved?"} -->|yes| T["Paper, letters: new title"]
    Q2 -->|no| K["Keep registered title<br/>+ sentence in Definition of Terms"]
    Q3{"DPWH permission<br/>in writing?"} -->|yes| F["Field sessions"]
    Q3 -->|not yet| W["No field work"]
    H --> F
    Q4{"Adviser accepts<br/>paper v3's additions?"} -->|yes| V3["Paper v3<br/>+ one sentence in the abstract"]
    Q4 -->|no| V2["Paper v2"]
    Q5{"Prototype laid out<br/>and etched by the owner?"} -->|yes| PF["Write the prototype's<br/>firmware build"]

    style Q1 fill:#0d1117,stroke:#ffb300,color:#ffb300
    style Q4 fill:#0d1117,stroke:#ffb300,color:#ffb300
    style Q5 fill:#0d1117,stroke:#ffb300,color:#ffb300
    style Q2 fill:#0d1117,stroke:#ffb300,color:#ffb300
    style Q3 fill:#0d1117,stroke:#ffb300,color:#ffb300
```

## Links

- [[09-claude-build-overview/CONTEXT|09 Overview]] · [[10-claude-build-hardware/CONTEXT|10 Hardware]] · [[11-claude-build-firmware/CONTEXT|11 Firmware + Simulator]] · [[12-claude-build-app-ai/CONTEXT|12 App + AI]] · [[13-claude-build-documents/CONTEXT|13 Documents]]
- [[07-graphs]] — graphs of the earlier MPU6050 build
