# Semantic sources and corrected evidence boundary

Official sources read this round: [Cargo configuration](https://doc.rust-lang.org/cargo/reference/config.html) and [Cargo test working directory](https://doc.rust-lang.org/cargo/commands/cargo-test.html#working-directory-of-tests). Configuration overrides can select a runner, but unit/integration test execution uses the package root as working directory. The original reasoning considered the former and missed the latter. The direct repository-root Python demonstration cannot validate the collected relative-path CI mutation.

Observed: the checker accepts the third mutation; the isolated Python statement executed at the archived repository root; its named unittest module then ran zero cases successfully; the checker still passed; the file was restored. No Cargo command or mutated CI was executed. The existing tools job host/Python metadata and successful baseline library job do not resolve the relative-path issue. A possible path failure would make CI red and would be outside scope.

No corrected GITHUB_WORKSPACE mutation was written or run. R4-B1 is withdrawn; R4-U1 is an unresolved acceptance item. See retraction.md and the bilingual final reports. This is a limited result, not a demonstrated silent bypass.
