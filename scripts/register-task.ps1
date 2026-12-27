# Register a scheduled task that runs `python -m localdots tick` every N minutes (no admin rights needed).
#   powershell -ExecutionPolicy Bypass -File scripts\register-task.ps1 -Root C:\path\to\workspace [-Minutes 15]
# Remove it with: Unregister-ScheduledTask -TaskName local-dots-tick
# (ASCII only: Windows PowerShell 5.1 misreads UTF-8 files without a BOM.)
param(
    [string]$Root = '',
    [int]$Minutes = 15,
    [string]$TaskName = 'local-dots-tick'
)
$ErrorActionPreference = 'Stop'

if ([string]::IsNullOrWhiteSpace($Root)) {
    $Root = (Get-Location).Path
}
$resolvedRoot = (Resolve-Path -Path $Root -ErrorAction Stop).Path
if (-not (Test-Path (Join-Path $resolvedRoot 'localdots.toml'))) {
    throw "localdots.toml was not found in $resolvedRoot. Pass -Root <workspace>."
}

$python = (Get-Command python -ErrorAction Stop).Source
# pythonw runs without a console window
$pythonw = Join-Path (Split-Path -Parent $python) 'pythonw.exe'
if (Test-Path $pythonw) { $python = $pythonw }

$arg = "-m localdots --root `"$resolvedRoot`" tick"
$action = New-ScheduledTaskAction -Execute $python -Argument $arg -WorkingDirectory $resolvedRoot
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes $Minutes)
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -DontStopIfGoingOnBatteries -AllowStartIfOnBatteries `
    -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 3)

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings `
    -Description "local-dots: run the dots that are due ($resolvedRoot)" -Force | Out-Null
Write-Host "Registered $TaskName (every $Minutes min, workspace $resolvedRoot). Log: $resolvedRoot\state\localdots.log"
