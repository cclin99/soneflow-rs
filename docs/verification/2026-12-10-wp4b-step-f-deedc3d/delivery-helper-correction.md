# Delivery helper correction

The first invocations of `python tmp/warnings.py` and `python tmp/redact_deliver.py` exited 1 before doing any work: the helper name warnings.py shadowed the Python standard-library warnings module, producing `ImportError: cannot import name 'Path' from partially initialized module 'pathlib'`.
The helper was renamed to tmp/audit_warnings.py and rerun. This was an acceptance-harness naming error, not a product or gate failure; no tested file was changed.
