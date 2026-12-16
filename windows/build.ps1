$ErrorActionPreference = "Stop"
Set-Location "$PSScriptRoot\.."
python -m PyInstaller --clean --noconfirm --onedir --name SentinelAI --add-data "ui;ui" --collect-all reportlab --collect-all uvicorn app.py
if ($LASTEXITCODE) { throw "Freezing failed" }
& "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe" windows\setup.iss
if ($LASTEXITCODE) { throw "Installer compile failed" }
Get-FileHash dist\SentinelAI-Preview.exe
