$ErrorActionPreference = 'Stop'
$taskRoot = $env:WP3_ACCEPTANCE_ROOT
$outPath = Join-Path $taskRoot 'tmp\evidence\performance\x86'
New-Item -ItemType Directory -Path $outPath -Force | Out-Null
$start = Get-Date
$first = @{}
Get-Process | ForEach-Object { if ($null -ne $_.CPU) { $first[$_.Id] = $_.CPU } }
Start-Sleep -Seconds 1
$end = Get-Date
$elapsed = ($end - $start).TotalSeconds
$procs = @(Get-Process)
$sample = @($procs | ForEach-Object { if ($first.ContainsKey($_.Id) -and $null -ne $_.CPU) { [PSCustomObject]@{Id=$_.Id;Name=$_.ProcessName;CPU_seconds_total=$_.CPU;CPU_seconds_delta=($_.CPU-$first[$_.Id]);Percent_one_core=100*($_.CPU-$first[$_.Id])/$elapsed} } } | Sort-Object CPU_seconds_delta -Descending | Select-Object -First 20)
$cumulative = @($procs | Sort-Object CPU -Descending | Select-Object -First 20 Id,ProcessName,CPU)
$builds = @(Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(cargo|rustc|rustdoc|link|cl|msbuild|ninja|cmake|loudness.*)\.exe$' } | Select-Object ProcessId,ParentProcessId,Name,CommandLine)
$agents = @($procs | Where-Object { $_.ProcessName -match 'codex|claude|python|node' } | Select-Object Id,ProcessName,CPU)
$cpu = Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed
$vars = @{}
foreach ($key in @('RUSTFLAGS','CARGO_ENCODED_RUSTFLAGS','RUSTC_WRAPPER','RUSTUP_TOOLCHAIN','CARGO_BUILD_TARGET','CARGO_PROFILE_RELEASE_CODEGEN_UNITS','CARGO_PROFILE_BENCH_CODEGEN_UNITS','CARGO_PROFILE_BENCH_LTO','RAYON_NUM_THREADS')) { $vars[$key]=[Environment]::GetEnvironmentVariable($key) }
[PSCustomObject]@{start=$start.ToString('o');end=$end.ToString('o');sample_seconds=$elapsed;cpu=$cpu;top20_current=$sample;top20_cumulative=$cumulative;build_processes=$builds;possible_agent_helpers=$agents;inherited_environment=$vars;note='Parent agent explicitly stopped local work; process names alone do not prove whether unrelated user/editor helpers are active. No user process was terminated.'} | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath (Join-Path $outPath 'preflight.json') -Encoding utf8
Write-Output ('Preflight build/bench processes: '+$builds.Count)
$sample | Format-Table -AutoSize
