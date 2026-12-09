# V7 riscv64 diagnostic comparison

All four all-targets commands exit 101 as preregistered. Both snapshots pass --lib in both feature configurations. Complete compiler error/warning objects (including child diagnostics, spans, source text, line numbers and rendered messages) are compared after replacing only the snapshot root path.

- default: baseline 14, candidate 14, full equality True.
  - soneflow: field `frames` is never read: 1
  - fp_environment: cannot find module or crate `fpenv` in this scope: 13

- internals: baseline 14, candidate 14, full equality True.
  - soneflow: field `frames` is never read: 1
  - fp_environment: cannot find module or crate `fpenv` in this scope: 13
