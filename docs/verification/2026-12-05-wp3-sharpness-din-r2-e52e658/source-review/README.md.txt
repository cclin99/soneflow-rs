README.md:234: ## Sharpness (DIN 45692)
README.md:235: 
README.md:236: soneflow computes sharpness from its ISO 532-1 specific loudness with the DIN 45692 weighting: a DIN 45692 sharpness implementation consistent with MoSQITo 1.2.1.
README.md:237: 
README.md:238: - **Unit and weights.** Sharpness is in acum. The weighting is that of DIN 45692 (raised above 15.8 Bark). The 240 weights, one per specific-loudness value at 0.1, 0.2, …, 24 Bark, are a compile-time constant table generated and checked by `tools/gen_sharpness_weights.py`, so they are the same bits on every platform.
README.md:239: - **Low loudness.** A point whose total loudness `N` is below 0.1 sone has `S = 0`, in the stationary and the time-varying case alike. MoSQITo differs here: its stationary sharpness follows the formula for `0 < N < 0.1` and gives `NaN` for `N = 0`. soneflow always gives 0, and its output is always finite.
README.md:240: - **Onset peaks.** In the time-varying case the denominator is the temporally weighted total loudness `n`, while the specific loudness in the numerator is not weighted over time (as in MoSQITo). In the first frames after a sound starts, `S` therefore peaks well above its steady value. This is a property of the model, not an error.
README.md:241: - **No `skip`.** MoSQITo's `skip` argument is not provided. To drop the start, slice the returned arrays.
README.md:242: - **Batch.**
README.md:243:   - Rust: `sharpness_din_st` and `sharpness_din_tv` (nonlinear decay from zero state, `NlInit::Zero`), and `.sharpness_din()` on a `LoudnessStationary` or `LoudnessTimeVarying` result. For `NlInit::MosqitoTail` use `ZwtvProcessor::new().process_with(…)?.sharpness_din()`.
README.md:244:   - C: `snf_sharpness_din_st`, `snf_sharpness_din_tv`.
README.md:245:   - Python: `sharpness_din_st`, `sharpness_din_tv` (with `nl_init`), `sharpness_din_from_loudness`.
README.md:246:   - Errors: computing sharpness from a loudness result reports invalid input (wrong shape, a negative or non-finite value, a result that is not finite) as `SharpnessInputError` (Python `ValueError`). From a signal, the errors are those of the loudness functions.
README.md:247: - **Stream.**
README.md:248:   - Rust: `push_with_sharpness_din` and `flush_with_sharpness_din`; C: `snf_stream_push_with_sharpness_din_v1` and `snf_stream_flush_with_sharpness_din_v1`; Python: the methods of the same names, which return six arrays.
README.md:249:   - Each frame written gets one `S`. The frames and quality records written are the same as those of `push_with_quality`.
README.md:250:   - From the first frame to the tail written by `flush`, the values are bit for bit those of batch time-varying sharpness (`NlInit::Zero`) on the same signal.
README.md:251:   - A frame with the fault-fallback quality bit (`FAULT_FALLBACK`; C `SNF_QUALITY_FAULT_FALLBACK`, Python `QUALITY_FAULT_FALLBACK`) has `S = 0`, as its `n` is 0; read the quality record to tell it apart from a quiet frame.
README.md:252:   - Calls may be mixed with the other push methods. Calls that do not ask for sharpness compute nothing extra.
README.md:253: - **Platforms.** On targets other than x86-64 and aarch64, streaming sharpness returns `UnsupportedEnvironment`, as `push_with_quality` does.
README.md:254: 