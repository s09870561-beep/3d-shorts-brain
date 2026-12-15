# Gate 6 final render runner - "How a Cave Becomes a Home"
# Crash-resumable: renders only missing/corrupt frames, in headless chunks of 250 frames (fresh Blender process per
# chunk to stop GPU-memory creep), retries each chunk, logs per-frame times, and finally verifies all 1999 PNGs end
# with a valid IEND chunk.  Run from PowerShell:   & "D:\3d shorts\cave\render_gate6.ps1"
param([int]$Start = 1, [int]$End = 1999, [int]$Chunk = 250, [int]$Retries = 3)

$Blender = "D:\blender\blender-5.2.4-windows-x64\blender.exe"
$Blend   = "D:\3d shorts\cave\cave.blend"
$Logger  = "D:\3d shorts\_temp\cave_build\gate6_logger.py"
$Out     = "D:\3d shorts\cave\frames"
$Log     = Join-Path $Out "gate6_render_log.txt"

if (Get-Process -Name blender -ErrorAction SilentlyContinue) {
    Write-Host "Blender is already running - close every Blender window first (the 4 GB GPU cannot share)." -ForegroundColor Red
    exit 2
}
foreach ($p in @($Blender, $Blend, $Logger)) { if (-not (Test-Path $p)) { Write-Host "Missing: $p" -ForegroundColor Red; exit 3 } }
New-Item -ItemType Directory -Force -Path $Out | Out-Null

function Get-FramePath([int]$f) { Join-Path $Out ("frame_{0:D4}.png" -f $f) }
function Test-Png([string]$p) {
    if (-not (Test-Path $p)) { return $false }
    if ((Get-Item $p).Length -lt 2048) { return $false }
    $fs = [System.IO.File]::OpenRead($p)
    try {
        $head = New-Object byte[] 8; [void]$fs.Read($head, 0, 8)
        [void]$fs.Seek(-12, [System.IO.SeekOrigin]::End)
        $tail = New-Object byte[] 12; [void]$fs.Read($tail, 0, 12)
    } finally { $fs.Close() }
    $sig = ($head[0] -eq 0x89) -and ($head[1] -eq 0x50) -and ($head[2] -eq 0x4E) -and ($head[3] -eq 0x47)
    return $sig -and ([System.Text.Encoding]::ASCII.GetString($tail, 4, 4) -eq "IEND")
}
function Write-Log([string]$m) { $line = "{0}  {1}" -f (Get-Date -Format s), $m; Write-Host $line; Add-Content -Path $Log -Value $line }

Write-Log "Gate 6 start: frames $Start-$End, chunk $Chunk, retries $Retries"
for ($s = $Start; $s -le $End; $s += $Chunk) {
    $e = [Math]::Min($s + $Chunk - 1, $End)
    for ($try = 1; $try -le $Retries; $try++) {
        $missing = @()
        for ($f = $s; $f -le $e; $f++) {
            $p = Get-FramePath $f
            if (-not (Test-Png $p)) { if (Test-Path $p) { Remove-Item $p -Force }; $missing += $f }
        }
        if ($missing.Count -eq 0) { Write-Log "chunk $s-$e complete"; break }
        Write-Log ("chunk {0}-{1} try {2}: rendering {3} missing frames ({4}..{5})" -f $s, $e, $try, $missing.Count, $missing[0], $missing[-1])
        $t0 = Get-Date
        & $Blender -b $Blend --python $Logger -s $missing[0] -e $missing[-1] -a *>> (Join-Path $Out ("gate6_blender_{0:D4}.log" -f $s))
        Write-Log ("chunk {0}-{1} try {2}: blender exit {3} after {4:N0} s" -f $s, $e, $try, $LASTEXITCODE, ((Get-Date) - $t0).TotalSeconds)
    }
}
$bad = @()
for ($f = $Start; $f -le $End; $f++) { if (-not (Test-Png (Get-FramePath $f))) { $bad += $f } }
if ($bad.Count -eq 0) { Write-Log ("VERIFIED: all {0} frames present with valid PNG signature + IEND" -f ($End - $Start + 1)); exit 0 }
Write-Log ("INCOMPLETE: {0} frames missing/corrupt: {1}" -f $bad.Count, (($bad | Select-Object -First 40) -join ",")); exit 1
