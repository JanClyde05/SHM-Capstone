
$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open("D:\Antigravity\Projects\SHM-Capstone\Documents\The Real Research Paper\Claude Paper\SHM_Research_Claude_Revision_v3_CAD_Simulation.docx", $false, $true)
    $index = 0
    foreach ($table in $doc.Tables) {
        $index++
        $first = $table.Cell(1,1).Range.Text
        if ($first.Length -gt 28) { $first = $first.Substring(0, 28) }
        $first = $first -replace "[\r\a]", ""
        $startPage = $table.Range.Information(3)
        $rows = $table.Rows.Count
        $lastPage = $table.Rows.Item($rows).Range.Information(3)
        $keep = $table.Cell(1,1).Range.ParagraphFormat.KeepWithNext
        $keep2 = $table.Cell([Math]::Min(3,$rows),1).Range.ParagraphFormat.KeepWithNext
        $allow = $table.Rows.AllowBreakAcrossPages
        Write-Output ("{0} | {1} | rows {2} | pages {3}-{4} | keepNext r1 {5} r3 {6} | allowBreak {7}" -f $index, $first, $rows, $startPage, $lastPage, $keep, $keep2, $allow)
    }
    $doc.Close($false)
} finally {
    $word.Quit()
}
