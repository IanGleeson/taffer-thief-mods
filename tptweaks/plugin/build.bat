@echo off
rem Builds tftweaks.dll (x64). The engine's tfe_api.h comes from Taffer's Engine's repository (TFE_REPO, default
rem ..\..\..\mods-src\_engine: the engine checkout beside this one).
setlocal
if "%TFE_REPO%"=="" set TFE_REPO=%~dp0..\..\..\mods-src\_engine
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
cd /d "%~dp0"
cl /nologo /O2 /W4 /WX /LD /I"%TFE_REPO%" tftweaks.c /Fe:tftweaks.dll /link /NOLOGO || exit /b 1
del tftweaks.obj tftweaks.exp tftweaks.lib 2>nul
