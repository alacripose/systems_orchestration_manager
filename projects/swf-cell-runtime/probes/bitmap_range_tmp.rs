fn main() {
    let p = std::env::args().nth(1).unwrap();
    let b = std::fs::read(&p).unwrap();
    let m = swf_cell_runtime::swf::open(&b).unwrap();
    for sid in [132u16, 174, 2] {
        if let Some(s) = m.shapes.get(&sid) {
            for st in &s.fills {
                if let Some((bid, _)) = st.fill_bitmap {
                    if let Some(img) = m.images.get(&bid) {
                        let (r,g,bl) = img.average();
                        let mut seen = std::collections::BTreeSet::new();
                        for px in &img.pixels { seen.insert(*px); if seen.len()>2000 {break} }
                        println!("shape {} -> bitmap {} {}x{} avg #{:02x}{:02x}{:02x} distinct {}", sid, bid, img.width, img.height, r,g,bl, seen.len());
                        let (lo, hi) = img.pixels.iter().fold((255u8,0u8), |(l,h),p| (l.min(p[0]), h.max(p[0])));
                        println!("   red channel range {}..{}", lo, hi);
                    }
                }
            }
        }
    }
}