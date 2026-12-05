@echo off
REM Double-click this to open the SWF player.
REM
REM It opens the player on this project's input folder, and the player shows its file list so a
REM movie can be chosen with the mouse.
REM
REM Drag a .swf onto this file to open that one directly.
REM
REM Why this exists as well as swf-player.exe: an .exe in a project root is not a launcher, it is
REM a file you have to find. This is the thing to click.

setlocal
set "HERE=%~dp0"
set "PLAYER=%HERE%swf-player.exe"

if not exist "%PLAYER%" (
    echo.
    echo   The player is not built yet.
    echo   Expected: %PLAYER%
    echo.
    pause
    exit /b 2
)

if "%~1"=="" (
    start "" "%PLAYER%" "%HERE%input"
) else (
    start "" "%PLAYER%" "%~1"
)

exit /b 0
