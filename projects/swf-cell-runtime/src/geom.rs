//! Points, rectangles and the 2x3 matrix a placement carries.
//!
//! Every coordinate inside the parser is in twips, the unit SWF stores: 20 twips
//! to the pixel. The division happens once, in the rasterizer, so a shape is never
//! rounded twice on its way to the screen.

/// Twips per pixel, which is the only unit conversion in this crate.
pub const TWIPS_PER_PIXEL: f32 = 20.0;

/// A point in twips, or in pixels once it has been through [`Matrix`] and divided.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Point {
    pub x: f32,
    pub y: f32,
}

impl Point {
    pub const fn new(x: f32, y: f32) -> Self {
        Self { x, y }
    }
}

/// A stage rectangle in twips, read from the header's `RECT` or a shape's bounds.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Rect {
    pub xmin: f32,
    pub xmax: f32,
    pub ymin: f32,
    pub ymax: f32,
}

impl Rect {
    pub fn width(self) -> f32 {
        (self.xmax - self.xmin).max(0.0)
    }

    pub fn height(self) -> f32 {
        (self.ymax - self.ymin).max(0.0)
    }

    /// The stage in whole pixels, rounded up so a fractional stage edge is not lost.
    pub fn pixels(self) -> (u32, u32) {
        let width = (self.width() / TWIPS_PER_PIXEL).round().max(1.0) as u32;
        let height = (self.height() / TWIPS_PER_PIXEL).round().max(1.0) as u32;
        (width, height)
    }
}

/// A SWF placement matrix: `x' = a*x + c*y + tx`, `y' = b*x + d*y + ty`.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Matrix {
    pub a: f32,
    pub b: f32,
    pub c: f32,
    pub d: f32,
    pub tx: f32,
    pub ty: f32,
}

impl Default for Matrix {
    fn default() -> Self {
        Self::IDENTITY
    }
}

impl Matrix {
    pub const IDENTITY: Matrix = Matrix {
        a: 1.0,
        b: 0.0,
        c: 0.0,
        d: 1.0,
        tx: 0.0,
        ty: 0.0,
    };

    pub fn translate(x: f32, y: f32) -> Self {
        Self {
            tx: x,
            ty: y,
            ..Self::IDENTITY
        }
    }

    pub fn apply(self, point: Point) -> Point {
        Point::new(
            self.a * point.x + self.c * point.y + self.tx,
            self.b * point.x + self.d * point.y + self.ty,
        )
    }

    /// `outer` applied after `inner`, which is the order a sprite inside a
    /// placement needs: the sprite's own matrix moves its children, and the
    /// parent's matrix then moves the sprite.
    pub fn then(self, outer: Matrix) -> Self {
        Matrix {
            a: outer.a * self.a + outer.c * self.b,
            b: outer.b * self.a + outer.d * self.b,
            c: outer.a * self.c + outer.c * self.d,
            d: outer.b * self.c + outer.d * self.d,
            tx: outer.a * self.tx + outer.c * self.ty + outer.tx,
            ty: outer.b * self.tx + outer.d * self.ty + outer.ty,
        }
    }

    /// Whether this matrix only moves and scales by whole units, which is the
    /// cheap path and also the one a test can predict by hand.
    pub fn is_axis_aligned(self) -> bool {
        self.b == 0.0 && self.c == 0.0
    }
}
