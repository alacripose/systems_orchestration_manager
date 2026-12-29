@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if errorlevel 1 (
  echo vcvars-failed
  exit /b 1
)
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
cd /d F:\Documents\systems_orchestration_manager\lives\wick\buffy-main-merge\orchestration-devkit
cargo build --release --offline --bin devkit-example --config ".\no-kache.toml" > "%CARGO_TARGET_DIR%\main-push-door-build.log" 2>&1
set RC=%ERRORLEVEL%
echo exit=%RC% >> "%CARGO_TARGET_DIR%\main-push-door-build.log"
if not "%RC%"=="0" exit /b %RC%
cd /d F:\Documents\systems_orchestration_manager\lives\wick\buffy-route-signed-merge\route
cargo build --release --offline --bin buffy-route --manifest-path ".\Cargo.toml" --config "F:\Documents\systems_orchestration_manager\lives\wick\buffy-main-merge\orchestration-devkit\no-kache.toml" > "%CARGO_TARGET_DIR%\main-push-route-build.log" 2>&1
set RC=%ERRORLEVEL%
echo exit=%RC% >> "%CARGO_TARGET_DIR%\main-push-route-build.log"
exit /b %RC%
