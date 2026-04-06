# register_weekly_poster.ps1
# Registers the weekly AI poster as a Windows Task Scheduler job
# Run this once from PowerShell as Administrator:
#   cd "C:\Users\Saeed\OneDrive\Desktop\AI-Employee\Gold-AI-Employee"
#   .\register_weekly_poster.ps1

$ScriptPath = "/mnt/c/Users/Saeed/OneDrive/Desktop/AI-Employee/Gold-AI-Employee/Watchers/weekly_ai_poster.py"
$LogPath    = "/tmp/weekly_ai_poster.log"

$action = New-ScheduledTaskAction `
    -Execute "wsl.exe" `
    -Argument "-e bash -c `"DISPLAY=:0 python3 $ScriptPath >> $LogPath 2>&1`""

$trigger = New-ScheduledTaskTrigger `
    -Weekly `
    -DaysOfWeek Sunday `
    -At "8:00PM"

$settings = New-ScheduledTaskSettingsSet `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 30) `
    -StartWhenAvailable `
    -RunOnlyIfNetworkAvailable

# Remove old task if exists
Unregister-ScheduledTask -TaskName "WeeklyAIPoster" -Confirm:$false -ErrorAction SilentlyContinue

Register-ScheduledTask `
    -TaskName    "WeeklyAIPoster" `
    -Description "Posts weekly AI-topic content to LinkedIn and Facebook (Gold Tier AI Employee)" `
    -Action      $action `
    -Trigger     $trigger `
    -Settings    $settings `
    -RunLevel    Highest

Write-Host ""
Write-Host "✅ WeeklyAIPoster task registered!" -ForegroundColor Green
Write-Host "   Schedule : Every Sunday at 8:00 PM"
Write-Host "   Script   : $ScriptPath"
Write-Host "   Log      : $LogPath"
Write-Host ""
Write-Host "To run it right now for testing:"
Write-Host "   Start-ScheduledTask -TaskName WeeklyAIPoster"
Write-Host ""
Write-Host "To preview next post without posting:"
Write-Host "   wsl -e bash -c `"python3 $ScriptPath --dry-run`""
