@echo off
set CARGO_PROFILE_RELEASE_DEBUG=0
set CARGO_PROFILE_RELEASE_STRIP=symbols
set CARGO_PROFILE_RELEASE_INCREMENTAL=false
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if errorlevel 1 exit /b 1
set OFFICE=F:\Documents\systems_orchestration_manager\orchestration-devkit
set CARGO_TARGET_DIR=%OFFICE%\target
cd /d %OFFICE%
set SCRATCH=%CARGO_TARGET_DIR%\linker-scratch
if not exist "%SCRATCH%" mkdir "%SCRATCH%" >nul 2>&1
set TMP=%SCRATCH%
set TEMP=%SCRATCH%
cargo test --release --bin devkit-example --manifest-path F:\Documents\systems_orchestration_manager\lives\wick\T-BUFFY-0045\orchestration-devkit\Cargo.toml outbox::tests > F:\Documents\systems_orchestration_manager\probes\T-BUFFY-0045\evidence\outbox-v4-unit-tests.log 2>&1
echo exit=%ERRORLEVEL% >> F:\Documents\systems_orchestration_manager\probes\T-BUFFY-0045\evidence\outbox-v4-unit-tests.log
