# Mutation subprocess commands

cwd for every command: `<WORK_DIR>/mut2`. Each phase below records its natural status, exact argv and captured output tail. All build/test commands are restricted to the five allowed targets.

## Unmutated baseline

Summary: Success

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 0.1543748 s

```text
       Fresh ciborium v0.2.2
       Fresh criterion v0.5.1
       Fresh soneflow v0.4.0 (<WORK_DIR>\mut2\soneflow)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.11s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `"Success"`; duration: 103.9844212 s

```text

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.45s

     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 28.21s


*** result: Success
```

## soneflow/src/sharpness/mod.rs:50:9: replace LoudnessStationary::sharpness_din -> Result<f64, SharpnessInputError> with Ok(0.0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9983592 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.96s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 137.7268627 s

```text

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.99s

error: 3 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:50:9: replace LoudnessStationary::sharpness_din -> Result<f64, SharpnessInputError> with Ok(1.0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9831675 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.92s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 128.3783246 s

```text
     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 28.03s

error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:51:29: replace != with == in LoudnessStationary::sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9815945 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.92s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 127.5631313 s

```text

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.62s

error: 3 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:105:9: replace LoudnessTimeVarying::sharpness_din -> Result<Vec<f64>, SharpnessInputError> with Ok(vec![])

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 2.6385184 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.60s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 100.800076 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.03s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:105:9: replace LoudnessTimeVarying::sharpness_din -> Result<Vec<f64>, SharpnessInputError> with Ok(vec![0.0])

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8264443 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.80s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 99.8596984 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.07s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:105:9: replace LoudnessTimeVarying::sharpness_din -> Result<Vec<f64>, SharpnessInputError> with Ok(vec![1.0])

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9442285 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.91s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 101.7376834 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.04s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:105:9: replace LoudnessTimeVarying::sharpness_din -> Result<Vec<f64>, SharpnessInputError> with Ok(vec![-1.0])

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9477917 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.89s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 99.330293 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.06s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:107:39: replace != with == in LoudnessTimeVarying::sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 2.4867461 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.43s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 98.9280108 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:114:70: replace + with - in LoudnessTimeVarying::sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8314053000000001 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.78s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 97.0920943 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:114:70: replace + with * in LoudnessTimeVarying::sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7805422 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.74s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 96.0290415 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:114:61: replace * with + in LoudnessTimeVarying::sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8789259 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.84s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 98.6690122 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.04s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:114:61: replace * with / in LoudnessTimeVarying::sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7796959 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.71s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 101.1191217 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.04s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:155:5: replace sharpness_din_st -> Result<f64, SoneflowError> with Ok(0.0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8793938 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.85s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 126.2551627 s

```text
     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.60s

error: 2 targets failed:
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:155:5: replace sharpness_din_st -> Result<f64, SoneflowError> with Ok(1.0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8820307 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.85s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 123.7833031 s

```text
     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.51s

error: 2 targets failed:
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:155:5: replace sharpness_din_st -> Result<f64, SoneflowError> with Ok(-1.0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7778059000000002 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.71s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 125.8886094 s

```text
     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.50s

error: 2 targets failed:
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:199:5: replace sharpness_din_tv -> Result<Vec<f64>, SoneflowError> with Ok(vec![])

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8791959999999999 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.84s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 126.8510099 s

```text
     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.83s

error: 2 targets failed:
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:199:5: replace sharpness_din_tv -> Result<Vec<f64>, SoneflowError> with Ok(vec![0.0])

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7768405999999999 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.71s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 126.8351341 s

```text
     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.94s

error: 2 targets failed:
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:199:5: replace sharpness_din_tv -> Result<Vec<f64>, SoneflowError> with Ok(vec![1.0])

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 2.1179508 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.03s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 125.0177619 s

```text
     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.92s

error: 2 targets failed:
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:199:5: replace sharpness_din_tv -> Result<Vec<f64>, SoneflowError> with Ok(vec![-1.0])

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 2.0326051 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.00s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 126.4597533 s

```text
     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.91s

error: 2 targets failed:
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:212:5: replace validate_frame -> Result<(), SharpnessInputError> with Ok(())

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9867502 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.96s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 125.9791171 s

```text

     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.58s

error: 1 target failed:
    `-p soneflow --lib`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:217:5: replace check_value -> Result<(), SharpnessInputError> with Ok(())

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 2.0864273 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 3 warnings (3 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.03s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 127.54653 s

```text

     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 28.00s

error: 1 target failed:
    `-p soneflow --lib`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:217:8: delete ! in check_value

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9874078 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.94s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 99.3082049 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.06s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:219:21: replace < with == in check_value

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7858057 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.73s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 98.4876902 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:219:21: replace < with > in check_value

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 2.0030516 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.93s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 97.1741228 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.07s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:219:21: replace < with <= in check_value

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9791284 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.93s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 96.1783148 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:233:5: replace frame_sharpness -> Result<f64, SharpnessInputError> with Ok(0.0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 2.0774612 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.00s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 98.9585276 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:233:5: replace frame_sharpness -> Result<f64, SharpnessInputError> with Ok(1.0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8263558 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.75s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 100.9694572 s

```text
failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.06s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 3 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:233:5: replace frame_sharpness -> Result<f64, SharpnessInputError> with Ok(-1.0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8774372000000001 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.80s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 97.4436364 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/sharpness/mod.rs:255:5: replace numeric_fault -> SoneflowError with Default::default()

Summary: Unviable

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `{"Failure": 101}`; duration: 0.9145227 s

```text
error: could not compile `soneflow` (lib) due to 1 previous error; 1 warning emitted

Caused by:
  process didn't exit successfully: `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name soneflow --edition=2021 soneflow\src\lib.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --crate-type lib --emit=dep-info,metadata,link -C embed-bitcode=no -C debuginfo=2 --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=2666eb2dcd74a31f -C extra-filename=-e8dc770d634661cf --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rmeta --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rmeta` (exit code: 1)
warning: build failed, waiting for other jobs to finish...
warning: `soneflow` (lib test) generated 1 warning (1 duplicate)
error: could not compile `soneflow` (lib test) due to 1 previous error; 1 warning emitted

Caused by:
  process didn't exit successfully: `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name soneflow --edition=2021 soneflow\src\lib.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=d95e0303d8b12cae -C extra-filename=-0c80a55abd1dd77c --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib` (exit code: 1)

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:27:5: replace sharpness_din -> Option<f64> with None

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 2.3626182 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 3 warnings (3 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.28s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 71.3294474 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:27:5: replace sharpness_din -> Option<f64> with Some(0.0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 2.0467019 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 3 warnings (3 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.99s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 77.1937761 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 3.26s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:27:5: replace sharpness_din -> Option<f64> with Some(1.0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8802161 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 3 warnings (3 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.84s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 79.0791299 s

```text
failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 3.26s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 3 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:27:5: replace sharpness_din -> Option<f64> with Some(-1.0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8238644000000002 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 3 warnings (3 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.78s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 75.6236548 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 3.34s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:27:10: replace < with == in sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 2.1859685 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.14s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 96.7989059 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:27:10: replace < with > in sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8759538999999998 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.84s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 72.343306 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:27:10: replace < with <= in sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7240776 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.67s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 126.1445364 s

```text

     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.50s

error: 1 target failed:
    `-p soneflow --lib`

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:32:13: replace += with -= in sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7286664 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.68s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 74.9990407 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 3.25s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:32:13: replace += with *= in sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7789651 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.71s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 74.4956854 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 3.35s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:32:18: replace * with + in sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8306388 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.77s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 128.1174173 s

```text
     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.61s

error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:32:18: replace * with / in sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9806606 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.95s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 71.9428828 s

```text
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 4 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`
    `-p soneflow --test sharpness`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:34:24: replace / with % in sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9298908 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.88s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 127.7855192 s

```text
     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 28.02s

error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`

*** result: Failure(101)
```

## soneflow/src/core/sharpness.rs:34:24: replace / with * in sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8805589 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.82s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 127.1490152 s

```text
     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.83s

error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test hash_gate`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:346:9: replace ZwtvStream::push_with_sharpness_din -> Result<usize, StreamUsageError> with Ok(0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 2.0286242 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.97s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 83.2314953 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.09s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:346:9: replace ZwtvStream::push_with_sharpness_din -> Result<usize, StreamUsageError> with Ok(1)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7753415000000001 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 4 warnings (4 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.70s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 112.4825605 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.11s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:353:22: replace < with == in ZwtvStream::push_with_sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9840902 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.92s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 74.5205242 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:353:22: replace < with > in ZwtvStream::push_with_sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7282832 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.68s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 103.3920987 s

```text

     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 28.03s

error: 1 target failed:
    `-p soneflow --lib`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:353:22: replace < with <= in ZwtvStream::push_with_sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7762784 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.73s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 71.171611 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.06s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:356:26: replace < with == in ZwtvStream::push_with_sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9837399 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.91s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 74.0083838 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.06s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:356:26: replace < with > in ZwtvStream::push_with_sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7303043 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.68s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 102.3169931 s

```text

     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.57s

error: 1 target failed:
    `-p soneflow --lib`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:356:26: replace < with <= in ZwtvStream::push_with_sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7793742 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.72s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 73.0383982 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:359:28: replace < with == in ZwtvStream::push_with_sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8283631 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.78s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 74.2402081 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.06s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:359:28: replace < with > in ZwtvStream::push_with_sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8268049 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.78s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 101.912386 s

```text

     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 28.21s

error: 1 target failed:
    `-p soneflow --lib`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:359:28: replace < with <= in ZwtvStream::push_with_sharpness_din

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8813941 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.85s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 74.2224441 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.06s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:544:9: replace ZwtvStream::flush_with_sharpness_din -> Result<usize, StreamUsageError> with Ok(0)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7794101 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 3 warnings (3 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.71s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 75.5834685 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 3.66s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/mod.rs:544:9: replace ZwtvStream::flush_with_sharpness_din -> Result<usize, StreamUsageError> with Ok(1)

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7793691 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 3 warnings (3 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.71s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 73.5845582 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.09s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/emitter.rs:401:9: replace FrameEmitter::wants_spec -> bool with true

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8793438 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 1 warning (1 duplicate)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.83s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 137.0566715 s

```text

     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 27.83s

error: 1 target failed:
    `-p soneflow --lib`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/emitter.rs:401:9: replace FrameEmitter::wants_spec -> bool with false

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.7274422999999999 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 1 warning (1 duplicate)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.68s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 86.1512431 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.05s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/emitter.rs:401:19: replace && with || in FrameEmitter::wants_spec

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.8812651 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name stream_sharpness --edition=2021 soneflow\tests\stream_sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=631da6023dadd6e3 -C extra-filename=-855e2365ae6aec89 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.84s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 127.367299 s

```text

     Running `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

running 1 test
test stream_sharpness_equals_batch_sharpness_bitwise ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 28.34s

error: 1 target failed:
    `-p soneflow --lib`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/emitter.rs:440:9: replace FrameEmitter::frame_sharpness -> f64 with 0.0

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.9819075000000002 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name hash_gate --edition=2021 soneflow\tests\hash_gate.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=afd8fb2357bb3ed2 -C extra-filename=-2a78f8ec70292999 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 2 warnings (2 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.92s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 135.8695456 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.07s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```

## soneflow/src/zwtv/stream/emitter.rs:440:9: replace FrameEmitter::frame_sharpness -> f64 with 1.0

Summary: CaughtMutant

### Build

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--no-run", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline"]
```

Status: `"Success"`; duration: 1.783555 s

```text
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name api_errors --edition=2021 soneflow\tests\api_errors.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=74a26baa736e001b -C extra-filename=-487794814ab24eec --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
     Running `<USER_HOME>\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe --crate-name sharpness --edition=2021 soneflow\tests\sharpness.rs --error-format=json --json=diagnostic-rendered-ansi,artifacts,future-incompat --emit=dep-info,link -C embed-bitcode=no -C debuginfo=2 --test --check-cfg cfg(docsrs,test) --check-cfg "cfg(feature, values(\"internals\"))" -C metadata=36167de5c0838a1b -C extra-filename=-91e298e1bfd14435 --out-dir <WORK_DIR>\mut2-target\debug\deps -C incremental=<WORK_DIR>\mut2-target\debug\incremental -L dependency=<WORK_DIR>\mut2-target\debug\deps --extern criterion=<WORK_DIR>\mut2-target\debug\deps\libcriterion-8f31e912f0d22224.rlib --extern hound=<WORK_DIR>\mut2-target\debug\deps\libhound-e0454054ad1b5f3c.rlib --extern rayon=<WORK_DIR>\mut2-target\debug\deps\librayon-f0c94f314bcbb1cf.rlib --extern soneflow=<WORK_DIR>\mut2-target\debug\deps\libsoneflow-e8dc770d634661cf.rlib --extern thiserror=<WORK_DIR>\mut2-target\debug\deps\libthiserror-82e30c696a96c518.rlib`
warning: `soneflow` (lib test) generated 2 warnings (2 duplicates)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.73s
  Executable `<WORK_DIR>\mut2-target\debug\deps\soneflow-0c80a55abd1dd77c.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\api_errors-487794814ab24eec.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\hash_gate-2a78f8ec70292999.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\sharpness-91e298e1bfd14435.exe`
  Executable `<WORK_DIR>\mut2-target\debug\deps\stream_sharpness-855e2365ae6aec89.exe`

*** result: Success

```

### Test

```json
["<USER_HOME>\\.rustup\\toolchains\\stable-x86_64-pc-windows-msvc\\bin\\cargo.exe", "test", "--verbose", "--package=soneflow@0.4.0", "--lib", "--test=sharpness", "--test=stream_sharpness", "--test=hash_gate", "--test=api_errors", "--offline", "--no-fail-fast"]
```

Status: `{"Failure": 101}`; duration: 76.0626132 s

```text

failures:
    stream_sharpness_equals_batch_sharpness_bitwise

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.06s

error: test failed, to rerun pass `-p soneflow --test stream_sharpness`
error: 2 targets failed:
    `-p soneflow --lib`
    `-p soneflow --test stream_sharpness`

*** result: Failure(101)
```
