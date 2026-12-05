use soneflow::{sharpness_din_st, sharpness_din_tv, FieldType};

fn main() -> Result<(), soneflow::SoneflowError> {
    // Replace this with calibrated 48 kHz pressure samples in Pa.
    let pressure_pa = vec![0.0_f64; 48_000];
    let s = sharpness_din_st(&pressure_pa, 48_000.0, FieldType::Free)?;
    let s_over_time = sharpness_din_tv(&pressure_pa, 48_000.0, FieldType::Free)?;
    println!("{s:.3} acum; {} frames on a 2 ms grid", s_over_time.len());
    Ok(())
}
