
$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open("D:\Antigravity\Projects\SHM-Capstone\Documents\The Real Research Paper\Claude Paper\SHM_Research_Claude_Revision_v2_ADXL335.docx", $false, $false)
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    foreach ($tof in $doc.TablesOfFigures) { $tof.Update() }
    $pages = $doc.ComputeStatistics(2)
    $words = $doc.ComputeStatistics(0)
    $doc.Save()
    $doc.SaveAs2("D:\Antigravity\Projects\SHM-Capstone\Documents\The Real Research Paper\Claude Paper\SHM_Research_Claude_Revision_v2_ADXL335.pdf", 17)
    $doc.Close($false)
    Write-Output "pages=$pages words=$words"
} finally {
    $word.Quit()
}
