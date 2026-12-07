use soneflow::simd::{avx2_available, neon_available, set_force_scalar, use_avx2, use_neon};
use std::sync::{Mutex, MutexGuard};

/// `set_force_scalar` is process-global and the tests here run in parallel:
/// each holds this lock while it reads or switches the dispatch.
static FORCE_SCALAR_LOCK: Mutex<()> = Mutex::new(());

fn lock() -> MutexGuard<'static, ()> {
    FORCE_SCALAR_LOCK
        .lock()
        .unwrap_or_else(|poisoned| poisoned.into_inner())
}

/// Forces the scalar backend until dropped, then restores `false`, also
/// while unwinding.
struct ForceScalar;

impl ForceScalar {
    fn on() -> Self {
        set_force_scalar(true);
        ForceScalar
    }
}

impl Drop for ForceScalar {
    fn drop(&mut self) {
        set_force_scalar(false);
    }
}

#[test]
fn force_scalar_overrides_runtime_detection() {
    let _lock = lock();
    let _ = avx2_available();

    {
        let _scalar = ForceScalar::on();
        assert!(!use_avx2());
    }

    assert_eq!(use_avx2(), avx2_available());
}

/// The NEON dispatch: on an aarch64 CPU with NEON, `neon_available()` and
/// `use_neon()` are true; `set_force_scalar(true)` turns `use_neon()` off;
/// elsewhere both are always false.
#[test]
fn neon_dispatch_follows_detection_and_force_scalar() {
    let _lock = lock();
    #[cfg(target_arch = "aarch64")]
    if std::arch::is_aarch64_feature_detected!("neon") {
        assert!(neon_available(), "the CPU has NEON: neon_available()");
        assert!(use_neon(), "the CPU has NEON: use_neon()");
    }
    #[cfg(not(target_arch = "aarch64"))]
    {
        assert!(!neon_available());
        assert!(!use_neon());
    }

    {
        let _scalar = ForceScalar::on();
        assert!(!use_neon());
    }

    assert_eq!(use_neon(), neon_available());
}
