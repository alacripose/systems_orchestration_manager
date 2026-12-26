@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if errorlevel 1 (
  echo vcvars-failed
  exit /b 1
)
set SRC=F:\Documents\systems_orchestration_manager\lives\ruan\t-ruan-0057-llvm-install\orchestration-devkit
set TARGET=F:\agent_god_build\targets\office
set SCRATCH=F:\agent_god_build\targets\office\linker-scratch
if not exist "%SCRATCH%" mkdir "%SCRATCH%"
set CARGO_TARGET_DIR=%TARGET%
set TMP=%SCRATCH%
set TEMP=%SCRATCH%
set CARGO_PROFILE_RELEASE_DEBUG=0
set CARGO_PROFILE_RELEASE_STRIP=symbols
set CARGO_PROFILE_RELEASE_INCREMENTAL=false
cd /d "%SRC%"
echo start > "F:\Documents\systems_orchestration_manager\probes\T-RUAN-0108\build-live-door-t108.log"
echo target=%CARGO_TARGET_DIR% src=%SRC% >> "F:\Documents\systems_orchestration_manager\probes\T-RUAN-0108\build-live-door-t108.log"
cargo build --release --bin devkit-example --manifest-path "%SRC%\Cargo.toml" >> "F:\Documents\systems_orchestration_manager\probes\T-RUAN-0108\build-live-door-t108.log" 2>&1
set RC=%ERRORLEVEL%
echo exit=%RC% >> "F:\Documents\systems_orchestration_manager\probes\T-RUAN-0108\build-live-door-t108.log"
exit /b %RC%
