//! The painted halo surface.
//!
//! The page act already placed a halo in `cursor::Cursor`; this module puts it on the screen. The surface is a
//! layered tool window with `WS_EX_NOACTIVATE`, `WS_EX_TRANSPARENT`, `WS_EX_LAYERED`, `WS_EX_TOOLWINDOW` and
//! `WS_EX_TOPMOST`. It cannot take focus, it is click-through, it has no taskbar entry, and it never calls
//! `SendInput`, `SetCursorPos` or `ClipCursor`. Its window procedure answers `WM_NCHITTEST` with
//! `HTTRANSPARENT` and `WM_MOUSEACTIVATE` with `MA_NOACTIVATE`.
//!
//! The pixels are drawn from `cursor::Halo`: the same 24 bands, the same colour and the same radius. The surface
//! is placed at the page pointer on every move, so the halo follows the page. The screenshot and the click test
//! are evidence; they do not change the surface's rules.

use crate::cursor::Halo;
use crate::result::{Outcome, Refusal};
use serde::Serialize;
use std::ffi::c_void;
use std::path::Path;

/// The square surface, in pixels. The halo is at most 44 px across, so 256 leaves room for the screenshot.
pub const SURFACE_SIZE: i32 = 256;
pub const WS_EX_NOACTIVATE: u32 = 0x0800_0000;
pub const WS_EX_TRANSPARENT: u32 = 0x0000_0020;
pub const WS_EX_LAYERED: u32 = 0x0008_0000;
pub const WS_EX_TOOLWINDOW: u32 = 0x0000_0080;
pub const WS_EX_TOPMOST: u32 = 0x0000_0008;
pub const WS_EX_APPWINDOW: u32 = 0x0004_0000;
pub const EX_STYLE: u32 =
    WS_EX_NOACTIVATE | WS_EX_TRANSPARENT | WS_EX_LAYERED | WS_EX_TOOLWINDOW | WS_EX_TOPMOST;

/// One sample at a placement: where the real pointer and foreground were.
#[derive(Debug, Clone, Serialize)]
pub struct PlacementSample {
    pub index: u32,
    pub pointer: [i32; 2],
    pub foreground: isize,
}

/// What the surface measured. The receipt is evidence, not a claim about focus.
#[derive(Debug, Clone, Serialize)]
pub struct HaloReceipt {
    pub surface_created: bool,
    pub window_id: isize,
    pub ex_style: u32,
    pub ex_style_names: Vec<&'static str>,
    pub taskbar_absent: bool,
    pub visible: bool,
    pub click_through: bool,
    pub placements: u32,
    pub screenshot: String,
    pub screenshot_digest: String,
    pub click_target_before: isize,
    pub click_target_after: isize,
    pub click_target_is_halo: bool,
    pub click_delivered: bool,
    pub click_refusal: String,
    pub click_target_class: String,
    pub click_target_after_class: String,
    pub click_point: [i32; 2],
    pub surface_closed: bool,
    pub normal_windows_from_run: usize,
    pub samples: Vec<PlacementSample>,
    pub start_pointer: [i32; 2],
    pub start_foreground: isize,
    pub end_pointer: [i32; 2],
    pub end_foreground: isize,
    pub foreign_moves: u64,
    pub endpoint_class: String,
    pub endpoint_evidence: String,
    pub desktop_screenshot: String,
    pub desktop_screenshot_digest: String,
    pub desktop_capture_flags: String,
    pub desktop_surface_alive: bool,
    pub desktop_ex_style: u32,
    pub desktop_visible: bool,
    pub desktop_window_id: isize,
}

impl HaloReceipt {
    fn empty() -> Self {
        Self {
            surface_created: false,
            window_id: 0,
            ex_style: 0,
            ex_style_names: Vec::new(),
            taskbar_absent: false,
            visible: false,
            click_through: false,
            placements: 0,
            screenshot: String::new(),
            screenshot_digest: String::new(),
            click_target_before: 0,
            click_target_after: 0,
            click_target_is_halo: false,
            click_delivered: false,
            click_refusal: String::new(),
            click_target_class: String::new(),
            click_target_after_class: String::new(),
            click_point: [0, 0],
            surface_closed: false,
            normal_windows_from_run: 0,
            samples: Vec::new(),
            start_pointer: [0, 0],
            start_foreground: 0,
            end_pointer: [0, 0],
            end_foreground: 0,
            foreign_moves: 0,
            endpoint_class: String::new(),
            endpoint_evidence: String::new(),
            desktop_screenshot: String::new(),
            desktop_screenshot_digest: String::new(),
            desktop_capture_flags: String::new(),
            desktop_surface_alive: false,
            desktop_ex_style: 0,
            desktop_visible: false,
            desktop_window_id: 0,
        }
    }
}

/// A live layered surface. It owns the window and the DIB; `close` destroys both.
pub struct HaloSurface {
    hwnd: isize,
    mem_dc: isize,
    dib: isize,
    old: isize,
    bits: *mut u8,
    closed: bool,
    receipt: HaloReceipt,
}

impl HaloSurface {
    /// Create the hidden surface. It becomes visible on the first `place`.
    pub fn start() -> Outcome<Self> {
        #[cfg(windows)]
        unsafe {
            let instance = native::GetModuleHandleW(std::ptr::null());
            if instance == 0 {
                return Err(Refusal::PageFailed {
                    detail: format!("the halo surface has no module: {}", std::io::Error::last_os_error()),
                });
            }
            let class = wide("CuaHaloSurface");
            let title = wide("Cua halo cursor");
            let window_class = native::WndClassExW {
                cb_size: std::mem::size_of::<native::WndClassExW>() as u32,
                style: 0,
                lpfn_wnd_proc: Some(halo_proc),
                cb_cls_extra: 0,
                cb_wnd_extra: 0,
                h_instance: instance,
                h_icon: 0,
                h_cursor: 0,
                hbr_background: 0,
                lpsz_menu_name: std::ptr::null(),
                lpsz_class_name: class.as_ptr(),
                h_icon_sm: 0,
            };
            // A second registration in one process is harmless; the class already exists.
            native::RegisterClassExW(&window_class);
            let hwnd = native::CreateWindowExW(
                EX_STYLE,
                class.as_ptr(),
                title.as_ptr(),
                native::WS_POPUP,
                0,
                0,
                SURFACE_SIZE,
                SURFACE_SIZE,
                0,
                0,
                instance,
                std::ptr::null_mut(),
            );
            if hwnd == 0 {
                return Err(Refusal::PageFailed {
                    detail: format!("the halo window was not created: {}", std::io::Error::last_os_error()),
                });
            }
            let mut info: native::BitmapInfo = std::mem::zeroed();
            info.header.bi_size = std::mem::size_of::<native::BitmapInfoHeader>() as u32;
            info.header.bi_width = SURFACE_SIZE;
            info.header.bi_height = -SURFACE_SIZE;
            info.header.bi_planes = 1;
            info.header.bi_bit_count = 32;
            let mut bits: *mut c_void = std::ptr::null_mut();
            let dib = native::CreateDIBSection(0, &info, 0, &mut bits, 0, 0);
            if dib == 0 || bits.is_null() {
                let detail = format!("the halo DIB was not created: {}", std::io::Error::last_os_error());
                native::DestroyWindow(hwnd);
                return Err(Refusal::PageFailed { detail });
            }
            let mem_dc = native::CreateCompatibleDC(0);
            let old = native::SelectObject(mem_dc, dib);
            let ex_style = native::GetWindowLongW(hwnd, native::GWL_EXSTYLE) as u32;
            let mut receipt = HaloReceipt::empty();
            receipt.surface_created = true;
            receipt.window_id = hwnd;
            receipt.ex_style = ex_style;
            receipt.ex_style_names = style_names(ex_style);
            receipt.taskbar_absent = taskbar_absent(ex_style);
            Ok(Self { hwnd, mem_dc, dib, old, bits: bits as *mut u8, closed: false, receipt })
        }
        #[cfg(not(windows))]
        {
            Err(Refusal::PageFailed { detail: "the halo surface is Windows-only".into() })
        }
    }

    /// Draw the halo and place the surface at its point, without activating it.
    pub fn place(&mut self, halo: &Halo) -> Outcome<()> {
        #[cfg(windows)]
        unsafe {
            let pixels = std::slice::from_raw_parts_mut(
                self.bits,
                (SURFACE_SIZE * SURFACE_SIZE * 4) as usize,
            );
            pixels.fill(0);
            let centre = SURFACE_SIZE as f32 / 2.0;
            let bands = halo.bands();
            let colour = halo.colour();
            if !bands.is_empty() {
                for y in 0..SURFACE_SIZE {
                    for x in 0..SURFACE_SIZE {
                        let dx = x as f32 + 0.5 - centre;
                        let dy = y as f32 + 0.5 - centre;
                        let distance = (dx * dx + dy * dy).sqrt();
                        let alpha = bands
                            .iter()
                            .find(|(inner, outer, _)| distance >= *inner && distance < *outer)
                            .map(|(_, _, alpha)| *alpha)
                            .unwrap_or(0.0);
                        let alpha = (alpha * 2.2).min(0.92);
                        if alpha > 0.0 {
                            let a = (alpha * 255.0).round().clamp(0.0, 255.0) as u32;
                            let index = ((y * SURFACE_SIZE + x) * 4) as usize;
                            pixels[index] = (colour.b as u32 * a / 255) as u8;
                            pixels[index + 1] = (colour.g as u32 * a / 255) as u8;
                            pixels[index + 2] = (colour.r as u32 * a / 255) as u8;
                            pixels[index + 3] = a as u8;
                        }
                    }
                }
            }
            let destination = native::HaloPoint {
                x: halo.x as i32 - SURFACE_SIZE / 2,
                y: halo.y as i32 - SURFACE_SIZE / 2,
            };
            let size = native::HaloSize { cx: SURFACE_SIZE, cy: SURFACE_SIZE };
            let source = native::HaloPoint { x: 0, y: 0 };
            let blend = native::BlendFunction {
                blend_op: 0,
                blend_flags: 0,
                source_constant_alpha: 0,
                alpha_format: 1,
            };
            let updated = native::UpdateLayeredWindow(
                self.hwnd,
                0,
                &destination,
                &size,
                self.mem_dc,
                &source,
                0,
                &blend,
                2,
            );
            if updated == 0 {
                return Err(Refusal::PageFailed {
                    detail: format!("the halo surface did not paint: {}", std::io::Error::last_os_error()),
                });
            }
            native::SetWindowPos(
                self.hwnd,
                native::HWND_TOPMOST,
                destination.x,
                destination.y,
                SURFACE_SIZE,
                SURFACE_SIZE,
                native::SWP_NOACTIVATE | native::SWP_SHOWWINDOW,
            );
            native::ShowWindow(self.hwnd, native::SW_SHOWNOACTIVATE);
            self.receipt.placements += 1;
            self.receipt.visible = native::IsWindowVisible(self.hwnd) != 0;
            let mut at = native::HaloPoint { x: 0, y: 0 };
            native::GetCursorPos(&mut at);
            self.receipt.samples.push(PlacementSample {
                index: self.receipt.placements,
                pointer: [at.x, at.y],
                foreground: native::GetForegroundWindow(),
            });
            let target = native::WindowFromPoint(native::HaloPoint {
                x: halo.x as i32,
                y: halo.y as i32,
            });
            self.receipt.click_target_before = target;
            self.receipt.click_through = target != 0 && target != self.hwnd;
            Ok(())
        }
        #[cfg(not(windows))]
        {
            let _ = halo;
            Err(Refusal::PageFailed { detail: "the halo surface is Windows-only".into() })
        }
    }

    /// Find an exposed point: a taskbar area first, then a gap where the root window is the target.
    pub fn desktop_point() -> (i32, i32) {
        #[cfg(windows)]
        unsafe {
            let width = native::GetSystemMetrics(0);
            let height = native::GetSystemMetrics(1);
            // The taskbar is exposed even when a maximized application covers the desktop.
            let mut y = height - 40;
            while y > height - 64 {
                let mut x = 120;
                while x < width - 120 {
                    let hwnd = native::WindowFromPoint(native::HaloPoint { x, y });
                    if hwnd != 0 && is_taskbar(hwnd) {
                        return (x, y);
                    }
                    x += 40;
                }
                y -= 4;
            }
            // A gap where the root window is the target.
            let mut y = 40;
            while y < height - 40 {
                let mut x = 40;
                while x < width - 40 {
                    let hwnd = native::WindowFromPoint(native::HaloPoint { x, y });
                    if hwnd != 0 && is_desktop(hwnd) {
                        return (x, y);
                    }
                    x += 40;
                }
                y += 40;
            }
        }
        (20, 20)
    }

    /// Capture the screen around `(x, y)` to a BMP and digest it.
    pub fn screenshot(&mut self, path: &Path, x: i32, y: i32) -> Outcome<()> {
        #[cfg(windows)]
        unsafe {
            let width = 280;
            let height = 280;
            self.receipt.desktop_surface_alive =
                !self.closed && native::IsWindow(self.hwnd) != 0;
            self.receipt.desktop_ex_style =
                native::GetWindowLongW(self.hwnd, native::GWL_EXSTYLE) as u32;
            self.receipt.desktop_visible = native::IsWindowVisible(self.hwnd) != 0;
            self.receipt.desktop_window_id = self.hwnd;
            let screen_width = native::GetSystemMetrics(0);
            let screen_height = native::GetSystemMetrics(1);
            let left = (x - width / 2).clamp(0, (screen_width - width).max(0));
            let top = (y - height / 2).clamp(0, (screen_height - height).max(0));
            let screen = native::GetDC(0);
            if screen == 0 {
                return Err(Refusal::PageFailed { detail: "the screen DC is absent".into() });
            }
            let memory = native::CreateCompatibleDC(screen);
            let bitmap = native::CreateCompatibleBitmap(screen, width, height);
            if memory == 0 || bitmap == 0 {
                native::ReleaseDC(0, screen);
                return Err(Refusal::PageFailed { detail: "the screenshot surface is absent".into() });
            }
            let old = native::SelectObject(memory, bitmap);
            let copied = native::BitBlt(
                memory,
                0,
                0,
                width,
                height,
                screen,
                left,
                top,
                native::SRCCOPY | native::CAPTUREBLT,
            );
            let mut info: native::BitmapInfo = std::mem::zeroed();
            info.header.bi_size = std::mem::size_of::<native::BitmapInfoHeader>() as u32;
            info.header.bi_width = width;
            info.header.bi_height = height;
            info.header.bi_planes = 1;
            info.header.bi_bit_count = 24;
            let stride = ((width * 3 + 3) / 4) * 4;
            let mut pixels = vec![0_u8; (stride * height) as usize];
            let scanned = if copied != 0 {
                native::GetDIBits(
                    memory,
                    bitmap,
                    0,
                    height as u32,
                    pixels.as_mut_ptr() as *mut c_void,
                    &mut info,
                    0,
                )
            } else {
                0
            };
            native::SelectObject(memory, old);
            native::DeleteObject(bitmap);
            native::DeleteDC(memory);
            native::ReleaseDC(0, screen);
            if copied == 0 || scanned == 0 {
                return Err(Refusal::PageFailed {
                    detail: format!("the screenshot was not captured: {}", std::io::Error::last_os_error()),
                });
            }
            let mut file = Vec::with_capacity(54 + pixels.len());
            file.extend_from_slice(b"BM");
            file.extend_from_slice(&(54_u32 + pixels.len() as u32).to_le_bytes());
            file.extend_from_slice(&[0_u8; 4]);
            file.extend_from_slice(&54_u32.to_le_bytes());
            file.extend_from_slice(&40_u32.to_le_bytes());
            file.extend_from_slice(&width.to_le_bytes());
            file.extend_from_slice(&height.to_le_bytes());
            file.extend_from_slice(&1_u16.to_le_bytes());
            file.extend_from_slice(&24_u16.to_le_bytes());
            file.extend_from_slice(&0_u32.to_le_bytes());
            file.extend_from_slice(&(pixels.len() as u32).to_le_bytes());
            file.extend_from_slice(&2835_i32.to_le_bytes());
            file.extend_from_slice(&2835_i32.to_le_bytes());
            file.extend_from_slice(&0_u32.to_le_bytes());
            file.extend_from_slice(&0_u32.to_le_bytes());
            file.extend_from_slice(&pixels);
            std::fs::write(path, &file).map_err(|_| Refusal::PageFailed {
                detail: format!("the screenshot {} was not written", path.display()),
            })?;
            self.receipt.desktop_screenshot = path.display().to_string();
            self.receipt.desktop_screenshot_digest = format!("blake3:{}", blake3::hash(&file).to_hex());
            self.receipt.desktop_capture_flags = "SRCCOPY|CAPTUREBLT".into();
            self.receipt.click_point = [x, y];
            Ok(())
        }
        #[cfg(not(windows))]
        {
            let _ = (path, x, y);
            Err(Refusal::PageFailed { detail: "the halo screenshot is Windows-only".into() })
        }
    }

    /// Capture the surface's own pixels on a dark ground. It shows the painted halo, not the desktop.
    pub fn screenshot_surface(&mut self, path: &Path) -> Outcome<()> {
        #[cfg(windows)]
        unsafe {
            let size = SURFACE_SIZE as usize;
            let stride = ((size * 3 + 3) / 4) * 4;
            let mut pixels = vec![0_u8; stride * size];
            for y in 0..size {
                for x in 0..size {
                    let i = (y * size + x) * 4;
                    let a = self.bits.add(i + 3).read() as u32;
                    let b = self.bits.add(i).read() as u32;
                    let g = self.bits.add(i + 1).read() as u32;
                    let r = self.bits.add(i + 2).read() as u32;
                    let ground = 32_u32;
                    let row = size - 1 - y;
                    let j = row * stride + x * 3;
                    pixels[j] = (b + ground * (255 - a) / 255).min(255) as u8;
                    pixels[j + 1] = (g + ground * (255 - a) / 255).min(255) as u8;
                    pixels[j + 2] = (r + ground * (255 - a) / 255).min(255) as u8;
                }
            }
            let mut file = Vec::with_capacity(54 + pixels.len());
            file.extend_from_slice(b"BM");
            file.extend_from_slice(&(54_u32 + pixels.len() as u32).to_le_bytes());
            file.extend_from_slice(&[0_u8; 4]);
            file.extend_from_slice(&54_u32.to_le_bytes());
            file.extend_from_slice(&40_u32.to_le_bytes());
            file.extend_from_slice(&(size as i32).to_le_bytes());
            file.extend_from_slice(&(size as i32).to_le_bytes());
            file.extend_from_slice(&1_u16.to_le_bytes());
            file.extend_from_slice(&24_u16.to_le_bytes());
            file.extend_from_slice(&0_u32.to_le_bytes());
            file.extend_from_slice(&(pixels.len() as u32).to_le_bytes());
            file.extend_from_slice(&2835_i32.to_le_bytes());
            file.extend_from_slice(&2835_i32.to_le_bytes());
            file.extend_from_slice(&0_u32.to_le_bytes());
            file.extend_from_slice(&0_u32.to_le_bytes());
            file.extend_from_slice(&pixels);
            std::fs::write(path, &file).map_err(|_| Refusal::PageFailed {
                detail: format!("the surface screenshot {} was not written", path.display()),
            })?;
            self.receipt.screenshot = path.display().to_string();
            self.receipt.screenshot_digest = format!("blake3:{}", blake3::hash(&file).to_hex());
            Ok(())
        }
        #[cfg(not(windows))]
        {
            let _ = path;
            Err(Refusal::PageFailed { detail: "the halo screenshot is Windows-only".into() })
        }
    }

    /// Click the window under the halo. The halo is click-through, so the target is not the halo.
    pub fn click_test(&mut self, x: i32, y: i32) -> Outcome<()> {
        #[cfg(windows)]
        unsafe {
            let point = native::HaloPoint { x, y };
            let target = native::WindowFromPoint(point);
            if target == 0 {
                return Err(Refusal::PageFailed { detail: "the click test has no target".into() });
            }
            self.receipt.click_target_class = class_name(target);
            // A click on an application would change the owner's state. Only a desktop or taskbar target is
            // exposed enough for the click test.
            if !is_desktop(target) && !is_taskbar(target) {
                self.receipt.click_target_before = target;
                self.receipt.click_target_after = target;
                self.receipt.click_target_is_halo = target == self.hwnd;
                self.receipt.click_delivered = false;
                self.receipt.click_through = !self.receipt.click_target_is_halo;
                self.receipt.click_refusal = "no-exposed-point".into();
                return Ok(());
            }
            let lparam = (((y as isize) & 0xffff) << 16) | ((x as isize) & 0xffff);
            let down = native::PostMessageW(target, native::WM_LBUTTONDOWN, 1, lparam);
            let up = native::PostMessageW(target, native::WM_LBUTTONUP, 0, lparam);
            let after = native::WindowFromPoint(native::HaloPoint { x, y });
            self.receipt.click_target_before = target;
            self.receipt.click_target_after = after;
            self.receipt.click_target_after_class = class_name(after);
            self.receipt.click_target_is_halo = target == self.hwnd || after == self.hwnd;
            self.receipt.click_delivered = down != 0 && up != 0;
            self.receipt.click_through = !self.receipt.click_target_is_halo && target == after;
            self.receipt.click_refusal = String::new();
            if self.receipt.click_target_is_halo {
                return Err(Refusal::PageFailed {
                    detail: format!("the click landed on the halo window {}", self.hwnd),
                });
            }
            if !self.receipt.click_delivered {
                return Err(Refusal::PageFailed {
                    detail: format!("the click was not delivered to target {target}"),
                });
            }
            Ok(())
        }
        #[cfg(not(windows))]
        {
            let _ = (x, y);
            Err(Refusal::PageFailed { detail: "the halo click test is Windows-only".into() })
        }
    }

    /// Destroy the surface and return the receipt. It is safe to call twice.
    pub fn close(&mut self) -> HaloReceipt {
        if !self.closed {
            #[cfg(windows)]
            unsafe {
                native::DestroyWindow(self.hwnd);
                if self.old != 0 {
                    native::SelectObject(self.mem_dc, self.old);
                }
                if self.dib != 0 {
                    native::DeleteObject(self.dib);
                }
                if self.mem_dc != 0 {
                    native::DeleteDC(self.mem_dc);
                }
            }
            self.closed = true;
            self.receipt.surface_closed = true;
        }
        self.receipt.clone()
    }
}

impl Drop for HaloSurface {
    fn drop(&mut self) {
        let _ = self.close();
    }
}

fn wide(text: &str) -> Vec<u16> {
    text.encode_utf16().chain(std::iter::once(0)).collect()
}

fn style_names(style: u32) -> Vec<&'static str> {
    let mut names = Vec::new();
    if style & WS_EX_NOACTIVATE != 0 {
        names.push("WS_EX_NOACTIVATE");
    }
    if style & WS_EX_TRANSPARENT != 0 {
        names.push("WS_EX_TRANSPARENT");
    }
    if style & WS_EX_LAYERED != 0 {
        names.push("WS_EX_LAYERED");
    }
    if style & WS_EX_TOOLWINDOW != 0 {
        names.push("WS_EX_TOOLWINDOW");
    }
    if style & WS_EX_TOPMOST != 0 {
        names.push("WS_EX_TOPMOST");
    }
    names
}

fn taskbar_absent(style: u32) -> bool {
    style & WS_EX_TOOLWINDOW != 0 && style & WS_EX_APPWINDOW == 0
}

#[cfg(windows)]
fn class_name(hwnd: isize) -> String {
    unsafe {
        let mut buffer = [0_u16; 128];
        let length = native::GetClassNameW(hwnd, buffer.as_mut_ptr(), buffer.len() as i32);
        if length <= 0 {
            String::new()
        } else {
            String::from_utf16_lossy(&buffer[..length as usize])
        }
    }
}

#[cfg(windows)]
fn is_desktop(hwnd: isize) -> bool {
    matches!(class_name(hwnd).as_str(), "Progman" | "WorkerW")
}

#[cfg(windows)]
fn is_taskbar(hwnd: isize) -> bool {
    matches!(class_name(hwnd).as_str(), "Shell_TrayWnd" | "MSTaskListWClass" | "TrayNotifyWnd")
}

#[cfg(windows)]
unsafe extern "system" fn halo_proc(hwnd: isize, message: u32, wparam: usize, lparam: isize) -> isize {
    match message {
        native::WM_NCHITTEST => native::HTTRANSPARENT as isize,
        native::WM_MOUSEACTIVATE => native::MA_NOACTIVATE as isize,
        native::WM_ERASEBKGND => 1,
        _ => native::DefWindowProcW(hwnd, message, wparam, lparam),
    }
}

/// Prove the surface's fixed rules without a screen.
pub fn selftest() -> Vec<crate::adapt::Row> {
    use crate::adapt::require;
    let mut rows = Vec::new();
    rows.push(require(
        EX_STYLE & WS_EX_NOACTIVATE != 0
            && EX_STYLE & WS_EX_TRANSPARENT != 0
            && EX_STYLE & WS_EX_LAYERED != 0,
        "the-halo-surface-is-noactivate-transparent-and-layered",
        format!("{EX_STYLE:#010x}"),
    ));
    rows.push(require(
        EX_STYLE & WS_EX_TOOLWINDOW != 0 && EX_STYLE & WS_EX_APPWINDOW == 0,
        "the-halo-surface-is-a-tool-window",
        format!("{EX_STYLE:#010x}"),
    ));
    rows.push(require(
        style_names(EX_STYLE).len() == 5,
        "the-halo-surface-names-all-five-styles",
        style_names(EX_STYLE).join(" | "),
    ));
    rows.push(require(
        taskbar_absent(EX_STYLE) && !taskbar_absent(WS_EX_APPWINDOW),
        "the-halo-surface-is-absent-from-the-taskbar",
        format!("toolwindow={}", EX_STYLE & WS_EX_TOOLWINDOW != 0),
    ));
    rows.push(require(
        SURFACE_SIZE == 256 && SURFACE_SIZE % 2 == 0,
        "the-halo-surface-is-a-square-with-a-centre",
        format!("{SURFACE_SIZE}"),
    ));
    rows
}

#[cfg(windows)]
mod native {
    use std::ffi::c_void;

    pub const WS_POPUP: u32 = 0x8000_0000;
    pub const GWL_EXSTYLE: i32 = -20;
    pub const WM_NCHITTEST: u32 = 0x0084;
    pub const WM_MOUSEACTIVATE: u32 = 0x0021;
    pub const WM_ERASEBKGND: u32 = 0x0014;
    pub const WM_LBUTTONDOWN: u32 = 0x0201;
    pub const WM_LBUTTONUP: u32 = 0x0202;
    pub const HTTRANSPARENT: i32 = -1;
    pub const MA_NOACTIVATE: i32 = 3;
    pub const HWND_TOPMOST: isize = -1;
    pub const SWP_NOACTIVATE: u32 = 0x0010;
    pub const SWP_SHOWWINDOW: u32 = 0x0040;
    pub const SW_SHOWNOACTIVATE: i32 = 4;
    pub const SRCCOPY: u32 = 0x00CC_0020;
    pub const CAPTUREBLT: u32 = 0x4000_0000;

    #[repr(C)]
    pub struct WndClassExW {
        pub cb_size: u32,
        pub style: u32,
        pub lpfn_wnd_proc: Option<unsafe extern "system" fn(isize, u32, usize, isize) -> isize>,
        pub cb_cls_extra: i32,
        pub cb_wnd_extra: i32,
        pub h_instance: isize,
        pub h_icon: isize,
        pub h_cursor: isize,
        pub hbr_background: isize,
        pub lpsz_menu_name: *const u16,
        pub lpsz_class_name: *const u16,
        pub h_icon_sm: isize,
    }

    #[repr(C)]
    pub struct BitmapInfoHeader {
        pub bi_size: u32,
        pub bi_width: i32,
        pub bi_height: i32,
        pub bi_planes: u16,
        pub bi_bit_count: u16,
        pub bi_compression: u32,
        pub bi_size_image: u32,
        pub bi_x_pels_per_meter: i32,
        pub bi_y_pels_per_meter: i32,
        pub bi_clr_used: u32,
        pub bi_clr_important: u32,
    }

    #[repr(C)]
    pub struct BitmapInfo {
        pub header: BitmapInfoHeader,
        pub colors: [u32; 1],
    }

    #[repr(C)]
    pub struct BlendFunction {
        pub blend_op: u8,
        pub blend_flags: u8,
        pub source_constant_alpha: u8,
        pub alpha_format: u8,
    }

    #[repr(C)]
    pub struct HaloPoint {
        pub x: i32,
        pub y: i32,
    }

    #[repr(C)]
    pub struct HaloSize {
        pub cx: i32,
        pub cy: i32,
    }

    #[link(name = "kernel32")]
    extern "system" {
        pub fn GetModuleHandleW(name: *const u16) -> isize;
    }

    #[link(name = "user32")]
    extern "system" {
        pub fn RegisterClassExW(class: *const WndClassExW) -> u16;
        pub fn CreateWindowExW(
            ex_style: u32,
            class: *const u16,
            title: *const u16,
            style: u32,
            x: i32,
            y: i32,
            width: i32,
            height: i32,
            parent: isize,
            menu: isize,
            instance: isize,
            param: *mut c_void,
        ) -> isize;
        pub fn DefWindowProcW(hwnd: isize, message: u32, wparam: usize, lparam: isize) -> isize;
        pub fn DestroyWindow(hwnd: isize) -> i32;
        pub fn ShowWindow(hwnd: isize, command: i32) -> i32;
        pub fn SetWindowPos(
            hwnd: isize,
            insert_after: isize,
            x: i32,
            y: i32,
            width: i32,
            height: i32,
            flags: u32,
        ) -> i32;
        pub fn GetWindowLongW(hwnd: isize, index: i32) -> i32;
        pub fn WindowFromPoint(point: HaloPoint) -> isize;
        pub fn GetCursorPos(point: *mut HaloPoint) -> i32;
        pub fn GetForegroundWindow() -> isize;
        pub fn GetClassNameW(hwnd: isize, buffer: *mut u16, length: i32) -> i32;
        pub fn PostMessageW(hwnd: isize, message: u32, wparam: usize, lparam: isize) -> i32;
        pub fn GetSystemMetrics(index: i32) -> i32;
        pub fn IsWindow(hwnd: isize) -> i32;
        pub fn IsWindowVisible(hwnd: isize) -> i32;
        pub fn GetDC(hwnd: isize) -> isize;
        pub fn ReleaseDC(hwnd: isize, dc: isize) -> i32;
        pub fn UpdateLayeredWindow(
            hwnd: isize,
            dst_dc: isize,
            dst: *const HaloPoint,
            size: *const HaloSize,
            src_dc: isize,
            src: *const HaloPoint,
            key: u32,
            blend: *const BlendFunction,
            flags: u32,
        ) -> i32;
    }

    #[link(name = "gdi32")]
    extern "system" {
        pub fn CreateDIBSection(
            dc: isize,
            info: *const BitmapInfo,
            usage: u32,
            bits: *mut *mut c_void,
            section: isize,
            offset: u32,
        ) -> isize;
        pub fn CreateCompatibleDC(dc: isize) -> isize;
        pub fn CreateCompatibleBitmap(dc: isize, width: i32, height: i32) -> isize;
        pub fn SelectObject(dc: isize, object: isize) -> isize;
        pub fn BitBlt(
            dst: isize,
            x: i32,
            y: i32,
            width: i32,
            height: i32,
            src: isize,
            src_x: i32,
            src_y: i32,
            rop: u32,
        ) -> i32;
        pub fn GetDIBits(
            dc: isize,
            bitmap: isize,
            start: u32,
            lines: u32,
            bits: *mut c_void,
            info: *mut BitmapInfo,
            usage: u32,
        ) -> i32;
        pub fn DeleteObject(object: isize) -> i32;
        pub fn DeleteDC(dc: isize) -> i32;
    }
}
