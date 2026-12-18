# Diagnóstico solo lectura. Uso: .\run_discovery.ps1 192.168.1.50   |   .\run_discovery.ps1
param([string]$Ip)
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$py = (Get-Command python -ErrorAction SilentlyContinue)
if (-not $py) { $py = Get-Command py -ErrorAction Stop }
if ($Ip) {
  & $py.Source "$dir\adb_discovery.py" --connect $Ip @args
} else {
  & $py.Source "$dir\adb_discovery.py" @args
}
