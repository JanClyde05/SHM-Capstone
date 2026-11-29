
$ErrorActionPreference = "Stop"
$folder = Split-Path -Parent $MyInvocation.MyCommand.Path
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    Get-ChildItem $folder -Filter *.docx | Sort-Object Name | ForEach-Object {
        $doc = $word.Documents.Open($_.FullName, $false, $true)
        $pages = $doc.ComputeStatistics(2)
        $words = $doc.ComputeStatistics(0)
        $doc.SaveAs2([System.IO.Path]::ChangeExtension($_.FullName, ".pdf"), 17)
        $doc.Close($false)
        Write-Output ("{0}: pages={1} words={2}" -f $_.Name, $pages, $words)
    }
} finally {
    $word.Quit()
}
