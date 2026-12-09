# Windows x86_64 Python-contract Rust dump

```text
py-contract [auto]: n=0x14ea93cd3db8ee1e time=0xf076bcb342595537 frames=500
py-contract [auto] mosqito_tail: n=0x6b9dfe6cb1b8dc0a time=0xf076bcb342595537
py-contract [auto] sharpness: st=0x53172cb2126f1a2a tv=0xd0585e0a285103ce tv_tail=0x33e0cf164b92acb9
py-contract [scalar]: n=0x3e22d9cd9f4bf78e time=0xf076bcb342595537 frames=500
py-contract [scalar] mosqito_tail: n=0x8347e1379f1f3f43 time=0xf076bcb342595537
py-contract [scalar] sharpness: st=0x53172cb2126f1a2a tv=0x5c00d75cdb6bb1a3 tv_tail=0x0ffa7f6d2b91537b
```

All six lines match the implementation report. Auto N/S match the unchanged win32/x86_64 Python dictionaries. Scalar values are observations only: the repository has no Windows scalar Python-contract frozen dictionary. Both time hashes are 0xf076bcb342595537 and frames are 500. Python itself was not run.
