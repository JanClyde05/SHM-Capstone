
# Exports the PDF of version 2 from the .docx as it is, without changing the .docx.
$ErrorActionPreference = "Stop"
$folder = "D:\Antigravity\Projects\SHM-Capstone\Documents\The Real Research Paper\Claude Paper"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open("$folder\SHM_Research_Claude_Revision_v2_ADXL335.docx", $false, $true)
    $pages = $doc.ComputeStatistics(2)
    $words = $doc.ComputeStatistics(0)
    $doc.SaveAs2("$folder\SHM_Research_Claude_Revision_v2_ADXL335.pdf", 17)
    $doc.Close($false)
    Write-Output "pages=$pages words=$words"
} finally {
    $word.Quit()
}
