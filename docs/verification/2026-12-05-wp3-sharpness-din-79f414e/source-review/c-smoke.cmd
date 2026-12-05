@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\Common7\Tools\VsDevCmd.bat" -arch=x64 -host_arch=x64
if errorlevel 1 exit /b %errorlevel%
set "PATH=<WORK_DIR>\target-check\release;%PATH%"
cl /nologo /W3 /I"<WORK_DIR>\repo\soneflow-ffi\include" "<WORK_DIR>\repo\soneflow-ffi\tests\smoke.c" /Fo"<WORK_DIR>\tmp\smoke.obj" /Fe"<WORK_DIR>\tmp\smoke.exe" /link /LIBPATH:"<WORK_DIR>\target-check\release" soneflow_ffi.dll.lib
if errorlevel 1 exit /b %errorlevel%
"<WORK_DIR>\tmp\smoke.exe"
if errorlevel 1 exit /b %errorlevel%
cl /nologo /W3 /I"<WORK_DIR>\repo\soneflow-ffi\include" "<WORK_DIR>\repo\soneflow-ffi\tests\quality_v1_smoke.c" /Fo"<WORK_DIR>\tmp\quality_v1_smoke.obj" /Fe"<WORK_DIR>\tmp\quality_v1_smoke.exe" /link /LIBPATH:"<WORK_DIR>\target-check\release" soneflow_ffi.dll.lib
if errorlevel 1 exit /b %errorlevel%
"<WORK_DIR>\tmp\quality_v1_smoke.exe"
if errorlevel 1 exit /b %errorlevel%
