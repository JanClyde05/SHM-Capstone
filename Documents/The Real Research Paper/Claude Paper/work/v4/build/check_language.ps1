# Version 4: lists what Word's spelling check and grammar check flag in the built paper.
#
#   powershell -ExecutionPolicy Bypass -File check_language.ps1
#
# Nothing is changed in the file (it is opened read-only). Names of persons, places and products are flagged by
# the spelling check as a matter of course; look for the words that are none of these. The grammar list is short
# and mostly harmless: read each line once. Takes a few minutes.
param(
    [string]$Document = "D:\Antigravity\Projects\SHM-Capstone\Documents\The Real Research Paper\Claude Paper\SHM_Research_Claude_Revision_v4_Rewrite.docx"
)
$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Document, $false, $true)

    $seen = @{}
    foreach ($item in $doc.SpellingErrors) {
        $text = $item.Text
        if (-not $seen.ContainsKey($text)) { $seen[$text] = 0 }
        $seen[$text] = $seen[$text] + 1
    }
    Write-Output ("SPELLING: {0} distinct words flagged" -f $seen.Count)
    foreach ($key in ($seen.Keys | Sort-Object)) { Write-Output ("  {0}  ({1})" -f $key, $seen[$key]) }

    $passages = New-Object System.Collections.Generic.List[string]
    foreach ($item in $doc.GrammaticalErrors) {
        # 1 = wdActiveEndAdjustedPageNumber: the page number as printed
        $passages.Add(("  page {0}: {1}" -f $item.Information(1), ($item.Text -replace "\s+", " ")))
    }
    Write-Output ("GRAMMAR: {0} passages flagged" -f $passages.Count)
    foreach ($line in $passages) { Write-Output $line }

    $doc.Close($false)
} finally {
    $word.Quit()
}
