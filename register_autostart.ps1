# Windows'da botni avtomatik ishga tushirish (Windows yoqilganda).
# Administrator PowerShell'da ishga tushiring.
$ErrorActionPreference = "Stop"

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$taskName = "TalabaAI_bot"
$runScript = Join-Path $here "run_forever.bat"

if (-not (Test-Path $runScript)) {
    throw "run_forever.bat topilmadi: $runScript"
}

$action = New-ScheduledTaskAction -Execute $runScript -WorkingDirectory $here
$triggerLogOn = New-ScheduledTaskTrigger -AtLogOn
$triggerStartup = New-ScheduledTaskTrigger -AtStartup

$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RestartCount 999 `
    -RestartInterval (New-TimeSpan -Minutes 1) `
    -ExecutionTimeLimit ([TimeSpan]::Zero) `
    -MultipleInstances IgnoreNew

Register-ScheduledTask `
    -TaskName $taskName `
    -Action $action `
    -Trigger @($triggerLogOn, $triggerStartup) `
    -Settings $settings `
    -Description "TalabaAI Telegram bot (auto-restart + autostart)" `
    -Force

Write-Host "Scheduled Task o'rnatildi: $taskName"
Write-Host "O'chirish: Unregister-ScheduledTask -TaskName '$taskName' -Confirm:`$false"

# 24/7: Windows uxlab qolmasin (tarmoq uzilishi/power source almashinuvi bo'lsa ham)
try {
    powercfg /change standby-timeout-ac 0
    powercfg /change standby-timeout-dc 0
    powercfg /change hibernate-timeout-ac 0
    powercfg /change hibernate-timeout-dc 0
    powercfg /change monitor-timeout-ac 0
    powercfg /change disk-timeout-ac 0
    Write-Host "Power sleep/hibernate timeout'lari 0 qilindi."
} catch {
    Write-Warning "powercfg sozlamalarini o'zgartirib bo'lmadi. Administrator sifatida qayta ishga tushiring."
}
