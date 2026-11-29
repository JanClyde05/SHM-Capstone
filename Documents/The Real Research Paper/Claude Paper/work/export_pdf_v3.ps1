
# Version 3: lets Word recalculate the table of contents, saves the .docx and exports the PDF.
$ErrorActionPreference = "Stop"
$folder = "D:\Antigravity\Projects\SHM-Capstone\Documents\The Real Research Paper\Claude Paper"
$name = "SHM_Research_Claude_Revision_v3_CAD_Simulation"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open("$folder\$name.docx", $false, $false)
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)
    $words = $doc.ComputeStatistics(0)
    $doc.Save()
    $doc.SaveAs2("$folder\$name.pdf", 17)
    $doc.Close($false)
    Write-Output "pages=$pages words=$words"
} finally {
    $word.Quit()
}
