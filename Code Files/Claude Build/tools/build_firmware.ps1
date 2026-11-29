# Builds the three firmware variants one after the other and keeps each compiler's output.
# Written by the assistant on 2026-11-28; run from the repository root.
$ErrorActionPreference = "Continue"
$cli = "C:/Program Files/Arduino IDE/resources/app/lib/backend/resources/arduino-cli.exe"
$fqbn = "esp32:esp32:esp32s3:USBMode=hwcdc,CDCOnBoot=cdc,UploadMode=default,CPUFreq=240,FlashMode=qio,FlashSize=16M,PSRAM=opi,PartitionScheme=custom,LoopCore=1,EventsCore=1,EraseFlash=none"
$root = "D:\Antigravity\Projects\SHM-Capstone\Code Files\Claude Build"
$sketch = Join-Path $root "firmware\SHM_Claude"
$variants = @(
    @{ name = "jlcpcb"; flag = "" },
    @{ name = "epdc"; flag = "compiler.cpp.extra_flags=-DSHM_BOARD_EPDC" },
    @{ name = "simulated"; flag = "compiler.cpp.extra_flags=-DSHM_SIMULATED_FRONTEND" }
)
$summary = Join-Path $root "build\build-summary.txt"
"started $(Get-Date -Format s)" | Out-File -Encoding utf8 $summary
foreach ($variant in $variants) {
    $buildPath = Join-Path $root ("build\" + $variant.name)
    $log = Join-Path $root ("build\" + $variant.name + "-compile.log")
    $arguments = @("compile", "--no-color", "--fqbn", $fqbn, "--build-path", $buildPath)
    if ($variant.flag -ne "") {
        $arguments += @("--build-property", $variant.flag)
    }
    $arguments += $sketch
    $started = Get-Date
    & $cli @arguments 2>&1 | Out-File -Encoding utf8 $log
    $code = $LASTEXITCODE
    $seconds = [int]((Get-Date) - $started).TotalSeconds
    "$($variant.name): exit $code after $seconds s" | Out-File -Encoding utf8 -Append $summary
}
"finished $(Get-Date -Format s)" | Out-File -Encoding utf8 -Append $summary
