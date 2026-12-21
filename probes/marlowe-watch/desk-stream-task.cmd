@echo off
set "DESK_TLS=1"
set "DESK_TLS_ADDR=192.168.0.2"
set "DESK_TLS_PORT=8842"
cd /d F:\Documents\systems_orchestration_manager
F:\Documents\systems_orchestration_manager\orchestration-devkit\target\release\devkit-example.exe stream 8742 30000 >> F:\Documents\systems_orchestration_manager\logs\servers\desk-stream-task.log 2>&1
