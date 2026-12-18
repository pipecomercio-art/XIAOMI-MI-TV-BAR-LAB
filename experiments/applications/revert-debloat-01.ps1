# Revierte DEBLOAT-01. Uso: .\revert-debloat-01.ps1   (requiere C:\adb\adb.exe y la Xiaomi en 192.168.1.50)
$adb="C:\adb\adb.exe"; & $adb connect 192.168.1.50:5555
Get-Content "$PSScriptRoot\debloat-01.txt" | Where-Object { $_ -and -not $_.StartsWith("#") } | ForEach-Object { & $adb -s 192.168.1.50:5555 shell "su -c 'pm enable $_'" }
