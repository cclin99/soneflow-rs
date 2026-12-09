"""T12 (WP3 stage C): DIN 45692 sharpness through the Python bindings.

Synthetic signals only (contract_signal, sines generated here, zeros); no
files are read and mosqito is not imported. The bindings only forward to the
Rust API, so the values are compared bitwise.
"""
import os
import platform
import sys

import numpy as np
import pytest

from soneflow_testkit import contract_signal, fnv1a_f64  # noqa: E402

import soneflow  # noqa: E402

FS = 48000.0

# Frozen from the Rust dump, never invented:
#   cd soneflow && cargo test --test py_contract_dump -- --ignored --nocapture
# prints "py-contract [auto] sharpness: st=... tv=... tv_tail=...". Keyed like
# N_HASHES in test_smoke.py; a missing key, or HASH_GATE_DUMP_ONLY=1, only
# prints the values. Linux values come from the CI dump on each runner; the
# Windows value from the local machine that froze the Windows N hashes (CI's
# windows-latest runs dump-only, as for N_HASHES).
S_HASHES = {
    # (platform, arch): (ST_HASH, TV_HASH, TV_TAIL_HASH)
    # x86_64: AVX2 runtime dispatch
    ("linux", "x86_64"): (0x53172CB2126F1A2A, 0x0F4F4B11B38C76CC, 0xBAFEA9A5FE24CA9B),
    ("win32", "x86_64"): (0x53172CB2126F1A2A, 0xD0585E0A285103CE, 0x33E0CF164B92ACB9),
    # aarch64: NEON runtime dispatch, frozen from CI run 48286704905 (7fc9834);
    # the scalar values frozen before NEON moved to
    # soneflow/tests/py_contract_dump.rs
    ("linux", "aarch64"): (0x53172CB2126F1A2A, 0x0F4F4B11B38C76CC, 0xBAFEA9A5FE24CA9B),
}


def machine_arch():
    """The architecture under one name per CPU family (AMD64 on Windows,
    arm64 on macOS); a copy of test_smoke.machine_arch, so that importing
    this file does not collect test_smoke."""
    machine = platform.machine().lower()
    return {"amd64": "x86_64", "x64": "x86_64", "arm64": "aarch64"}.get(machine, machine)


def sine(freq, n):
    """A 60 dB SPL sine: peak 2e-5 * 10^(60/20) * sqrt(2) Pa."""
    amplitude = 2e-5 * 10 ** (60 / 20) * np.sqrt(2.0)
    return amplitude * np.sin(2.0 * np.pi * freq * np.arange(n) / FS)


def run_sharpness_stream(sig, lengths):
    """push_with_sharpness_din over chunks of the given lengths, then flush;
    returns the six arrays concatenated."""
    stream = soneflow.ZwtvStream()
    parts = []
    start = 0
    for length in lengths:
        parts.append(stream.push_with_sharpness_din(sig[start : start + length]))
        start += length
    assert start == len(sig)
    parts.append(stream.flush_with_sharpness_din())
    return tuple(np.concatenate([p[k] for p in parts]) for k in range(6))


def run_quality_stream(sig, lengths):
    stream = soneflow.ZwtvStream()
    parts = []
    start = 0
    for length in lengths:
        parts.append(stream.push_with_quality(sig[start : start + length]))
        start += length
    parts.append(stream.flush_with_quality())
    return tuple(np.concatenate([p[k] for p in parts]) for k in range(5))


def fixed_lengths(total, chunk):
    return [min(chunk, total - start) for start in range(0, total, chunk)]


def random_lengths(total, seed=20261204):
    rng = np.random.default_rng(seed)
    lengths = [0]
    while sum(lengths) < total:
        lengths.append(int(rng.integers(0, 1500)))
        if len(lengths) == 4:
            lengths.append(0)
    lengths[-1] -= sum(lengths) - total
    return lengths


# ---- shapes and types ----------------------------------------------------


def test_st_returns_float():
    s = soneflow.sharpness_din_st(contract_signal(), FS)
    assert type(s) is float
    assert s > 0.0


def test_tv_returns_two_float64_arrays_on_the_loudness_time_axis():
    s, time = soneflow.sharpness_din_tv(contract_signal(), FS)
    _n, _spec, _bark, loudness_time = soneflow.loudness_zwtv(contract_signal(), FS)
    assert s.dtype == np.float64 and time.dtype == np.float64
    assert s.ndim == 1 and time.ndim == 1
    assert s.shape == time.shape == (500,)
    assert time.tobytes() == loudness_time.tobytes()


def test_stream_methods_return_six_arrays_like_push_with_quality():
    sig = contract_signal()[:4800]
    sharp = soneflow.ZwtvStream()
    checked = soneflow.ZwtvStream()
    for got, want in (
        (sharp.push_with_sharpness_din(sig), checked.push_with_quality(sig)),
        (sharp.flush_with_sharpness_din(), checked.flush_with_quality()),
    ):
        assert len(got) == 6 and len(want) == 5
        for actual, expected in zip(got[:5], want):
            assert actual.dtype == expected.dtype
        assert got[5].dtype == np.float64
        assert got[5].ndim == 1
        assert len(got[5]) == len(got[0])


def test_repeated_flush_with_sharpness_returns_six_empty_arrays():
    stream = soneflow.ZwtvStream()
    stream.push_with_sharpness_din(contract_signal()[:4800])
    stream.flush_with_sharpness_din()
    again = stream.flush_with_sharpness_din()
    assert len(again) == 6
    assert all(len(a) == 0 for a in again)


# ---- from a loudness result ----------------------------------------------


def test_st_matches_from_loudness_bitwise():
    sig = contract_signal()
    s = soneflow.sharpness_din_st(sig, FS)
    n, spec, _bark = soneflow.loudness_zwst(sig, FS)
    from_loudness = soneflow.sharpness_din_from_loudness(n, spec)
    assert type(from_loudness) is float
    assert s.hex() == from_loudness.hex()


@pytest.mark.parametrize("nl_init", ["zero", "mosqito_tail"])
def test_tv_matches_from_loudness_bitwise(nl_init):
    sig = contract_signal()
    s, _time = soneflow.sharpness_din_tv(sig, FS, nl_init=nl_init)
    n, spec, _bark, _t = soneflow.loudness_zwtv(sig, FS, nl_init=nl_init)
    from_loudness = soneflow.sharpness_din_from_loudness(n, spec)
    assert from_loudness.dtype == np.float64
    assert from_loudness.tobytes() == s.tobytes()


def test_scalar_n_accepts_python_and_numpy_numbers():
    _n, spec, _bark = soneflow.loudness_zwst(contract_signal(), FS)
    results = [
        soneflow.sharpness_din_from_loudness(value, spec)
        for value in (1.0, 1, np.float64(1.0), np.float32(1.0))
    ]
    assert all(type(r) is float for r in results)
    assert len({r.hex() for r in results}) == 1
    assert results[0] > 0.0


def test_empty_frames_give_an_empty_array():
    s = soneflow.sharpness_din_from_loudness(np.zeros(0), np.zeros((240, 0)))
    assert s.dtype == np.float64
    assert s.shape == (0,)


# ---- exceptions ----------------------------------------------------------


def _spec(frames=None):
    rng = np.random.default_rng(7)
    shape = (240,) if frames is None else (240, frames)
    return rng.uniform(0.0, 0.1, size=shape)


@pytest.mark.parametrize(
    "n, n_specific",
    [
        pytest.param(1.0, _spec().astype(np.float32), id="n_specific float32"),
        pytest.param(1.0, _spec()[:239].astype(np.float32), id="float32 before shape"),
        pytest.param(np.ones(3), np.asfortranarray(_spec(3)), id="n_specific Fortran order"),
        pytest.param(np.ones(3), _spec(6)[:, ::2], id="n_specific strided"),
        pytest.param(1.0, list(_spec()), id="n_specific list"),
        pytest.param(np.ones(3, dtype=np.float32), _spec(3), id="n float32 array"),
        pytest.param("1.0", _spec(), id="n str"),
        pytest.param(None, _spec(), id="n None"),
    ],
)
def test_from_loudness_type_errors(n, n_specific):
    with pytest.raises(TypeError):
        soneflow.sharpness_din_from_loudness(n, n_specific)


@pytest.mark.parametrize(
    "n, n_specific",
    [
        pytest.param(1.0, _spec(3), id="scalar n with (240, 3)"),
        pytest.param(np.ones(3), _spec(4), id="3 frames with (240, 4)"),
        pytest.param(1.0, _spec()[:239].copy(), id="n_specific (239,)"),
        pytest.param(np.array(1.0), _spec(), id="n 0-d ndarray"),
    ],
)
def test_from_loudness_shape_errors(n, n_specific):
    with pytest.raises(ValueError):
        soneflow.sharpness_din_from_loudness(n, n_specific)


def test_from_loudness_value_errors():
    spec = _spec()
    negative = spec.copy()
    negative[17] = -1.0
    with pytest.raises(ValueError, match="negative value in frame 0 at Some\\(17\\)"):
        soneflow.sharpness_din_from_loudness(1.0, negative)
    with pytest.raises(ValueError, match="non-finite value in frame 0 at None"):
        soneflow.sharpness_din_from_loudness(float("nan"), spec)
    with pytest.raises(ValueError, match="not finite"):
        soneflow.sharpness_din_from_loudness(0.1, np.full(240, 1e306))


@pytest.mark.parametrize("which", ["st", "tv"])
def test_signal_errors(which):
    call = soneflow.sharpness_din_st if which == "st" else soneflow.sharpness_din_tv
    sig = contract_signal()
    with pytest.raises(ValueError, match="48000"):
        call(sig, 44100.0)
    with pytest.raises(ValueError, match="too short"):
        call(sig[:100].copy(), FS)
    with_inf = sig.copy()
    with_inf[1000] = np.inf
    with pytest.raises(ValueError, match="non-finite sample"):
        call(with_inf, FS)
    with pytest.raises(ValueError, match="field_type"):
        call(sig, FS, "FREE")


def test_tv_rejects_unknown_nl_init():
    with pytest.raises(ValueError, match="nl_init"):
        soneflow.sharpness_din_tv(contract_signal(), FS, nl_init="last_frame")


def test_st_numeric_fault_is_runtime_error():
    with pytest.raises(RuntimeError):
        soneflow.sharpness_din_st(np.full(48_000, np.finfo(np.float64).max), FS)


# ---- stream --------------------------------------------------------------


@pytest.mark.parametrize("chunking", ["480", "97", "random"])
def test_stream_matches_batch_and_push_with_quality(chunking):
    sig = contract_signal()
    if chunking == "random":
        lengths = random_lengths(len(sig))
        assert 0 in lengths
    else:
        lengths = fixed_lengths(len(sig), int(chunking))
    got = run_sharpness_stream(sig, lengths)
    s_batch, _time = soneflow.sharpness_din_tv(sig, FS)
    assert got[5].tobytes() == s_batch.tobytes()
    want = run_quality_stream(sig, lengths)
    for actual, expected in zip(got[:5], want):
        assert actual.dtype == expected.dtype
        assert actual.tobytes() == expected.tobytes()


def test_flush_with_sharpness_rejects_every_push():
    stream = soneflow.ZwtvStream()
    stream.push_with_sharpness_din(contract_signal()[:4800])
    stream.flush_with_sharpness_din()
    chunk = contract_signal()[:480]
    with pytest.raises(RuntimeError):
        stream.push(chunk)
    with pytest.raises(RuntimeError):
        stream.push_with_quality(chunk)
    with pytest.raises(RuntimeError):
        stream.push_with_sharpness_din(chunk)


@pytest.mark.parametrize("flush", ["flush", "flush_with_quality"])
def test_legacy_flushes_reject_push_with_sharpness(flush):
    stream = soneflow.ZwtvStream()
    stream.push(contract_signal()[:4800])
    getattr(stream, flush)()
    with pytest.raises(RuntimeError):
        stream.push_with_sharpness_din(contract_signal()[:480])


def test_reset_restores_a_fresh_stream_bitwise():
    sig = contract_signal()[:9600]
    lengths = fixed_lengths(len(sig), 480)
    stream = soneflow.ZwtvStream()
    stream.push_with_sharpness_din(sig[:4800])
    stream.flush_with_sharpness_din()
    stream.reset()
    parts = [stream.push_with_sharpness_din(sig[i : i + 480]) for i in range(0, len(sig), 480)]
    parts.append(stream.flush_with_sharpness_din())
    got = tuple(np.concatenate([p[k] for p in parts]) for k in range(6))
    want = run_sharpness_stream(sig, lengths)
    for k in (0, 1, 2, 3, 5):
        assert got[k].tobytes() == want[k].tobytes()
    # reset() starts a new session; every other quality field is unchanged.
    for name in want[4].dtype.names:
        if name != "session_id":
            assert got[4][name].tobytes() == want[4][name].tobytes(), name


def test_interleaved_push_and_push_with_sharpness():
    sig = contract_signal()
    mixed = soneflow.ZwtvStream()
    sharp = soneflow.ZwtvStream()
    compared = 0
    for index, start in enumerate(range(0, len(sig), 480)):
        chunk = sig[start : start + 480]
        want = sharp.push_with_sharpness_din(chunk)
        if index % 2:
            mixed.push(chunk)
            continue
        got = mixed.push_with_sharpness_din(chunk)
        assert got[2].tobytes() == want[2].tobytes()
        assert got[5].tobytes() == want[5].tobytes()
        compared += len(got[5])
    got = mixed.flush_with_sharpness_din()
    want = sharp.flush_with_sharpness_din()
    assert got[5].tobytes() == want[5].tobytes()
    assert compared > 0


def test_float32_chunk_is_type_error_and_keeps_diagnostics():
    stream = soneflow.ZwtvStream()
    before = stream.diagnostics
    with pytest.raises(TypeError):
        stream.push_with_sharpness_din(np.zeros(480, dtype=np.float32))
    assert stream.diagnostics == before


def test_fault_fallback_frames_have_zero_sharpness():
    stream = soneflow.ZwtvStream()
    result = stream.push_with_sharpness_din(np.full(480, np.finfo(np.float64).max))
    s = result[5]
    fallback = (result[4]["quality_bits"] & soneflow.QUALITY_FAULT_FALLBACK) != 0
    assert np.any(fallback)
    assert np.all(np.isfinite(s))
    assert np.all(s[fallback] == 0.0)


# ---- cross-language hashes -----------------------------------------------


def test_cross_language_sharpness_hashes():
    sig = contract_signal()
    st = fnv1a_f64(np.array([soneflow.sharpness_din_st(sig, FS)]))
    tv = fnv1a_f64(soneflow.sharpness_din_tv(sig, FS)[0])
    tv_tail = fnv1a_f64(soneflow.sharpness_din_tv(sig, FS, nl_init="mosqito_tail")[0])
    got = (st, tv, tv_tail)
    key = (sys.platform, machine_arch())
    values = f"st={st:#018x} tv={tv:#018x} tv_tail={tv_tail:#018x}"
    frozen = S_HASHES.get(key)
    if frozen is None or os.environ.get("HASH_GATE_DUMP_ONLY") == "1":
        print(f"py-contract sharpness: {values} (dump only, not asserted, on {key})")
        return
    assert [hex(h) for h in got] == [hex(h) for h in frozen], f"sharpness hashes drifted on {key}"
    # Shown by `pytest -rP`, so a log tells an asserted run from a dump.
    print(f"py-contract sharpness: {values} (asserted on {key})")
