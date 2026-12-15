# Keeps Windows from sleeping until render_full\DONE.txt exists. No settings are changed; it ends on its own.
$sig = '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
$k = Add-Type -MemberDefinition $sig -Name Pw -Namespace W -PassThru
while (-not (Test-Path "D:\3d shorts\ripcurrent\render_full\DONE.txt")) {
    [void]$k::SetThreadExecutionState([uint32]"0x80000001")   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
    Start-Sleep -Seconds 50
}
[void]$k::SetThreadExecutionState([uint32]"0x80000000")
