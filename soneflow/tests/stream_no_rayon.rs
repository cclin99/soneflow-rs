#[test]
fn stream_does_not_initialize_rayon_pool() {
    let signal = vec![0.001; 48_000];
    let mut stream = soneflow::ZwtvStream::new(soneflow::FieldType::Free);
    let mut out = vec![soneflow::StreamFrame::default(); 64];
    for chunk in signal.chunks(480) {
        stream.push(chunk, &mut out);
    }
    stream.flush(&mut out);
    // WP3 T8: the sharpness calls do not enter Rayon either.
    let mut stream = soneflow::ZwtvStream::new(soneflow::FieldType::Free);
    let mut quality = vec![soneflow::FrameQualityV1::default(); 64];
    let mut sharpness = vec![0.0; 64];
    for chunk in signal.chunks(480) {
        stream
            .push_with_sharpness_din(chunk, &mut out, &mut quality, &mut sharpness)
            .unwrap();
    }
    stream
        .flush_with_sharpness_din(&mut out, &mut quality, &mut sharpness)
        .unwrap();

    let mut stream = soneflow::ZwtvStream::new(soneflow::FieldType::Free);
    let mut rows = [[0.; 240]; 7];
    let mut h = [0.; 7];
    let mut input = [0.01; 480];

    let first = stream
        .push_with_specific_loudness(&input, &mut out, &mut quality, &mut h, &mut rows)
        .unwrap();
    assert!(first > 0);

    input.fill(0.01);
    for _ in 0..130 {
        assert_eq!(
            stream.push_with_specific_loudness(&input, &mut out, &mut quality, &mut h, &mut rows),
            Ok(5)
        );
    }
    assert_eq!(quality[4].quality_bits, 0);
    assert_eq!(
        stream.push_with_specific_loudness(&[0.01], &mut out, &mut quality, &mut h, &mut rows),
        Ok(0)
    );
    assert_eq!(
        stream.flush_with_specific_loudness(&mut out, &mut quality, &mut h, &mut rows),
        Ok(1)
    );

    assert!(
        rayon::ThreadPoolBuilder::new()
            .num_threads(1)
            .build_global()
            .is_ok(),
        "stream initialized Rayon global pool"
    );
}
