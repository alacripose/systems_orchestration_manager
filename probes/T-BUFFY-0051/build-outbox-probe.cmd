@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if errorlevel 1 (
  echo vcvars-failed
  exit /b 1
)
set CARGO_TARGET_DIR=F:\Documents\systems_orchestration_manager\lives\wick\buffy-main-merge\orchestration-devkit\target
set SCRATCH=%CARGO_TARGET_DIR%\linker-scratch
if not exist "%SCRATCH%" mkdir "%SCRATCH%" >nul 2>&1
set TMP=%SCRATCH%
set TEMP=%SCRATCH%
set RUSTC_WRAPPER=
set CC_KNOWN_WRAPPER_CUSTOM=
set CXX_KNOWN_WRAPPER_CUSTOM=
set CARGO_PROFILE_RELEASE_DEBUG=false
set CARGO_PROFILE_RELEASE_STRIP=symbols
set CARGO_PROFILE_RELEASE_INCREMENTAL=false
cd /d F:\Documents\systems_orchestration_manager\lives\wick\buffy-main-merge\orchestration-devkit
cargo build --release --offline --bin devkit-example --config ".\no-kache.toml" > "F:\Documents\systems_orchestration_manager\lives\wick\buffy-main-merge\probes\T-BUFFY-0051\timeout-check\build.log" 2>&1
set RC=%ERRORLEVEL%
echo exit=%RC% >> "F:\Documents\systems_orchestration_manager\lives\wick\buffy-main-merge\probes\T-BUFFY-0051\timeout-check\build.log"
exit /b %RC%
