# Receipt instruction correction

The receiving agent checked Cargo.toml and identified that the user-only golden/stream_golden targets require the internals feature. The commands in both reports and ASTRA-DONE-r2.md now separate annexb/annexb_validator from the golden group with --features internals. The temporary report generator was updated; it is not part of delivery.

This corrects delivery instructions only, not a product finding. No prohibited test or material was executed/read. No product matrix was rerun. Product verdict and findings remain unchanged. R1, inputs and tested source were not modified.
