# Gate 6 final render + mux for Reel #5 "How to Invent a Dam".
#   powershell -ExecutionPolicy Bypass -File "D:\3d shorts\dam\render_gate6.ps1"            (render missing frames, then both muxes)
#   ... -File render_gate6.ps1 -FramesOnly       (overnight: render/resume the 1560 PNGs only; no audio or captions needed yet)
#   ... -File render_gate6.ps1 -MuxOnly          (frames already complete: just rebuild the two MP4s)
#   ... -File render_gate6.ps1 -Chunk 40 -Retries 3
# Production settings come from dam.blend untouched (1080x1920, 32 spp, RT 1:2, shadows ON, full forest, motion blur ON);
# dm_final.py asserts them and never saves. Safe to stop and re-run at any time: finished PNGs are skipped (auto-resume).
# Close the Blender GUI first: the script waits while any other blender.exe is running (GUI + render overflow the 4 GB GPU).
param(
    [ValidateRange(1, 200)][int]$Chunk = 45,
    [ValidateRange(0, 10)][int]$Retries = 3,
    [switch]$MuxOnly,
    [switch]$FramesOnly
)
if ($MuxOnly -and $FramesOnly) { throw '-MuxOnly and -FramesOnly are mutually exclusive' }
$ErrorActionPreference = 'Stop'
$N        = 1560
$Blender  = 'D:\blender\blender-5.2.4-windows-x64\blender.exe'
$Blend    = 'D:\3d shorts\dam\dam.blend'
$PyFinal  = 'D:\3d shorts\_temp\dam_build\dm_final.py'
$Frames   = 'D:\3d shorts\dam\frames'
$Audio    = 'D:\3d shorts\dam\audio\dam_audio_master.wav'
$CapDir   = 'D:\3d shorts\dam\captions'
$Ass      = 'dam_captions.ass'
$Ffmpeg   = 'D:\ffmpeg\bin\ffmpeg.exe'
$Ffprobe  = 'D:\ffmpeg\bin\ffprobe.exe'
$OutFinal = 'D:\3d shorts\dam\dam_FINAL_1080p.mp4'
$OutClean = 'D:\3d shorts\dam\dam_FINAL_clean_1080p.mp4'
$LogDir   = 'D:\3d shorts\dam\logs'
$Log      = Join-Path $LogDir 'render_gate6.log'
New-Item -ItemType Directory -Force -Path $Frames, $LogDir | Out-Null

function Write-Log([string]$m) {
    $line = '[{0:yyyy-MM-dd HH:mm:ss}] {1}' -f (Get-Date), $m
    Write-Host $line
    Add-Content -Path $Log -Value $line -Encoding UTF8
}
function Get-FramePath([int]$f) { Join-Path $Frames ('frame_{0:D4}.png' -f $f) }
function Test-FrameDone([int]$f) {
    # complete = non-empty PNG whose last 8 bytes are the IEND chunk tag + CRC (a crash mid-write leaves a truncated file)
    $p = Get-FramePath $f
    if (-not (Test-Path -LiteralPath $p)) { return $false }
    $fi = Get-Item -LiteralPath $p
    if ($fi.Length -lt 1024) { return $false }
    $fs = [System.IO.File]::Open($p, 'Open', 'Read', 'ReadWrite')
    try {
        $buf = New-Object byte[] 8
        [void]$fs.Seek(-8, 'End'); [void]$fs.Read($buf, 0, 8)
    } finally { $fs.Close() }
    $iend = [byte[]](0x49, 0x45, 0x4E, 0x44, 0xAE, 0x42, 0x60, 0x82)
    for ($i = 0; $i -lt 8; $i++) { if ($buf[$i] -ne $iend[$i]) { return $false } }
    return $true
}
function Get-MissingFrames { @(1..$N | Where-Object { -not (Test-FrameDone $_) }) }
function Clear-BadFrames([int]$s, [int]$e) {
    # remove Blender placeholders / truncated PNGs so the no-overwrite render picks those frames up again
    foreach ($f in $s..$e) {
        $p = Get-FramePath $f
        if ((Test-Path -LiteralPath $p) -and -not (Test-FrameDone $f)) { Remove-Item -LiteralPath $p -Force; Write-Log "   removed incomplete $(Split-Path $p -Leaf)" }
    }
}
function Wait-NoOtherBlender {
    $waited = 0
    while (Get-Process -Name 'blender' -ErrorAction SilentlyContinue) {
        if ($waited % 600 -eq 0) { Write-Log 'waiting: another Blender is running (close the Blender GUI to continue)' }
        Start-Sleep -Seconds 30; $waited += 30
    }
}
function Invoke-Chunk([int]$s, [int]$e, [string]$tag) {
    Clear-BadFrames $s $e
    Wait-NoOtherBlender
    $out = Join-Path $LogDir ('blender_{0:D4}-{1:D4}.out.log' -f $s, $e)
    $err = Join-Path $LogDir ('blender_{0:D4}-{1:D4}.err.log' -f $s, $e)
    $args_ = @('-b', '--factory-startup', "`"$Blend`"", '--python', "`"$PyFinal`"", '--', "`"$Frames`"", "$s", "$e", 'frame_')
    $t0 = Get-Date
    $p = Start-Process -FilePath $Blender -ArgumentList $args_ -NoNewWindow -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
    $null = $p.Handle                                  # cache the handle so ExitCode is populated (PS 5.1)
    $p.WaitForExit()
    $rc = $p.ExitCode
    $sec = [int]((Get-Date) - $t0).TotalSeconds
    $missing = @($s..$e | Where-Object { -not (Test-FrameDone $_) })
    $times = @(Select-String -Path $out -Pattern '^FINAL f(\d+) ([\d.]+) s' -ErrorAction SilentlyContinue | ForEach-Object { [double]$_.Matches[0].Groups[2].Value })
    $avg = if ($times.Count) { '{0:N1}' -f (($times | Measure-Object -Average).Average) } else { 'n/a' }
    Write-Log ("{0} f{1}-{2}: exit {3}, {4}s, rendered {5}, avg {6} s/frame, still missing {7}" -f $tag, $s, $e, $rc, $sec, $times.Count, $avg, $missing.Count)
    if ($rc -ne 0) {
        Select-String -Path $out, $err -Pattern 'EXCEPTION|rror|out of memory' -ErrorAction SilentlyContinue | Select-Object -Last 3 |
            ForEach-Object { Write-Log ('   ' + $_.Line.Trim()) }
    }
    return ($rc -eq 0 -and $missing.Count -eq 0)
}
function Split-Runs([int[]]$fr, [int]$size) {
    # contiguous runs of missing frames, cut into chunks of <= $size; returns an array of @(start, end) pairs (never unrolled)
    $runs = New-Object System.Collections.ArrayList
    if ($fr.Count -gt 0) {
        $a = $fr[0]; $b = $fr[0]
        for ($i = 1; $i -le $fr.Count; $i++) {
            if ($i -lt $fr.Count -and $fr[$i] -eq $b + 1 -and ($b - $a + 1) -lt $size) { $b = $fr[$i]; continue }
            [void]$runs.Add(@($a, $b))
            if ($i -lt $fr.Count) { $a = $fr[$i]; $b = $fr[$i] }
        }
    }
    return , $runs.ToArray()
}

# ------------------------------------------------------------------------------------------- render (auto-resume)
$need = if ($FramesOnly) { @($Blender, $Blend, $PyFinal) } else { @($Blender, $Blend, $PyFinal, $Audio, (Join-Path $CapDir $Ass), $Ffmpeg) }
foreach ($p in $need) {
    if (-not (Test-Path -LiteralPath $p)) { throw "missing input: $p" }
}
Write-Log "=== render_gate6 start (chunk $Chunk, retries $Retries, MuxOnly=$MuxOnly, FramesOnly=$FramesOnly) ==="
if (-not $MuxOnly) {
    $miss = @(Get-MissingFrames)
    Write-Log ("frames done {0}/{1}, to render {2}" -f ($N - $miss.Count), $N, $miss.Count)
    foreach ($run in (Split-Runs $miss $Chunk)) {
        $s, $e = $run[0], $run[1]
        $ok = $false
        for ($try = 0; $try -le $Retries -and -not $ok; $try++) {
            $ok = Invoke-Chunk $s $e ($(if ($try) { "retry $try" } else { 'chunk' }))
        }
        if (-not $ok) {
            # chunk keeps failing: fall back to one Blender process per frame (stability on the 4 GB GPU)
            foreach ($f in @($s..$e | Where-Object { -not (Test-FrameDone $_) })) {
                $okf = $false
                for ($try = 0; $try -le $Retries -and -not $okf; $try++) { $okf = Invoke-Chunk $f $f "single (try $try)" }
                if (-not $okf) { Write-Log "   frame $f FAILED after $($Retries + 1) attempts" }
            }
        }
    }
}
$miss = @(Get-MissingFrames)
if ($miss.Count) {
    Write-Log ("STOP: {0} frames still missing ({1} ...). Re-run this script to resume; no MP4 written." -f $miss.Count, (($miss | Select-Object -First 10) -join ', '))
    exit 1
}
Write-Log "all $N frames verified (PNG IEND present)"
if ($FramesOnly) {
    Write-Log '=== -FramesOnly: PNG sequence complete. Run again with -MuxOnly once dam_audio_master.wav is final. ==='
    exit 0
}

# ------------------------------------------------------------------------------------------- mux: H.264 High CRF 16 yuv420p + AAC 320k + faststart
$vEnc = @('-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p',
          '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv')
$aEnc = @('-c:a', 'aac', '-b:a', '320k', '-ar', '48000')
$inp  = @('-y', '-hide_banner', '-loglevel', 'warning', '-stats', '-framerate', '30', '-start_number', '1',
          '-i', (Join-Path $Frames 'frame_%04d.png'), '-i', $Audio, '-map', '0:v:0', '-map', '1:a:0', '-frames:v', "$N")
$cs   = 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p'
function Invoke-Ffmpeg([string[]]$a, [string]$what) {
    Write-Log "ffmpeg: $what"
    & $Ffmpeg @a
    if ($LASTEXITCODE -ne 0) { Write-Log "ffmpeg FAILED ($what), exit $LASTEXITCODE"; exit 1 }
}
Push-Location $CapDir                                  # libass paths stay relative (no drive-colon escaping in the filtergraph)
try {
    Invoke-Ffmpeg ($inp + @('-vf', "subtitles=$($Ass):fontsdir=fonts,$cs") + $vEnc + $aEnc + @('-movflags', '+faststart', $OutFinal)) 'captioned master'
    Invoke-Ffmpeg ($inp + @('-vf', $cs) + $vEnc + $aEnc + @('-movflags', '+faststart', $OutClean)) 'clean captionless master'
} finally { Pop-Location }

foreach ($o in @($OutFinal, $OutClean)) {
    $info = & $Ffprobe -v error -count_frames -select_streams v:0 -show_entries 'stream=width,height,nb_read_frames,profile,pix_fmt' -of 'default=nw=1:nk=0' $o
    $dur  = & $Ffprobe -v error -show_entries 'format=duration' -of 'default=nw=1:nk=1' $o
    Write-Log ("{0}: {1} | duration {2} s" -f (Split-Path $o -Leaf), (($info | Out-String).Trim() -replace '\r?\n', ', '), $dur)
}
Write-Log '=== render_gate6 done ==='
