@echo off
REM Usage: batch_svg2pdf_flows.bat DIR_WITH_SVG
REM Converts every .svg in DIR to a same-named .pdf using svg2pdf.py next to this file.
REM Needs cairosvg (pip install cairosvg) or Inkscape; otherwise files are skipped.
set "SCRIPT_DIR=%~dp0"
set "FLOWS=%~1"
set "PY=%SCRIPT_DIR%svg2pdf.py"

if "%FLOWS%"=="" (
    echo Usage: %~nx0 DIR_WITH_SVG
    exit /b 1
)
if not exist "%FLOWS%" (
    echo Error: directory not found: %FLOWS%
    exit /b 1
)

echo Converting all .svg files in %FLOWS% to .pdf
for %%f in ("%FLOWS%\*.svg") do (
    echo Converting: %%~nxf
    python "%PY%" "%%f" 2>nul || echo   skipped: install cairosvg or Inkscape
)
echo Done. Files that were skipped need cairosvg or Inkscape.
