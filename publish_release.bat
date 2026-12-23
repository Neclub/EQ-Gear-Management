@echo off
setlocal EnableExtensions
cd /d "%~dp0"

REM Publish locally built EQGM-install-x.y.z.msi and EQGM-install-x.y.z.exe as a GitHub Release.
REM Chat "Publish new build" first updates version + docs and pushes to GitHub,
REM then runs this script. Do not build the installers before that source is on origin.
REM Pushing main no longer builds installers on GitHub Actions.

where gh >nul 2>&1
if errorlevel 1 (
  echo ERROR: GitHub CLI ^(gh^) is not on PATH. Install it and run gh auth login.
  exit /b 1
)

git diff --quiet --exit-code
if errorlevel 1 (
  echo ERROR: Uncommitted changes. Commit the version bump first, then publish.
  exit /b 1
)
git diff --cached --quiet --exit-code
if errorlevel 1 (
  echo ERROR: Staged but uncommitted changes. Commit first, then publish.
  exit /b 1
)

git status -sb | findstr /C:"ahead" >nul
if not errorlevel 1 (
  echo Pushing commits to origin so the release tag matches GitHub...
  git push origin HEAD
  if errorlevel 1 (
    echo ERROR: git push failed.
    exit /b 1
  )
)

echo.
echo Building local installers (MSI + EXE)...
call "%~dp0build_exe.bat"
if errorlevel 1 (
  echo ERROR: Local build failed.
  exit /b 1
)

for /f "delims=" %%V in ('py "%~dp0scripts\print_package_version.py"') do set "IP_VER=%%V"
set "OUT_MSI=%~dp0dist\EQGM-install-%IP_VER%.msi"
set "OUT_INSTALLER=%~dp0dist\EQGM-install-%IP_VER%.exe"
if not exist "%OUT_MSI%" (
  echo ERROR: Expected MSI installer was not created:
  echo   %OUT_MSI%
  exit /b 1
)
if not exist "%OUT_INSTALLER%" (
  echo ERROR: Expected EXE installer was not created:
  echo   %OUT_INSTALLER%
  exit /b 1
)

gh release view "v%IP_VER%" >nul 2>&1
if not errorlevel 1 (
  echo ERROR: GitHub Release v%IP_VER% already exists.
  exit /b 1
)

echo.
echo Creating GitHub Release v%IP_VER% from local MSI and EXE installers...
gh release create "v%IP_VER%" "%OUT_MSI%" "%OUT_INSTALLER%" --title "EQ Gear Management %IP_VER%" --generate-notes --latest
if errorlevel 1 (
  echo ERROR: gh release create failed.
  exit /b 1
)

echo.
echo Published https://github.com/Neclub/EQ-Gear-Management/releases/tag/v%IP_VER%
endlocal
exit /b 0
