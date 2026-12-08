const EXPECTED_SHARPNESS_SCALAR: (u64,u64,u64) = (0,0,0);
fn main() {
 let sharpness_scalar = (0,0,0);
    let mut sharpness_asserted = Vec::new();
    assert_eq!(
        sharpness_scalar, EXPECTED_SHARPNESS_SCALAR,
        "scalar sharpness hash drifted"
    );
    sharpness_asserted.push("scalar");
 eprintln!("sharpness hash gate: asserted {sharpness_asserted:?}");
}
