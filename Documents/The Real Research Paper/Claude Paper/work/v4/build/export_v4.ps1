# Version 4: lets Word fill in the table of contents, saves the .docx and exports the PDF.
# With -PagesFile it also writes the page of every numbered table and figure, read from Word itself, so that the
# builder can type them into the List of Tables and the List of Figures at the next build.
param(
    [string]$Document = "D:\Antigravity\Projects\SHM-Capstone\Documents\The Real Research Paper\Claude Paper\SHM_Research_Claude_Revision_v4_Rewrite.docx",
    [string]$PagesFile = ""
)
$ErrorActionPreference = "Stop"
$pdf = [System.IO.Path]::ChangeExtension($Document, ".pdf")
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Document, $false, $false)
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) { $toc.UpdatePageNumbers() }
    $pages = $doc.ComputeStatistics(2)
    $words = $doc.ComputeStatistics(0)
    if ($PagesFile -ne "") {
        # A caption is a paragraph that begins "Table 3. " or "Figure 12. "; 1 = wdActiveEndAdjustedPageNumber,
        # the page number as it is printed (the body of the paper starts again at 1).
        $tables = [ordered]@{}
        $figures = [ordered]@{}
        foreach ($paragraph in $doc.Paragraphs) {
            $text = $paragraph.Range.Text
            if ($text -match '^(Table|Figure) (\d+)\. ') {
                $kind = $Matches[1]
                $number = $Matches[2]
                $page = [int]$paragraph.Range.Information(1)
                if ($kind -eq "Table") {
                    if (-not $tables.Contains($number)) { $tables[$number] = $page }
                } else {
                    if (-not $figures.Contains($number)) { $figures[$number] = $page }
                }
            }
        }
        $result = [ordered]@{
            tables = $tables
            figures = $figures
            pdf_pages = [int]$pages
            source = "Microsoft Word: printed page number of each caption"
        }
        $json = $result | ConvertTo-Json -Depth 4
        [System.IO.File]::WriteAllText($PagesFile, $json, (New-Object System.Text.UTF8Encoding($false)))
    }
    $doc.Save()
    $doc.SaveAs2($pdf, 17)
    $doc.Close($false)
    Write-Output "pages=$pages words=$words"
} finally {
    $word.Quit()
}
