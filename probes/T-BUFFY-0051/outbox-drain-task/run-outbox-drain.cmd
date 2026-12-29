@echo off
setlocal
set "ROOT=F:\Documents\systems_orchestration_manager"
set "DOOR=%ROOT%\orchestration-devkit\target\release\devkit-example.exe"
set "TICKET=T-BUFFY-0051 agents=blake3:0210e42ce21c6458ccc72cbefa5363e1d062f8fb44a751d1509b18a791632f71@systems_orchestration_manager"
set "LOG=%ROOT%\logs\records\outbox-drain-task.log"
cd /d "%ROOT%"
echo [%DATE% %TIME%] start >> "%LOG%"
"%DOOR%" outbox --drain-when-quiet --max-batches 1 --ticket "%TICKET%" >> "%LOG%" 2>&1
set "RC=%ERRORLEVEL%"
echo [%DATE% %TIME%] exit=%RC% >> "%LOG%"
exit /b %RC%
