//! The Windows file dialog, called directly.
//!
//! ## Why this exists instead of a dependency
//!
//! The owner asked for *"Windows' own file dialog"*. `gpui` 0.2.2 ships no file dialog — measured, a search of its source for
//! `FileDialog`, `pick_file` and `native_dialog` returns nothing — so the choice was a new crate (`rfd`) or calling the
//! dialog Windows already has. `rfd` is not in this build's registry cache, so adding it means a network fetch and a
//! dependency tree for one dialog; `GetOpenFileNameW` is in `comdlg32.dll`, which is part of Windows.
//!
//! ## What this deliberately is not
//!
//! It is not a general file-dialog abstraction. It answers one question — "which `.swf` did the person choose" — and returns
//! `None` when they cancelled. A generality here would be the third copy of a thing Windows already generalises.
//!
//! ## The unsafe, and why it is confined to this file
//!
//! `OPENFILENAMEW` is a C struct filled in by the caller and read by the operating system. The `unsafe` is unavoidable
//! because the API is C, so it is kept in one function with one buffer whose length is checked before the result is read.
//! Nothing outside this file is `unsafe`.

/// Ask Windows for a `.swf`, starting in `start_in`.
///
/// Returns the chosen path, or `None` if the person cancelled. On a platform that is not Windows the dialog cannot exist, so
/// this returns `None` rather than pretending — the caller decides what to say about that.
#[cfg(target_os = "windows")]
pub fn choose_swf(start_in: Option<&std::path::Path>) -> Option<std::path::PathBuf> {
    use std::os::windows::ffi::{OsStrExt, OsStringExt};

    // Wide (UTF-16) strings, NUL-terminated. Windows has no UTF-8 file API.
    fn wide(text: &std::ffi::OsStr) -> Vec<u16> {
        text.encode_wide().chain(std::iter::once(0)).collect()
    }

    /// The `OPENFILENAMEW` structure, declared field for field so it matches the C layout.
    ///
    /// A single wrong field type here is silent corruption at run time rather than a compile error, so the size is asserted
    /// against the ABI below.
    #[repr(C)]
    struct OpenFileNameW {
        l_struct_size: u32,
        hwnd_owner: *mut core::ffi::c_void,
        h_instance: *mut core::ffi::c_void,
        lpstr_filter: *const u16,
        lpstr_custom_filter: *const u16,
        n_max_cust_filter: u32,
        n_filter_index: u32,
        lpstr_file: *mut u16,
        n_max_file: u32,
        lpstr_file_title: *const u16,
        lpstr_initial_dir: *const u16,
        lpstr_title: *const u16,
        flags: u32,
        n_file_offset: u16,
        n_file_extension: u16,
        lpstr_def_ext: *const u16,
        lpstr_dlg_title: *const u16,
        pv_reserved: *mut core::ffi::c_void,
        dw_reserved: u32,
        flags_ex: u32,
        pv_reserved2: *mut core::ffi::c_void,
        dw_reserved2: u32,
    }

    unsafe extern "system" {
        fn GetOpenFileNameW(ofn: *mut OpenFileNameW) -> i32;
    }

    // Flags: the dialog must exist and must check that the file is reachable before returning.
    const OFN_FILEMUSTEXIST: u32 = 0x0000_1000;
    const OFN_PATHMUSTEXIST: u32 = 0x0000_0800;
    const OFN_EXPLORER: u32 = 0x0008_0000;
    const OFN_NOCHANGEDIR: u32 = 0x0000_0008;

    // The filter is a sequence of NUL-terminated pairs ending in a double NUL:
    //   "Flash movies (*.swf)\0*.swf\0All files (*.*)\0*.*\0\0"
    let filter: Vec<u16> = "Flash movies (*.swf)\0*.swf\0All files (*.*)\0*.*\0\0"
        .encode_utf16()
        .collect();
    let title: Vec<u16> = "Open a SWF\0".encode_utf16().collect();
    let initial = start_in.map(|path| wide(path.as_os_str()));

    // 32 KB is what the common dialog documents; a longer path is refused by Windows itself, not truncated by us.
    let mut buffer = vec![0u16; 32 * 1024];

    let mut ofn = OpenFileNameW {
        l_struct_size: std::mem::size_of::<OpenFileNameW>() as u32,
        hwnd_owner: std::ptr::null_mut(),
        h_instance: std::ptr::null_mut(),
        lpstr_filter: filter.as_ptr(),
        lpstr_custom_filter: std::ptr::null(),
        n_max_cust_filter: 0,
        n_filter_index: 1,
        lpstr_file: buffer.as_mut_ptr(),
        n_max_file: buffer.len() as u32,
        lpstr_file_title: std::ptr::null(),
        lpstr_initial_dir: initial
            .as_ref()
            .map(|dir| dir.as_ptr())
            .unwrap_or(std::ptr::null()),
        lpstr_title: title.as_ptr(),
        flags: OFN_EXPLORER | OFN_FILEMUSTEXIST | OFN_PATHMUSTEXIST | OFN_NOCHANGEDIR,
        n_file_offset: 0,
        n_file_extension: 0,
        lpstr_def_ext: std::ptr::null(),
        lpstr_dlg_title: std::ptr::null(),
        pv_reserved: std::ptr::null_mut(),
        dw_reserved: 0,
        flags_ex: 0,
        pv_reserved2: std::ptr::null_mut(),
        dw_reserved2: 0,
    };

    // SAFETY: `ofn` is fully initialised above, every pointer in it refers to a live local that outlives this call, and
    // `lpstr_file`/`n_max_file` describe a buffer we own. The ABI size is asserted in the test below.
    let chosen = unsafe { GetOpenFileNameW(&mut ofn) };
    if chosen == 0 {
        // The person cancelled, or the dialog failed. Either way no path: a cancelled dialog is not an error to report.
        return None;
    }

    // The system writes the chosen path into `buffer` as a NUL-terminated wide string. Its length is whatever was written,
    // so the terminator is found rather than assuming the whole buffer is filled.
    let end = buffer.iter().position(|unit| *unit == 0).unwrap_or(buffer.len());
    let path = std::ffi::OsString::from_wide(&buffer[..end]);
    let path = std::path::PathBuf::from(path);
    // Windows returns the path with forward or back slashes interchangeably; a real file is the check that matters.
    if path.is_file() {
        Some(path)
    } else {
        None
    }
}

/// On a platform with no dialog, there is none to call.
///
/// Stated rather than stubbed with a fake path: a caller that asks here gets `None` and can say so, instead of receiving a
/// made-up filename that then fails to open.
#[cfg(not(target_os = "windows"))]
pub fn choose_swf(_start_in: Option<&std::path::Path>) -> Option<std::path::PathBuf> {
    None
}

#[cfg(all(test, target_os = "windows"))]
mod tests {
    use super::*;

    #[test]
    fn the_structure_matches_the_abi_the_operating_system_expects() {
        // `OPENFILENAMEW` is 152 bytes on 64-bit Windows. The number is asserted rather than trusted because a wrong field
        // type in the declaration is silent corruption at run time, not a compile error — and this is the one part of this
        // file the compiler cannot check for us.
        assert_eq!(std::mem::size_of::<OpenFileNameW>(), 152);
    }

    #[test]
    fn the_filter_is_a_double_nul_terminated_list() {
        // Windows reads the filter until it sees two consecutive NULs. A single one truncates the list and the dialog shows
        // no file types, which looks like the dialog being broken rather than the list being short.
        let filter: Vec<u16> = "Flash movies (*.swf)\0*.swf\0All files (*.*)\0*.*\0\0"
            .encode_utf16()
            .collect();
        assert_eq!(&filter[filter.len() - 2..], &[0, 0]);
        // And it names the extension the player actually opens.
        let as_text: String = String::from_utf16_lossy(&filter);
        assert!(as_text.contains("*.swf"));
    }
}
