# Sniper reel FINAL: 1185 full-resolution PNGs. Resumable: run again and it only renders missing frames.
$ErrorActionPreference = 'Continue'
$out = 'D:\3d shorts\sniper\final_frames'; $log = 'D:\3d shorts\sniper\final_render.log'; $N = 1185
New-Item -ItemType Directory -Force $out | Out-Null
Add-Type -Namespace W -Name P -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][W.P]::SetThreadExecutionState([uint32]'0x80000001' -bor 1)   # keep the PC awake while this script runs
function Say($t) { "$(Get-Date -Format 'HH:mm:ss') $t" | Out-File $log -Append -Encoding utf8 }
function Get-Done { @(Get-ChildItem $out -Filter 'f_????.png' | Where-Object { $_.Length -gt 20000 }).Count }
Say "START done=$(Get-Done) pid=$PID"; $stall = 0
while ((Get-Done) -lt $N -and $stall -lt 6) {
  if ((Get-PSDrive D).Free -lt 700MB) { Say 'FAILED disk almost full'; exit 1 }
  $b = Get-Done
  $p = Start-Process 'D:\blender\blender-5.2.4-windows-x64\blender.exe' -ArgumentList '-b "D:\3d shorts\sniper\sniper_v2_FINAL_LOCK.blend" --python-exit-code 3 --python "D:\3d shorts\sniper\scripts\v2_final.py" -- "D:/3d shorts/sniper/final_frames" 1-1185 100' -WindowStyle Hidden -PassThru -Wait -RedirectStandardOutput 'D:\3d shorts\_temp\sniper_v2\final_out.txt' -RedirectStandardError 'D:\3d shorts\_temp\sniper_v2\final_err.txt'
  $a = Get-Done; if ($a -eq $b) { $stall++; Start-Sleep 20 } else { $stall = 0 }
  Say "chunk exit=$($p.ExitCode) done=$a"
}
if ((Get-Done) -eq $N) { Say 'ALL DONE' } else { Say 'FAILED no progress after 6 tries' }
