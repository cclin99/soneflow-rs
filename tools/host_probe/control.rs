use std::hint::black_box;
use std::io::{self, BufRead};

fn arithmetic() -> u64 {
    let mut x = black_box(0.375_f64);
    for _ in 0..100_000_000 {
        x = x * 0.999999997 + 0.000000001;
    }
    black_box(x).to_bits()
}

fn sweep(data: &mut [u64]) -> u64 {
    for _ in 0..128 {
        for x in data.iter_mut() {
            *x = x.wrapping_add(31).rotate_left(13);
        }
        black_box(&*data);
    }
    data[0]
}

fn main() {
    let mut data = vec![1u64; 2_097_152];
    for line in io::stdin().lock().lines() {
        let answer = match line.unwrap().as_str() {
            "math" => arithmetic(),
            "memory" => sweep(&mut data),
            _ => panic!("unexpected task"),
        };
        println!("{answer}");
    }
}
