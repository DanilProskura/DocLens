@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" start.py
  goto end
)
if not exist "..\..\work\gpt\streamlit" goto setup
set /p RUNTIME=<"%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\selected-framework"
if not exist "%RUNTIME%\dependencies\python\python.exe" goto setup
set "PYTHONPATH=%CD%\..\..\work\alt;%CD%\..\..\work\lib;%CD%\..\..\work\ml;%CD%\..\..\work\gpt"
set "EASYOCR_MODULE_PATH=%CD%\..\..\work\ocr"
set "HF_HOME=%CD%\..\..\work\hf"
set "HF_HUB_OFFLINE=1"
"%RUNTIME%\dependencies\python\python.exe" -X utf8 start.py
goto end
:setup
echo Follow the setup instructions in README.md.
:end
pause

