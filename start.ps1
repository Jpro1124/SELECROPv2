$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $projectPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $projectPython)) {
        if (Get-Command py -ErrorAction SilentlyContinue) {
            & py -3 -m venv .venv
        } else {
            & python -m venv .venv
        }
        if ($LASTEXITCODE -ne 0) { throw 'Could not create .venv. Install a supported Python version and retry.' }
    }
    & $projectPython -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed. Check Python compatibility and internet access, then retry.' }
    & $projectPython app.py
    if ($LASTEXITCODE -ne 0) { throw 'SELECROP did not start successfully. Read the server error above.' }
} finally {
    Pop-Location
}
