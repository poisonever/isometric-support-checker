$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $projectRoot
$venvPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (!(Test-Path -LiteralPath $venvPython)) {
    $launcher = Get-Command py -ErrorAction SilentlyContinue
    $python = Get-Command python -ErrorAction SilentlyContinue
    if ($launcher) { Write-Host 'Creating .venv with the Python launcher...'; & $launcher.Source -3 -m venv .venv }
    elseif ($python) { Write-Host 'Creating .venv with python...'; & $python.Source -m venv .venv }
    else { throw 'Python 3 is not on PATH. Install Python 3.10+ and enable the Python launcher or add python.exe to PATH, then run this script again.' }
    if ($LASTEXITCODE -ne 0) { throw "Virtual environment creation failed (exit code $LASTEXITCODE)." }
}
if (!(Test-Path -LiteralPath $venvPython)) { throw 'The virtual environment Python executable was not created.' }
$versionText = & $venvPython -c "import sys; print('%s.%s' % sys.version_info[:2])"
if ($LASTEXITCODE -ne 0) { throw 'Could not read the virtual environment Python version.' }
$version = [version]$versionText
if ($version -lt [version]'3.10') { throw "Python 3.10+ is required; found $versionText. Remove .venv and recreate it with a newer Python." }
$env:STREAMLIT_BROWSER_GATHER_USAGE_STATS = 'false'
Write-Host 'Installing dependencies from requirements.txt...'
& $venvPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed (exit code $LASTEXITCODE). See the pip output above." }
Write-Host 'Starting the app on localhost. Press Ctrl+C to stop.'
& $venvPython -m streamlit run .\app.py --server.address 127.0.0.1
if ($LASTEXITCODE -ne 0) { throw "Streamlit exited with code $LASTEXITCODE. See the error output above." }