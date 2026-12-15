# Run as Administrator. Adds a fixed 12-16 GB pagefile on D: (keeps the existing C: one), then asks to reboot.
$ErrorActionPreference = "Stop"
$cs = Get-CimInstance Win32_ComputerSystem
if ($cs.AutomaticManagedPagefile) { Set-CimInstance -InputObject $cs -Property @{ AutomaticManagedPagefile = $false } }
$d = Get-CimInstance Win32_PageFileSetting | Where-Object { $_.Name -like "d:*" }
if ($d) {
    Set-CimInstance -InputObject $d -Property @{ InitialSize = [uint32]12288; MaximumSize = [uint32]16384 }
} else {
    New-CimInstance -ClassName Win32_PageFileSetting -Property @{ Name = "D:\pagefile.sys"; InitialSize = [uint32]12288; MaximumSize = [uint32]16384 } | Out-Null
}
Get-CimInstance Win32_PageFileSetting | Format-Table Name, InitialSize, MaximumSize
Write-Host "Done. Restart the PC for the D: pagefile to take effect." -ForegroundColor Green
