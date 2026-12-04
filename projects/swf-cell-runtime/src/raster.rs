//! The cell rasterizer.
//!
//! "Cell" is the whole design: edges are binned into 16 by 16 pixel cells, and a
//! scanline inside a cell only tests the edges that touch that cell. A shape that
//! covers a tenth of the stage then costs a tenth of the crossings, which is what
//! a movie with hundreds of small shapes needs.
//!
//! ## Coverage, not a bit per pixel
//!
//! Four vertical subsamples per pixel and exact horizontal coverage at the span's
//! ends. One sample per pixel draws stair-step edges at every angle, and a SWF is
//! mostly edges. A rasterizer that cannot draw an angled line reads as broken
//! rather than as simple.
//!
//! ## Non-zero winding, across every loop of one fill
//!
//! A hole is a second loop wound the other way. Filling the loops one at a time
//! paints the hole over, so all the loops of one fill are crossed together and
//! the winding sum decides. That is why [`Canvas::fill_loops`] takes a slice of
//! loops rather than one loop.

use crate::geom::{Matrix, Point, TWIPS_PER_PIXEL};
use crate::shape::Shape;

/// Cell size in pixels. Sixteen keeps the per-cell edge list short and the
/// number of cells for a 640 by 480 stage at 1,200, which is small.
pub const CELL: usize = 16;

/// Vertical samples per pixel.
///
/// Public because the GPU tessellator emits one quad per sample row: the two
/// backends read the same subsample count, or their edges would disagree.
pub const SUBSAMPLES: usize = 4;

/// One sample row's run of a fill, before anything is blended.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Span {
    pub row: usize,
    pub sample: usize,
    pub from: f32,
    pub to: f32,
}

/// An RGBA canvas, top row first.
pub struct Canvas {
    pub width: u32,
    pub height: u32,
    pub rgba: Vec<u8>,
    coverage: Vec<f32>,
}

impl Canvas {
    pub fn new(width: u32, height: u32, background: [u8; 4]) -> Self {
        let pixels = width as usize * height as usize;
        let mut rgba = Vec::with_capacity(pixels * 4);
        for _ in 0..pixels {
            rgba.extend_from_slice(&background);
        }
        Self {
            width,
            height,
            rgba,
            coverage: vec![0.0; pixels],
        }
    }

    /// Paint a decoded bitmap over the canvas, nearest-neighbour.
    ///
    /// A bitmap's placement transform is not invented here: a bitmap that states
    /// the stage covers the frame, and a smaller one draws scaled from the
    /// origin rather than drawing nothing. Alpha is blended, so a transparent
    /// texel leaves the canvas's own colour.
    /// Paint one image through one placement matrix.
    ///
    /// **This function had two geometry defects, and they are why frames showed flat blocks.** Both were found by
    /// asking what the legacy importer does differently, and both are morphological rather than a missing decoder:
    ///
    ///   1. A one-texel image — which is how this renderer represents a JPEG it cannot decode — looped over **every
    ///      canvas pixel**, ignoring the bitmap's declared width and height. A placeholder for one small character
    ///      repainted the whole stage in one colour.
    ///   2. Every other image was stretched with `source_x = x * width / canvas.width`, so a bitmap drew at
    ///      stage size regardless of where its placement put it or how big it was.
    ///
    /// The fix is to draw the image where its matrix says, at the size its matrix says. `matrix` was already being
    /// passed to the caller and thrown away.
    ///
    /// **A placeholder is still a placeholder.** It paints its one colour where the character sits, not over the
    /// stage, and `report.placeholders` counts it. A frame that shows a grey box now means "this character is a JPEG
    /// this reader cannot decode", which is a fact, rather than "the whole screen is grey", which is a bug pretending
    /// to be a picture.
    pub fn fill_image(&mut self, image: &crate::bitmap::Bitmap, matrix: crate::geom::Matrix) {
        let origin = matrix.apply(crate::geom::Point::new(0.0, 0.0));
        let far = matrix.apply(crate::geom::Point::new(image.width.max(1) as f32, image.height.max(1) as f32));
        let (origin_x, origin_y) = (origin.x, origin.y);
        let (far_x, far_y) = (far.x, far.y);
        let left = origin_x.min(far_x);
        let top = origin_y.min(far_y);
        let right = origin_x.max(far_x);
        let bottom = origin_y.max(far_y);

        // Clip the image's box to the canvas once, so the inner loops cannot run past the buffer.
        let x0 = left.floor().max(0.0) as u32;
        let y0 = top.floor().max(0.0) as u32;
        let x1 = (right.ceil() as u32).min(self.width);
        let y1 = (bottom.ceil() as u32).min(self.height);
        if x0 >= x1 || y0 >= y1 {
            // Off-stage or empty: draw nothing. This is the placement's own statement, not a failure.
            return;
        }

        let source_w = image.width.max(1) as f32;
        let source_h = image.height.max(1) as f32;
        let span_w = (right - left).max(1.0);
        let span_h = (bottom - top).max(1.0);

        for y in y0..y1 {
            let v = ((y as f32 + 0.5 - top) / span_h).clamp(0.0, 0.999);
            let source_y = (v * source_h) as usize;
            for x in x0..x1 {
                let u = ((x as f32 + 0.5 - left) / span_w).clamp(0.0, 0.999);
                let source_x = (u * source_w) as usize;
                // A one-texel image states one colour for the whole box, which is what a placeholder is.
                let texel = if image.pixels.len() == 1 {
                    image.pixels[0]
                } else {
                    let index = source_y.min(source_h as usize - 1) * source_w as usize
                        + source_x.min(source_w as usize - 1);
                    match image.pixels.get(index) {
                        Some(texel) => *texel,
                        None => continue,
                    }
                };
                let at = (y as usize * self.width as usize + x as usize) * 4;
                let alpha = texel[3] as u32;
                for channel in 0..3 {
                    self.rgba[at + channel] = ((texel[channel] as u32 * alpha
                        + self.rgba[at + channel] as u32 * (255 - alpha))
                        / 255) as u8;
                }
                self.rgba[at + 3] = 255;
            }
        }
    }

    pub fn clear(&mut self, background: [u8; 4]) {
        for pixel in self.rgba.chunks_exact_mut(4) {
            pixel.copy_from_slice(&background);
        }
    }

    pub fn pixel(&self, x: u32, y: u32) -> [u8; 4] {
        let index = (y as usize * self.width as usize + x as usize) * 4;
        [
            self.rgba[index],
            self.rgba[index + 1],
            self.rgba[index + 2],
            self.rgba[index + 3],
        ]
    }

    /// The bounding box of the pixels that differ from the background.
    ///
    /// A count alone cannot say whether a frame paints outside the shape it
    /// staged: 31,200 pixels where the moved shape is 25,200 is either 6,000
    /// pixels outside the shape or a count that is wrong. The bounds decide
    /// between them, so the bounds are measured rather than the difference
    /// explained.
    pub fn painted_bounds(&self, background: [u8; 4]) -> Option<(u32, u32, u32, u32)> {
        let mut bounds: Option<(u32, u32, u32, u32)> = None;
        for y in 0..self.height {
            for x in 0..self.width {
                let index = (y as usize * self.width as usize + x as usize) * 4;
                if self.rgba[index..index + 4] == background[0..4] {
                    continue;
                }
                bounds = Some(match bounds {
                    None => (x, y, x, y),
                    Some((xmin, ymin, xmax, ymax)) => {
                        (xmin.min(x), ymin.min(y), xmax.max(x), ymax.max(y))
                    }
                });
            }
        }
        bounds
    }

    pub fn non_background(&self, background: [u8; 4]) -> usize {
        self.rgba
            .chunks_exact(4)
            .filter(|pixel| pixel[0..4] != background[0..4])
            .count()
    }

    /// Paint one shape through one placement matrix.
    ///
    /// Every loop of one fill is filled together, so a hole stays a hole. Line
    /// loops are stroked as a quad per segment, which reuses the same filler
    /// rather than a second rasterizer that would disagree with the first.
    pub fn fill_shape(
        &mut self,
        shape: &Shape,
        matrix: Matrix,
        report: &mut crate::display::PaintReport,
        images: &std::collections::BTreeMap<u16, crate::bitmap::Bitmap>,
    ) {
        // A shape with an unpainted fill still reports it, so a file that uses a
        // gradient says so instead of drawing a blank region.
        //
        // A fill is painted once for every loop it owns, not once per loop: a
        // hole is a second loop of the same fill, and painting that fill twice
        // would blend its alpha twice and darken both loops.
        let mut painted_fills: Vec<usize> = Vec::new();
        for loop_ in &shape.loops {
            // **The loop's own captured style is the authority, not an index into the shape's array.**
            //
            // `loop_.fill_style` was resolved when the contour closed, so it survives a `newstyles` record that replaces
            // the array. Looking the index up here is what made a dangle visible: `shape.fills.get(fill)` returned
            // `None`, `unwrap_or(true)` treated that as unpainted, and the loop was skipped. Measured before this
            // change: 23696 of 238608 loops across the corpus, 9.9%, in 22 of 41 files.
            //
            // The index is still what groups sibling loops, because loops of one fill are crossed together as one
            // non-zero-winding region — the grouping is by index below and is unchanged.
            match (loop_.fill, loop_.line) {
                (Some(_), _) => {
                    let style = match &loop_.fill_style {
                        Some(style) => style,
                        // No captured style: the loop named a fill the shape never held even at its own record, which
                        // is a malformed file rather than a dangling index. Reported, not faked.
                        None => {
                            report.loops_unpainted += 1;
                            continue;
                        }
                    };
                    if style.unpainted.is_some() {
                        report.loops_unpainted += 1;
                        continue;
                    }
                }
                (None, Some(_)) => {
                    let style = match &loop_.line_style {
                        Some(style) => style,
                        None => {
                            report.loops_unpainted += 1;
                            continue;
                        }
                    };
                    if style.unpainted.is_some() {
                        report.loops_unpainted += 1;
                        continue;
                    }
                }
                (None, None) => {
                    report.loops_unpainted += 1;
                    continue;
                }
            }

            match loop_.fill {
                Some(fill) => {
                    if painted_fills.contains(&fill) {
                        // The loops of one fill are crossed together below, so
                        // the second loop of a hole is not a second paint.
                        continue;
                    }
                    painted_fills.push(fill);
                    report.loops_painted += 1;
                    // **A bitmap fill draws its character's decoded texels, not a colour.**
                    //
                    // The reader kept the bitmap id on the style and this is the path that uses it. Measured on
                    // `e8e36f4f`: 87 JPEGs decoding to 1280x720 pictures, 217 shape placements, and not one picture
                    // reached the canvas because this region painted a flat colour from the style's own `rgba` — which
                    // for a bitmap fill is `[0,0,0,0]`, and over the shape's bounds showed as the grey wash.
                    //
                    // The image is drawn through `fill_image` with the fill's own matrix composed under the placement's,
                    // because a bitmap fill's matrix maps texel space into the shape's local coordinates.
                    if std::env::var("FILL_TRACE").is_ok() { eprintln!("TRACE fill_shape fill {} loops {}", fill, shape.loops.len()); }
                    // The captured style, never `shape.fills[fill]`: that index is the one a `newstyles` record can
                    // strand, and indexing with it directly panics on the files where it does.
                    let captured = loop_.fill_style.as_ref();
                    if let Some((bitmap_id, fill_matrix)) = captured.and_then(|style| style.fill_bitmap) {
                        match images.get(&bitmap_id) {
                            Some(image) => {
                                if std::env::var("FILL_TRACE").is_ok() { eprintln!("TRACE drawing bitmap {} {}x{} onto {}x{}", bitmap_id, image.width, image.height, self.width, self.height); }
                                let siblings: Vec<&crate::shape::Loop> = shape
                                    .loops
                                    .iter()
                                    .filter(|other| other.fill == Some(fill))
                                    .collect();
                                let loops: Vec<Vec<Point>> = siblings
                                    .iter()
                                    .map(|other| {
                                        other
                                            .points
                                            .iter()
                                            .map(|point| to_pixels(matrix.apply(*point)))
                                            .collect()
                                    })
                                    .collect();
                                // Clip the image to the fill's loops by painting it into a scratch canvas and masking,
                                // which keeps the shape's own geometry authoritative rather than stretching the image
                                // over its bounding box.
                                let mut layer = Canvas::new(self.width, self.height, [0, 0, 0, 0]);
                                layer.fill_image(image, fill_matrix.then(matrix));
                                if std::env::var("FILL_TRACE").is_ok() { let nb = layer.non_background([0,0,0,0]); eprintln!("TRACE layer after fill_image: {} non-transparent px", nb); }
                                self.mask_loops(&loops, &layer);
                                continue;
                            }
                            None => {
                                // The character a fill names is not held. Reported rather than silently painted grey.
                                report.bitmap_fills_missing += 1;
                                continue;
                            }
                        }
                    }
                    // The colour comes from the loop's own captured style, for the same reason: the array index is the
                    // thing a restatement can invalidate, and this value cannot be invalidated by anything.
                    let rgba = captured.map(|style| style.rgba).unwrap_or([0, 0, 0, 0]);
                    let siblings: Vec<&crate::shape::Loop> = shape
                        .loops
                        .iter()
                        .filter(|other| other.fill == Some(fill))
                        .collect();
                    let loops: Vec<Vec<Point>> = siblings
                        .iter()
                        .map(|other| {
                            other
                                .points
                                .iter()
                                .map(|point| to_pixels(matrix.apply(*point)))
                                .collect()
                        })
                        .collect();
                    self.fill_loops(&loops, rgba);
                }
                None => {
                    report.loops_painted += 1;
                    if loop_.line.is_some() {
                        // The captured line style, for the same reason as the fill: `shape.lines[line]` panics once a
                        // `newstyles` record has replaced the array under a loop that was closed before it. Measured:
                        // this exact index panicked with `index out of bounds: the len is 0 but the index is 0`.
                        let style = match &loop_.line_style {
                            Some(style) => style,
                            None => {
                                report.loops_unpainted += 1;
                                continue;
                            }
                        };
                        let half = (style.width / TWIPS_PER_PIXEL / 2.0).max(0.35);
                        let points = &loop_.points;
                        if points.len() < 2 {
                            continue;
                        }
                        let transformed: Vec<Point> = points
                            .iter()
                            .map(|point| to_pixels(matrix.apply(*point)))
                            .collect();
                        for index in 0..transformed.len() {
                            let from = transformed[index];
                            let to = transformed[(index + 1) % transformed.len()];
                            let dx = to.x - from.x;
                            let dy = to.y - from.y;
                            let length = (dx * dx + dy * dy).sqrt();
                            if length < 0.001 {
                                continue;
                            }
                            let nx = -dy / length * half;
                            let ny = dx / length * half;
                            let quad = [
                                Point::new(from.x + nx, from.y + ny),
                                Point::new(to.x + nx, to.y + ny),
                                Point::new(to.x - nx, to.y - ny),
                                Point::new(from.x - nx, from.y - ny),
                            ];
                            self.fill_polygon(&quad, style.rgba);
                        }
                    }
                }
            }
        }
    }

    /// Fill several closed loops together with the non-zero winding rule.
    pub fn fill_loops(&mut self, loops: &[Vec<Point>], rgba: [u8; 4]) {
        let found = spans(loops, self.width as usize, self.height as usize);
        if found.is_empty() {
            return;
        }
        let top = found.iter().map(|span| span.row).min().unwrap_or(0);
        let bottom = found.iter().map(|span| span.row).max().unwrap_or(0) + 1;
        for row in top..bottom {
            let start = row * self.width as usize;
            let end = start + self.width as usize;
            self.coverage[start..end].fill(0.0);
        }
        for span in &found {
            self.add_span(span.row, span.from, span.to);
        }

        self.composite(rgba);
    }

    /// Draw a whole layer through a shape's loops, so a bitmap fill is clipped to its geometry.
    ///
    /// A bitmap fill states a matrix that maps texel space into the shape's local coordinates, and a set of loops that
    /// bound where the fill is visible. The image is drawn into a scratch canvas and then composited only where the loops
    /// cover — which keeps the shape's own geometry authoritative instead of stretching the picture over its bounding
    /// box. That distinction matters for a shape whose loops are not a rectangle, and for a clipped bitmap fill (types
    /// `0x41` and `0x43`), where drawing the whole image would paint outside the region the file stated.
    ///
    /// The spans come from `spans()`, the same winding function `fill_loops` and the GPU tessellator both read, so the
    /// mask and the fill agree about where a hole is rather than each deciding for itself.
    fn mask_loops(&mut self, loops: &[Vec<Point>], layer: &Canvas) {
        let found = spans(loops, self.width as usize, self.height as usize);
        if std::env::var("FILL_TRACE").is_ok() { eprintln!("TRACE mask_loops {} loop(s) {} span(s), first loop {} pts", loops.len(), found.len(), loops.first().map(|l| l.len()).unwrap_or(0)); for p in loops.first().map(|l| l.as_slice()).unwrap_or(&[]) { eprintln!("  pt ({}, {})", p.x, p.y); } }
        if found.is_empty() {
            return;
        }
        // **Clear only the rows this fill covers, exactly as `fill_loops` does.**
        //
        // The first version of this cleared the WHOLE coverage buffer (`self.coverage.fill(0.0)`), which wiped the
        // coverage of everything already drawn on the canvas — so a movie that painted a solid fill and then a bitmap
        // fill lost the first. Measured: `raster::tests::the_synthetic_movie_paints_its_fill_and_keeps_its_hole` read
        // the background where it expected `[220, 60, 60, 255]`, and `PaintReport` reported `pixels: 0` with
        // `loops_painted: 1`. The rows-bounded clear is what `fill_loops` has always done and the same rule applies.
        let top = found.iter().map(|span| span.row).min().unwrap_or(0);
        let bottom = found.iter().map(|span| span.row).max().unwrap_or(0) + 1;
        for row in top..bottom {
            let start = row * self.width as usize;
            let end = start + self.width as usize;
            self.coverage[start..end].fill(0.0);
        }
        for span in &found {
            self.add_span(span.row, span.from, span.to);
        }
        if std::env::var("FILL_TRACE").is_ok() { let nonzero = self.coverage.iter().filter(|c| **c > 0.0).count(); let sum: f32 = self.coverage.iter().sum(); eprintln!("TRACE before over(): {} nonzero coverage, sum {}", nonzero, sum); }
        // `over` composites the layer's pixels through the coverage mask this canvas just built.
        self.over(layer);
        if std::env::var("FILL_TRACE").is_ok() { let nb = self.non_background([12,14,17,255]); eprintln!("TRACE after over(): {} non-bg", nb); }
    }

    /// Composite a layer through the current coverage mask.
    fn over(&mut self, layer: &Canvas) {
        for (index, coverage) in self.coverage.iter().enumerate() {
            if *coverage <= 0.0 {
                continue;
            }
            let source = &layer.rgba[index * 4..index * 4 + 4];
            if source[3] == 0 {
                continue;
            }
            let alpha = (source[3] as f32 / 255.0) * coverage;
            let destination = &mut self.rgba[index * 4..index * 4 + 4];
            for channel in 0..3 {
                destination[channel] = ((source[channel] as f32 * alpha)
                    + (destination[channel] as f32 * (1.0 - alpha))) as u8;
            }
            let destination_alpha = destination[3] as f32 / 255.0;
            destination[3] = (((alpha + destination_alpha * (1.0 - alpha)) * 255.0) as u8).max(destination[3]);
        }
    }

}

/// The spans every loop covers, one per subsample row, before anything is blended.
///
/// This is the winding rule, and both backends read it: the cell rasterizer turns
/// a span into coverage and the GPU tessellator turns the same span into a quad.
/// A second implementation for the GPU is how two backends come to disagree about
/// where a hole is while every test on each of them passes.
pub fn spans(loops: &[Vec<Point>], width: usize, height: usize) -> Vec<Span> {
    let mut found: Vec<Span> = Vec::new();
    let mut edges: Vec<(f32, f32, f32, f32)> = Vec::new();
        for points in loops {
            if points.len() < 3 {
                continue;
            }
            for index in 0..points.len() {
                let from = points[index];
                let to = points[(index + 1) % points.len()];
                if from.y == to.y {
                    continue;
                }
                edges.push((from.x, from.y, to.x, to.y));
            }
        }
        if edges.is_empty() {
            return found;
        }

        let mut min_y = f32::INFINITY;
        let mut max_y = f32::NEG_INFINITY;
        for edge in &edges {
            min_y = min_y.min(edge.1.min(edge.3));
            max_y = max_y.max(edge.1.max(edge.3));
        }
        let top = (min_y.floor().max(0.0) as usize).min(height);
        let bottom = (max_y.ceil().max(0.0) as usize).min(height);
        if top >= bottom {
            return found;
        }

        // The cells: each band of `CELL` rows only sees the edges that reach it.
        let first_band = top / CELL;
        let last_band = (bottom - 1) / CELL;
        let mut crossings: Vec<(f32, i32)> = Vec::new();

        for band in first_band..=last_band {
            let band_top = (band * CELL) as f32;
            let band_bottom = ((band + 1) * CELL) as f32;
            let band_edges: Vec<(f32, f32, f32, f32)> = edges
                .iter()
                .copied()
                .filter(|edge| {
                    let low = edge.1.min(edge.3);
                    let high = edge.1.max(edge.3);
                    high > band_top && low < band_bottom
                })
                .collect();

            let row_start = (band * CELL).max(top);
            let row_end = (((band + 1) * CELL).min(bottom)).max(row_start);

            for row in row_start..row_end {
                for sample in 0..SUBSAMPLES {
                    let scanline = row as f32 + (sample as f32 + 0.5) / SUBSAMPLES as f32;
                    crossings.clear();
                    for edge in &band_edges {
                        let (x0, y0, x1, y1) = *edge;
                        let low = y0.min(y1);
                        let high = y0.max(y1);
                        if scanline < low || scanline >= high {
                            continue;
                        }
                        let ratio = (scanline - y0) / (y1 - y0);
                        let x = x0 + (x1 - x0) * ratio;
                        let direction = if y1 > y0 { 1 } else { -1 };
                        crossings.push((x, direction));
                    }
                    if crossings.len() < 2 {
                        continue;
                    }
                    crossings.sort_by(|left, right| {
                        left.0.partial_cmp(&right.0).unwrap_or(std::cmp::Ordering::Equal)
                    });

                    let mut winding = 0i32;
                    for index in 0..crossings.len() {
                        let (x, direction) = crossings[index];
                        let was_inside = winding != 0;
                        winding += direction;
                        let is_inside = winding != 0;
                        if !was_inside && is_inside && index + 1 < crossings.len() {
                            // Clamped to the canvas here, so the GPU
                            // tessellator emits only the visible part and the
                            // two backends cover the same pixels.
                            let from = x.max(0.0);
                            let to = crossings[index + 1].0.min(width as f32);
                            if to > from {
                                found.push(Span {
                                    row,
                                    sample,
                                    from,
                                    to,
                                });
                            }
                        }
                    }
                }
            }
        }
    found
}

impl Canvas {
    /// Fill one closed polygon, used by the stroke path.
    pub fn fill_polygon(&mut self, points: &[Point], rgba: [u8; 4]) {
        self.fill_loops(&[points.to_vec()], rgba);
    }

    /// Exact horizontal coverage for a span on one row, shared by all samples.
    fn add_span(&mut self, row: usize, from: f32, to: f32) {
        let width = self.width as f32;
        let mut x = from.max(0.0);
        let end = to.min(width);
        if x >= end {
            return;
        }
        let start = row * self.width as usize;
        let per_sample = 1.0 / SUBSAMPLES as f32;

        while x < end {
            let pixel = x.floor() as usize;
            if pixel >= self.width as usize {
                break;
            }
            let next = (pixel + 1) as f32;
            let piece = next.min(end) - x;
            self.coverage[start + pixel] += piece * per_sample;
            x = next;
        }
    }

    /// Blend the coverage buffer into the canvas, once per fill rather than once
    /// per sample, so overlapping samples do not darken an edge.
    fn composite(&mut self, rgba: [u8; 4]) {
        let alpha = f32::from(rgba[3]) / 255.0;
        for pixel in 0..self.coverage.len() {
            let coverage = self.coverage[pixel].min(1.0);
            if coverage <= 0.0 {
                continue;
            }
            let blend = coverage * alpha;
            let index = pixel * 4;
            for channel in 0..3 {
                let destination = f32::from(self.rgba[index + channel]);
                let source = f32::from(rgba[channel]);
                let value = destination * (1.0 - blend) + source * blend;
                self.rgba[index + channel] = value.round().clamp(0.0, 255.0) as u8;
            }
            let destination = f32::from(self.rgba[index + 3]);
            let value = destination * (1.0 - blend) + 255.0 * blend;
            self.rgba[index + 3] = value.round().clamp(0.0, 255.0) as u8;
        }
    }
}

/// Twips to pixels, the only place the conversion happens.
pub fn to_pixels(point: Point) -> Point {
    Point::new(point.x / TWIPS_PER_PIXEL, point.y / TWIPS_PER_PIXEL)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn square(from: f32, to: f32) -> Vec<Point> {
        vec![
            Point::new(from, from),
            Point::new(to, from),
            Point::new(to, to),
            Point::new(from, to),
        ]
    }

    #[test]
    fn a_square_paints_its_centre_and_leaves_the_outside() {
        let mut canvas = Canvas::new(20, 20, [0, 0, 0, 255]);
        canvas.fill_loops(&[square(2.0, 10.0)], [255, 0, 0, 255]);
        assert_eq!(canvas.pixel(5, 5), [255, 0, 0, 255]);
        assert_eq!(canvas.pixel(15, 5), [0, 0, 0, 255]);
    }

    /// The whole path, so a mistake in the fixture, the parser, the matrix or
    /// the filler is one failing test instead of four passing ones beside it.
    #[test]
    fn the_synthetic_movie_paints_its_fill_and_keeps_its_hole() {
        let movie = crate::swf::open(&crate::synthetic::playable())
            .expect("the synthetic movie opens");
        let (width, height) = movie.header.rect.pixels();
        let mut canvas = Canvas::new(width, height, movie.background);
        let report = crate::display::paint(&movie, 0, &mut canvas);
        assert_eq!(canvas.pixel(100, 100), [220, 60, 60, 255], "{report:?}");
        assert_eq!(canvas.pixel(150, 120), [16, 24, 32, 255], "{report:?}");
        assert_eq!(canvas.pixel(10, 10), [16, 24, 32, 255], "{report:?}");
    }

    #[test]
    fn a_reversed_second_loop_is_a_hole() {
        let mut canvas = Canvas::new(20, 20, [0, 0, 0, 255]);
        let mut hole = square(5.0, 8.0);
        hole.reverse();
        canvas.fill_loops(&[square(2.0, 15.0), hole], [255, 0, 0, 255]);
        assert_eq!(canvas.pixel(10, 10), [255, 0, 0, 255]);
        assert_eq!(canvas.pixel(6, 6), [0, 0, 0, 255]);
    }
}
