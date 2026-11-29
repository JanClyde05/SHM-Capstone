
# Draws pages of a Word document as PNG pictures (through Word's own page metafiles). Read-only.
param(
    [string]$Document,
    [string]$Pages,
    [string]$OutDir,
    [int]$Width = 1000
)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Document, $false, $true)
    $window = $doc.ActiveWindow
    $window.View.Type = 3
    $pane = $window.ActivePane
    $total = $pane.Pages.Count
    New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
    foreach ($item in $Pages.Split(",")) {
        $number = [int]$item
        if ($number -lt 1 -or $number -gt $total) { continue }
        $bits = $pane.Pages.Item($number).EnhMetaFileBits
        $stream = New-Object System.IO.MemoryStream(,$bits)
        $metafile = New-Object System.Drawing.Imaging.Metafile($stream)
        $height = [int]($Width * $metafile.Height / $metafile.Width)
        $bitmap = New-Object System.Drawing.Bitmap($Width, $height)
        $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
        $graphics.Clear([System.Drawing.Color]::White)
        $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
        $graphics.DrawImage($metafile, 0, 0, $Width, $height)
        $target = Join-Path $OutDir ("page_{0:D3}.png" -f $number)
        $bitmap.Save($target, [System.Drawing.Imaging.ImageFormat]::Png)
        $graphics.Dispose(); $bitmap.Dispose(); $metafile.Dispose(); $stream.Dispose()
    }
    Write-Output "pages=$total"
    $doc.Close($false)
} finally {
    $word.Quit()
}
