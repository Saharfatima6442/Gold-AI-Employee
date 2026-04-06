# Gold Tier AI Employee — Windows Task Scheduler Registration
# Run this script as Administrator in PowerShell

$pythonPath = "python"
$scriptPath = "C:\Users\Saeed\OneDrive\Desktop\AI-Employee\Gold-AI-Employee\Watchers\audit_logger.py"

$action = New-ScheduledTaskAction `
    -Execute $pythonPath `
    -Argument $scriptPath

$trigger = New-ScheduledTaskTrigger `
    -Weekly `
    -DaysOfWeek Sunday `
    -At "8:00PM"

$settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1)

$task = Register-ScheduledTask `
    -TaskName "WeeklyCEOBriefing" `
    -Action $action `
    -Trigger $trigger `
    -Settings $settings `
    -Description "Gold Tier AI Employee: Generates weekly CEO briefing every Sunday at 8PM" `
    -RunLevel Highest `
    -Force

Write-Host "Task registered: $($task.TaskName)" -ForegroundColor Green
Write-Host ""

# Register Social Media Scheduler — runs every day at 9AM
$action2 = New-ScheduledTaskAction `
    -Execute $pythonPath `
    -Argument "C:\Users\Saeed\OneDrive\Desktop\AI-Employee\Gold-AI-Employee\Watchers\social_media_scheduler.py"

$trigger2 = New-ScheduledTaskTrigger -Daily -At "9:00AM"

$task2 = Register-ScheduledTask `
    -TaskName "DailySocialMedia" `
    -Action $action2 `
    -Trigger $trigger2 `
    -Settings $settings `
    -Description "Gold Tier AI Employee: Posts scheduled social media content daily at 9AM" `
    -RunLevel Highest `
    -Force

Write-Host "Task registered: $($task2.TaskName)" -ForegroundColor Green
Write-Host ""
Write-Host "Verify with:"
Write-Host "  Get-ScheduledTask -TaskName 'WeeklyCEOBriefing'"
Write-Host "  Get-ScheduledTask -TaskName 'DailySocialMedia'"
