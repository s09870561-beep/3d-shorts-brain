# Crash-proof final render manager: one fresh Blender process per frame (releases GPU memory every frame),
# skips finished frames (resumable), retries crashed frames, and only for a frame that keeps crashing uses a
# smaller internal ray-tracing buffer (output stays 1080x1920). Log: renders\final\render_log.txt
$B   = "D:\blender\blender-5.2.4-windows-x64\blender.exe"
$BLEND = "D:\3d shorts\derinkuyu\derinkuyu.blend"
$S   = "D:\3d shorts\derinkuyu\scripts\final_settings.py"
$OUT = "D:\3d shorts\derinkuyu\renders\final"
$LOG = "$OUT\render_log.txt"
New-Item -ItemType Directory -Force $OUT | Out-Null
function Log($m) { $line = "{0}  {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $m; Add-Content -Path $LOG -Value $line }
function Done($n) { $q = Join-Path $OUT ("f_{0:D4}.png" -f $n); (Test-Path $q) -and ((Get-Item $q).Length -gt 20000) }

Log "=== render manager started ==="
$start = Get-Date; $rendered = 0; $doneCount = (1..2088 | Where-Object { Done $_ }).Count
for ($fr = 1; $fr -le 2088; $fr++) {
    if (Done $fr) { continue }
    $p = Join-Path $OUT ("f_{0:D4}.png" -f $fr)
    foreach ($attempt in 1..5) {
        if (Test-Path $p) { Remove-Item $p -Force }                 # remove placeholder / partial file
        $env:RT_SCALE = $(if ($attempt -le 2) { "2" } elseif ($attempt -le 4) { "4" } else { "8" })
        Start-Sleep -Seconds 3                                         # let the GPU release memory between processes
        $t0 = Get-Date
        & $B -b $BLEND --python $S -f $fr 2>&1 | Out-Null
        if (Done $fr) {
            $rendered++; $doneCount++; $sec = ((Get-Date) - $t0).TotalSeconds
            $left = 2088 - $doneCount
            $avg = ((Get-Date) - $start).TotalSeconds / $rendered
            Log ("f{0:D4} ok  {1,5:N1}s  rt={2}  left={3}  eta={4:N1}h" -f $fr, $sec, $env:RT_SCALE, $left, ($left * $avg / 3600))
            break
        } else {
            Log ("f{0:D4} CRASH attempt {1} (rt={2})" -f $fr, $attempt, $env:RT_SCALE)
            if ($attempt -eq 5) { Log ("f{0:D4} FAILED after 5 attempts - needs attention" -f $fr) }
        }
    }
}
$miss = (1..2088 | Where-Object { -not (Done $_) })
Log ("=== finished. missing frames: {0} {1}" -f $miss.Count, ($miss -join ","))
