use soneflow::{loudness_zwtv, simd, FieldType};
use std::hint::black_box;
use std::io::{self, BufRead};

fn main() {
    assert!(simd::neon_available() || simd::avx2_available());
    let signal: Vec<_> = (0..480_000)
        .map(|i| {
            let t = i as f64 / 48_000.;
            0.25 * (std::f64::consts::TAU * 440.0 * t).sin()
                + 0.10 * (std::f64::consts::TAU * 1760.0 * t).sin()
                + 0.04 * (std::f64::consts::TAU * 6400.0 * t).sin()
        })
        .collect();
    for line in io::stdin().lock().lines() {
        let scalar = match line.unwrap().as_str() {
            "scalar" => true,
            "simd" => false,
            _ => panic!("unexpected task"),
        };
        simd::set_force_scalar(scalar);
        assert_eq!(simd::use_neon() || simd::use_avx2(), !scalar);
        let mut result = 0;
        for _ in 0..if scalar { 2 } else { 4 } {
            let value = loudness_zwtv(black_box(&signal), 48_000., FieldType::Free).unwrap();
            assert!(value.n.iter().all(|x| x.is_finite()));
            result = value
                .n
                .iter()
                .fold(0_u64, |h, x| h.rotate_left(3) ^ x.to_bits());
            black_box(value);
        }
        println!("{result}");
    }
}
