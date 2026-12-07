# Cap nhat moi truong (so chuong, chu thich, tham chieu, muc luc, danh sach bang / hinh) va xuat PDF bang Word chay an.
# Chi dong dung Word do script nay mo; Word dang mo san cua nguoi dung khong bi dong.
param([string]$RA)
$truoc = @(Get-Process WINWORD -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
$w = New-Object -ComObject Word.Application
$moi = @(Get-Process WINWORD -ErrorAction SilentlyContinue | Where-Object { $truoc -notcontains $_.Id } | ForEach-Object { $_.Id })
if ($moi.Count -eq 0) {
    # COM gan vao Word dang mo cua nguoi dung: khong an, khong dong cua so cua ho; dung lai.
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($w)
    "LOI: khong mo duoc Word rieng (Word cua nguoi dung dang mo). Dong Word roi chay lai."
    exit 2
}
function Thu($viec) {
    for ($lan = 1; $lan -le 12; $lan++) {
        try { return (& $viec) } catch { if ($lan -eq 12) { throw }; "Word ban, thu lai lan $lan" | Write-Host; Start-Sleep 10 }
    }
}
try {
    Thu { $w.Visible = $false } | Out-Null
    Thu { $w.DisplayAlerts = 0 } | Out-Null
    $d = Thu { $w.Documents.Open($RA) }
    for ($k = 1; $k -le 2; $k++) {
        Thu { $d.Fields.Update() } | Out-Null
        foreach ($s in $d.Sections) { foreach ($h in $s.Headers) { $h.Range.Fields.Update() | Out-Null }; foreach ($f in $s.Footers) { $f.Range.Fields.Update() | Out-Null } }
        Thu { foreach ($t in $d.TablesOfContents) { $t.Update() } } | Out-Null
        Thu { foreach ($t in $d.TablesOfFigures) { $t.Update() } } | Out-Null
    }
    Thu { $d.Save() } | Out-Null
    Thu { $d.ExportAsFixedFormat($RA.Substring(0, $RA.Length - 5) + ".pdf", 17) } | Out-Null
    "So trang: " + (Thu { $d.ComputeStatistics(2) })
    Thu { $d.Close(0) } | Out-Null
} finally {
    try { $w.Quit() } catch {}
    Start-Sleep 3
    foreach ($id in $moi) { Stop-Process -Id $id -Force -ErrorAction SilentlyContinue }
}
