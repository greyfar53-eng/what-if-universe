$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Need-Command($Command, $Package) {
    if (-not (Get-Command $Command -ErrorAction SilentlyContinue)) {
        if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
            throw "Install $Package, then reopen PowerShell and run this script again."
        }
        winget install --id $Package --exact --source winget --accept-package-agreements --accept-source-agreements
        if ($LASTEXITCODE -ne 0) { throw "Installation failed for $Package" }
        $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
    }
}
Need-Command git Git.Git
Need-Command gh GitHub.cli
if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    Need-Command py Python.Python.3.12
}
if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw 'Reopen PowerShell after Python installation and rerun setup_windows.ps1.'
}
py -3 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw 'Python environment setup failed.' }
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
& .\.venv\Scripts\python.exe deploy_windows.py
if ($LASTEXITCODE -ne 0) { throw 'Setup stopped. Read the message above before retrying.' }
