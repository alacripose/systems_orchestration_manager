@echo off
rem Build the signed read route with the family small Rust profile into the shared target folder.
rem The deployed door at orchestration-devkit\target\release is not touched by this script.
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if errorlevel 1 (
  echo vcvars-failed
  exit /b 1
)
set OFFICE=F:\Documents\systems_orchestration_manager
set CARGO_TARGET_DIR=F:\agent_god_build\targets\office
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
cd /d %OFFICE%\route
echo pwd=%CD% target=%CARGO_TARGET_DIR% tmp=%TMP% > "%~dp0build.log"
cargo build --release --offline --bin buffy-route --manifest-path "%OFFICE%\route\Cargo.toml" --config "%OFFICE%\orchestration-devkit\no-kache.toml" >> "%~dp0build.log" 2>&1
set RC=%ERRORLEVEL%
echo exit=%RC% >> "%~dp0build.log"
exit /b %RC%
