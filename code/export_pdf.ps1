# Export the report DOCX to PDF via Word COM automation.
# The table of contents is already cached in the DOCX, so no field update is run.
$ErrorActionPreference = "Stop"

$base = Split-Path -Parent $PSScriptRoot
$docxPath = Join-Path $base "report\Password_Cracking_Tools_Report.docx"
$pdfPath  = Join-Path $base "report\Password_Cracking_Tools_Report.pdf"

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0

try {
    $doc = $word.Documents.Open($docxPath, $false, $true, $false)
    # wdFormatPDF = 17
    $doc.SaveAs2($pdfPath, 17)
    $doc.Close($false)
    Write-Output "PDF exported: $pdfPath"
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
