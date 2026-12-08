param([switch]$Console)

$ten = "PhongKham"
$py = if (Test-Path ".venv\Scripts\python.exe") { ".venv\Scripts\python.exe" } else { "python" }
$tuyChon = @("--noconfirm", "--clean", "--onedir", "--name", $ten)
if (-not $Console) { $tuyChon += "--windowed" }

& $py -m PyInstaller @tuyChon main.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Build loi, dung lai."
    exit 1
}

Remove-Item "dist\$ten\data" -Recurse -Force -ErrorAction SilentlyContinue
Copy-Item data -Destination "dist\$ten" -Recurse
Write-Host "Xong: dist\$ten\$ten.exe"
