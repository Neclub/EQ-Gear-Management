@echo off
setlocal
cd /d "%~dp0"
if /I "%~1"=="/?" goto :help
if /I "%~1"=="-h" goto :help
if /I "%~1"=="--help" goto :help
py -3 -c "import inventory_parser" 2>nul
if errorlevel 1 (
  echo Installing package...
  py -3 -m pip install -e . 1>nul 2>nul
  if errorlevel 1 (
    echo pip install failed. Run: py -3 -m pip install -e .
    exit /b 1
  )
)
py -3 scripts\scrape_all_raid_expansions.py %*
exit /b %ERRORLEVEL%

:help
echo Scrapes EQ Resource into AppData + EQGM-Web cache_export/
echo.
echo Icons are packaged as item_icons\^<id//1000^>\^<id^>.png ^(GitHub ~1000 files/dir^).
echo.
echo Common flags:
echo   --push-eqgm-web     Commit+push cache/ to Neclub/EQGM-Web after export
echo   --eqgm-web-dir DIR  Local EQGM-Web clone ^(default: sibling EQGM_Web^)
echo   --no-export-cache   Skip writing cache_export/
echo   --only nos,tob      Limit expansions
echo.
echo Example:
echo   scrape_all_raid_expansions.bat --push-eqgm-web
exit /b 0
