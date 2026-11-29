# Builds version 4 of the paper from its text files.
#
#   powershell -ExecutionPolicy Bypass -File build_all.ps1
#
# Needs: Python 3 (standard library only) and Microsoft Word. Nothing else.
# Steps of one pass:  build_v4.py writes the .docx  ->  Word fills in the table of contents, exports the PDF and
# reports the page of every table and figure (list_pages.json)  ->  the next pass types those pages into the List
# of Tables and the List of Figures. The passes stop when the page numbers no longer change (usually two passes).
param(
    [string]$Python = "",
    [int]$MaxPasses = 4
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if ($Python -eq "") {
    if (Test-Path "C:\Python314\python.exe") { $Python = "C:\Python314\python.exe" } else { $Python = "python" }
}
$pagesFile = Join-Path $here "list_pages.json"

function Get-PageSignature([string]$path) {
    if (-not (Test-Path $path)) { return "" }
    $data = Get-Content -Raw -Encoding UTF8 $path | ConvertFrom-Json
    $parts = @()
    foreach ($kind in @("tables", "figures")) {
        foreach ($property in ($data.$kind.PSObject.Properties | Sort-Object { [int]$_.Name })) {
            $parts += "$kind $($property.Name)=$($property.Value)"
        }
    }
    return ($parts -join "; ")
}

$before = Get-PageSignature $pagesFile
for ($pass = 1; $pass -le $MaxPasses; $pass++) {
    & $Python (Join-Path $here "build_v4.py")
    if ($LASTEXITCODE -ne 0) { throw "build_v4.py failed" }
    $exported = & (Join-Path $here "export_v4.ps1") -PagesFile $pagesFile
    $after = Get-PageSignature $pagesFile
    Write-Output "pass ${pass}: $exported"
    if ($after -eq $before) {
        Write-Output "The page numbers of the two lists agree with the exported file. Done."
        exit 0
    }
    $before = $after
}
Write-Output "The page numbers were still changing after $MaxPasses passes. Run the script again."
exit 1
