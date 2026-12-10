$root='<WORK_DIR>'
$runner=Join-Path $root 'tmp\run-command.ps1'
$repo=Join-Path $root 'repo'
$prefix='$env:CARGO_TARGET_DIR="<WORK_DIR>\target-check-new"; '
& $runner -Name 010-hash-gate -WorkingDirectory $repo -Command ($prefix+'$env:REQUIRE_AVX2="1"; $env:HASH_GATE_DUMP_ONLY="0"; cargo test -p soneflow --features internals --release --test hash_gate -- --nocapture; exit $LASTEXITCODE')
& $runner -Name 011-lib-new-default -WorkingDirectory $repo -Command ($prefix+'cargo test -p soneflow --lib -- --list; exit $LASTEXITCODE')
& $runner -Name 012-lib-new-internals -WorkingDirectory $repo -Command ($prefix+'cargo test -p soneflow --lib --features internals -- --list; exit $LASTEXITCODE')
& $runner -Name 013-lib-old-default -WorkingDirectory (Join-Path $root 'perf-old') -Command ('$env:CARGO_TARGET_DIR="<WORK_DIR>\target-check-old"; cargo test -p soneflow --lib -- --list; exit $LASTEXITCODE')
& $runner -Name 014-lib-old-internals -WorkingDirectory (Join-Path $root 'perf-old') -Command ('$env:CARGO_TARGET_DIR="<WORK_DIR>\target-check-old"; cargo test -p soneflow --lib --features internals -- --list; exit $LASTEXITCODE')
& $runner -Name 015-doc -WorkingDirectory $repo -Command ($prefix+'cargo doc --no-deps -p soneflow; exit $LASTEXITCODE')
& $runner -Name 016-public-api -WorkingDirectory $repo -Command 'python tools/public_api.py --check --doc-dir <WORK_DIR>\target-check-new\doc\soneflow; exit $LASTEXITCODE'
& $runner -Name 017-fnmetrics-check -WorkingDirectory $repo -Command 'python tools/fnmetrics.py --check; exit $LASTEXITCODE'
& $runner -Name 018-ci-test-lists -WorkingDirectory $repo -Command 'python tools/ci_test_lists.py --check; exit $LASTEXITCODE'
& $runner -Name 019-fnmetrics-out -WorkingDirectory $repo -Command 'python tools/fnmetrics.py --out <WORK_DIR>\tmp\fnmetrics.json; exit $LASTEXITCODE'
$i=20
foreach($target in @('','aarch64-unknown-linux-gnu','aarch64-apple-darwin')){
 foreach($feature in @('','--features internals')){
  $targetArg=if($target){' --target '+$target}else{''}
  & $runner -Name (('{0:d3}' -f $i)+'-clippy') -WorkingDirectory $repo -Command ($prefix+'cargo clippy -p soneflow --all-targets '+$feature+$targetArg+' -- -D warnings; exit $LASTEXITCODE')
  $i++
 }
}
