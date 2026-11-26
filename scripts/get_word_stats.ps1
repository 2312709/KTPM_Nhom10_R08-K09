$filePath = (Join-Path $PSScriptRoot "..\docs\Bao_Cao_Do_An_KTPM_Nhom10_R08_K09_Chuan_40_80_Trang.docx")
$fullPath = [System.IO.Path]::GetFullPath($filePath)
try {
    $wordApp = New-Object -ComObject Word.Application
    $wordApp.Visible = $false
    $doc = $wordApp.Documents.Open($fullPath)
    $pages = $doc.ComputeStatistics(2)
    $words = $doc.ComputeStatistics(0)
    $doc.Close([ref]$false)
    $wordApp.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($wordApp) | Out-Null
    Write-Host "EXACT_WORD_PAGES: $pages"
    Write-Host "EXACT_WORD_WORDS: $words"
} catch {
    Write-Host "ERROR: $($_.Exception.Message)"
}
