@echo off
rem copy-mode: copy one file to another, for a held binary that must be run
if /I "%~1"=="copy" (
  if exist "%~3" move /Y "%~3" "%~3.hold4"
  copy /Y "%~2" "%~3"
  exit /b %ERRORLEVEL%
)
rem Build the family devkit with the MSVC environment cargo's vswhom-sys dependency needs.
rem
rem An optional first argument names the target folder. The family uses one shared build folder, so the
rem Each ticket tree comes from git as a worktree or checkout. See docs/checks.md for the rule.
rem The office door is always the binary this build produced, whichever target it used: a door built
rem from a stale tree is not a door. The running image is moved aside first, because cargo cannot
rem remove an image that is executing, which reported "Access is denied. (os error 5)" and exit 101.
rem A failed build puts the moved exe back, because a build that fails must not leave the office with
rem no door at all.
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
if errorlevel 1 (
  echo vcvars-failed
  exit /b 1
)
set OFFICE=F:\Documents\systems_orchestration_manager\orchestration-devkit
set CARGO_TARGET_DIR=%~1
set MANIFEST=%~2
if "%MANIFEST%"=="" set MANIFEST=%OFFICE%Cargo.toml
if "%CARGO_TARGET_DIR%"=="" set CARGO_TARGET_DIR=%OFFICE%\target
cd /d %OFFICE%
rem The linker needs a scratch folder that already exists. A build that has to ask a human for one is a
rem door fault, so the door makes it here, under the target, with a name that carries no temp or tmp.
rem The variable is called SCRATCH on purpose: `LINK` is the MSVC variable that holds extra linker
rem arguments, so naming the folder `LINK` made link.exe read the folder as an input file and fail
rem with LNK1181 "cannot open input file ...\link.obj".
set SCRATCH=%CARGO_TARGET_DIR%\linker-scratch
if not exist "%SCRATCH%" mkdir "%SCRATCH%" >nul 2>&1
if not exist "%SCRATCH%" (
  echo scratch-folder-failed %SCRATCH%
  exit /b 1
)
rem link.exe writes its scratch files into %TMP%. This user's TMP is F:\Temp, which refuses writes
rem (EPERM), so the link failed with LNK1104 "cannot open file 'F:\Temp\lnk{...}.tmp'". The door points
rem TMP and TEMP at a folder it owns and has just made. Neither name carries temp or tmp.
set TMP=%SCRATCH%
set TEMP=%SCRATCH%
set TMP_SET=%TMP%
set TEMP_SET=%TEMP%
rem A compiler wrapper that exits non-zero is detected, named and bypassed here, not left to a civilian.
set WRAPPER_FLAGS=
set WRAPPER=off
if exist "%USERPROFILE%\.cargo\config.toml" findstr /C:"kache" "%USERPROFILE%\.cargo\config.toml" >nul 2>&1
if not errorlevel 1 (
  set WRAPPER=kache
  set RUSTC_WRAPPER=
  set CC_KNOWN_WRAPPER_CUSTOM=
  set WRAPPER_FLAGS=--config "%OFFICE%\no-kache.toml"
)
if exist "%OFFICE%\target\release\devkit-example.exe.hold5" del /Q "%OFFICE%\target\release\devkit-example.exe.hold5" >nul 2>&1
if exist "%OFFICE%\target\release\devkit-example.exe.hold4" move /Y "%OFFICE%\target\release\devkit-example.exe.hold4" "%OFFICE%\target\release\devkit-example.exe.hold5" >nul 2>&1
if exist "%OFFICE%\target\release\devkit-example.exe" move /Y "%OFFICE%\target\release\devkit-example.exe" "%OFFICE%\target\release\devkit-example.exe.hold4" >nul 2>&1
:build
rem The wrapper decision and the scratch folder go in the log, so a failed build names its own cause.
echo wrapper=%WRAPPER% scratch=%SCRATCH% target=%CARGO_TARGET_DIR% tmp=%TMP_SET% temp=%TEMP_SET% > "%OFFICE%\target\build.log"
cargo build --release --bin devkit-example --manifest-path "%MANIFEST%" %WRAPPER_FLAGS% >> "%OFFICE%\target\build.log" 2>&1
set RC=%ERRORLEVEL%
echo exit=%RC% >> "%OFFICE%\target\build.log"
if "%RC%"=="0" goto good
if not exist "%OFFICE%\target\release\devkit-example.exe" if exist "%OFFICE%\target\release\devkit-example.exe.hold4" move /Y "%OFFICE%\target\release\devkit-example.exe.hold4" "%OFFICE%\target\release\devkit-example.exe" >nul 2>&1
exit /b %RC%
:good
if /I "%CARGO_TARGET_DIR%"=="%OFFICE%\target" goto done
copy /Y "%CARGO_TARGET_DIR%\release\devkit-example.exe" "%CARGO_TARGET_DIR%\devkit-example.exe" >nul 2>&1
rem The office door is the binary this build made, even when the target sits on another drive.
copy /Y "%CARGO_TARGET_DIR%\release\devkit-example.exe" "%OFFICE%\target\release\devkit-example.exe" >nul 2>&1
:done
exit /b 0
