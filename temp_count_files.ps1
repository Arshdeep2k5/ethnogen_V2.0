$snap = "d:\Ethnogen_V2\pre_fix_snapshot"
$files = Get-ChildItem -Path $snap -Recurse -File
$dirs = Get-ChildItem -Path $snap -Recurse -Directory
Write-Host "=== pre_fix_snapshot/ File Count & Size ==="
Write-Host ("Total files: " + $files.Count)
$totalSize = ($files | Measure-Object Length -Sum).Sum
$mb = [math]::Round($totalSize/1MB, 2)
Write-Host ("Total size: " + $totalSize + " bytes (" + $mb + " MB)")
Write-Host ("Total subdirectories: " + $dirs.Count)
Write-Host ""
Write-Host "=== Top-level files ==="
Get-ChildItem -Path $snap | Where-Object { -not $_.PSIsContainer } | ForEach-Object { Write-Host ("  " + $_.Name + " (" + $_.Length + " bytes)") }
Write-Host ""
Write-Host "=== Subdirectory tree (names only) ==="
Get-ChildItem -Path $snap -Recurse -Directory | ForEach-Object { Write-Host ("  " + $_.FullName.Substring($snap.Length+1)) }