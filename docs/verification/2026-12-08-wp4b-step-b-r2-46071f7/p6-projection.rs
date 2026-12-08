const EXPECTED_SHARPNESS_SCALAR: (u64,u64,u64) = (0,0,0);
type Hashes = (u64, u64, u64);

/// Asserts the scalar sharpness hashes when this platform has them frozen;
/// returns the asserted labels.
fn assert_scalar_sharpness(sharpness_scalar: Hashes) -> Vec<&'static str> {
    let mut sharpness_asserted = Vec::new();
    if EXPECTED_SHARPNESS_SCALAR != (0, 0, 0) {
        assert_eq!(
            sharpness_scalar, EXPECTED_SHARPNESS_SCALAR,
            "scalar sharpness hash drifted"
        );
        sharpness_asserted.push("scalar");
    }
    sharpness_asserted
}

fn main() {
 let sharpness_scalar = (0,0,0);
 let mut sharpness_asserted = assert_scalar_sharpness(sharpness_scalar);
 eprintln!("sharpness hash gate: asserted {sharpness_asserted:?}");
}
