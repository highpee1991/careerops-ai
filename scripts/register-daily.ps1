# Explicit owner authorization is required before running this installer.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot\..").Path
$name = 'CareerOps AI - Daily Discovery'
if (Get-ScheduledTask | Where-Object { $_.TaskName -eq $name -or (($_.Actions.Arguments -join ' ') -match 'careerops.*(daily\.mjs|discover\.mjs|discover:daily)') }) {
    throw 'An existing CareerOps task must be reviewed before registration.'
}
$node = (Get-Command node.exe).Source
$action = New-ScheduledTaskAction -Execute $node -Argument ('"' + $root + '\scripts\daily.mjs"') -WorkingDirectory $root
$at = [DateTime]::UtcNow.Date.AddHours(8).ToLocalTime()
if ($at -le (Get-Date)) { $at = $at.AddDays(1) }
$trigger = New-ScheduledTaskTrigger -Daily -At $at
$trigger.StartBoundary = $at.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 35) -RestartCount 2 -RestartInterval (New-TimeSpan -Minutes 30) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $name -Action $action -Settings $settings -Trigger $trigger -Principal $principal -Description '09:00 Lagos discovery on the existing local CareerOps stack. No mailbox or application submission.' | Select-Object TaskName,State
Get-ScheduledTaskInfo -TaskName $name | Select-Object NextRunTime
