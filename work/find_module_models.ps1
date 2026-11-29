# Lists files whose NAME suggests a 3D model or library of the prototype's modules.
# Only names are read. Output: work\find_module_models.txt
param(
    [string[]]$Roots = @('D:\', "$env:USERPROFILE")
)

$patterns = @(
    '*supermini*', '*super_mini*', '*super-mini*', '*super mini*',
    '*s3*mini*', '*s3*zero*', '*adxl335*', '*adxl-335*', '*gy-61*', '*gy61*', '*gy_61*'
)
$outFile = Join-Path $PSScriptRoot 'find_module_models.txt'
$results = New-Object System.Collections.Generic.List[string]

foreach ($root in $Roots) {
    foreach ($pattern in $patterns) {
        $target = Join-Path $root $pattern
        $lines = & cmd /c "dir /s /b /a-d `"$target`" 2>nul"
        foreach ($line in $lines) {
            if ($line -and ($line -notmatch '\\node_modules\\|\\\.git\\|\\AppData\\Local\\Temp\\|\\\$Recycle')) {
                $results.Add($line)
            }
        }
    }
}

$unique = $results | Sort-Object -Unique
$unique | Set-Content -LiteralPath $outFile -Encoding UTF8
"found $(@($unique).Count) names; list in $outFile"
