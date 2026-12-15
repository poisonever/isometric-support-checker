$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $projectRoot

$launcher = Get-Command py -ErrorAction SilentlyContinue
$python = Get-Command python -ErrorAction SilentlyContinue
if ($launcher) {
    & $launcher.Source -3 .\run.py
} elseif ($python) {
    & $python.Source .\run.py
} else {
    throw 'Python 3.10+ was not found. Install Python and run this script again.'
}
if ($LASTEXITCODE -ne 0) {
    throw "Local app launcher failed (exit code $LASTEXITCODE). See the error output above."
}