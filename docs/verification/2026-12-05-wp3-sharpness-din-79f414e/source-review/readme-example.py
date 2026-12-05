import numpy as np
import soneflow

pressure_pa = np.zeros(48_000, dtype=np.float64)  # calibrated Pa, contiguous
n, n_specific, bark, time_s = soneflow.loudness_zwtv(
    pressure_pa, 48_000.0, "free"
)

s = soneflow.sharpness_din_st(pressure_pa, 48_000.0, "free")  # float
s_t, time_s = soneflow.sharpness_din_tv(pressure_pa, 48_000.0, "free")

# From a loudness result: the same bits as sharpness_din_st above.
n, n_specific, bark = soneflow.loudness_zwst(pressure_pa, 48_000.0, "free")
assert soneflow.sharpness_din_from_loudness(n, n_specific) == s

stream = soneflow.ZwtvStream("free")
n, n_phon, frame_index, flags, quality, s_frames = stream.push_with_sharpness_din(
    pressure_pa[:480]
)
tail = stream.flush_with_sharpness_din()
