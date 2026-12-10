param([string]$Name,[string]$Command,[string]$WorkingDirectory='<WORK_DIR>')
$dest='<WORK_DIR>\tmp\astra-commands'
New-Item -ItemType Directory -Force $dest | Out-Null
$log=Join-Path $dest ($Name+'.log')
if(Test-Path $log){throw "Existing evidence: $log"}
New-Item -ItemType File $log | Out-Null
$start=(Get-Date).ToString('o')
Push-Location $WorkingDirectory
try { & pwsh -NoProfile -Command $Command 2>&1 | Tee-Object -FilePath $log; $code=$LASTEXITCODE } finally {Pop-Location}
@{name=$Name;command=$Command;cwd=$WorkingDirectory;start=$start;end=(Get-Date).ToString('o');exit_code=$code;tail=@(Get-Content $log -Tail 35)} | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 (Join-Path $dest ($Name+'.json'))
Write-Output "COMMAND_EXIT=$code"
exit $code

