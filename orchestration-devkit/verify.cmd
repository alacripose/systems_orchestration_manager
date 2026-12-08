@echo off
rem The verification entry point for the origin the work runs on. `build.cmd` in a project needs MSVC and the
rem family copy step, so on this machine the contour admission rule would depend on someone remembering to type
rem `selftest`. This compiles the kit from the source in this directory and then runs, in one gate:
rem   - every pinned page in the repo through the door's `page --check` (page-held, or refused by name), and
rem   - every selftest row, including both contour refusals and the fixture renderer that produces each one.
rem One refusal fails the whole thing. The kept evidence under evidence/ is this command's second half:
rem   target\release\devkit-example.exe verify
cd /d "%~dp0"
cargo build --release || exit /b 1
target\release\devkit-example.exe verify || exit /b 1
