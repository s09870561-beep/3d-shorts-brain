# Run as Administrator. Raises the Windows GPU timeout (TDR) from 2 s to 60 s so long EEVEE draws are not killed.
$k = "HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers"
New-ItemProperty -Path $k -Name TdrDelay -PropertyType DWord -Value 60 -Force | Out-Null
New-ItemProperty -Path $k -Name TdrDdiDelay -PropertyType DWord -Value 60 -Force | Out-Null
Get-ItemProperty $k | Select-Object TdrDelay, TdrDdiDelay | Format-Table
Write-Host "Done. Restart the PC for the new GPU timeout to take effect." -ForegroundColor Green
