fn main() {
    let p = std::env::args().nth(1).unwrap();
    let b = std::fs::read(&p).unwrap();
    let m = swf_cell_runtime::swf::open(&b).unwrap();
    let img = m.images.get(&131).unwrap();
    println!("bitmap 131 red range: {}", img.pixels.iter().map(|p| p[0]).max().unwrap() as i32 - img.pixels.iter().map(|p| p[0]).min().unwrap() as i32);
    // how many pixels are NOT near-white (below 200)?
    let dark = img.pixels.iter().filter(|p| p[0] < 200).count();
    println!("bitmap 131 pixels below 200 red: {} of {}", dark, img.pixels.len());
    // where are they?
    if let Some((i, px)) = img.pixels.iter().enumerate().find(|(_, p)| p[0] < 200) {
        println!("  first dark at {} ({}, {}) = {:?}", i, i % img.width as usize, i / img.width as usize, px);
    }
    let mut canvas = swf_cell_runtime::raster::Canvas::new(1280, 720, m.background);
    swf_cell_runtime::display::paint(&m, 175, &mut canvas);
    let cdark = (0..1280*720).filter(|i| canvas.rgba[i*4] < 200).count();
    println!("frame 175 pixels below 200 red: {}", cdark);
}