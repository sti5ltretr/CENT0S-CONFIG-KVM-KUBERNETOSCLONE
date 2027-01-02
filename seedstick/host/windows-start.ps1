# Start Seedstick on Windows. Does not install anything onto the PC.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) {
  $Python = Get-Command py -ErrorAction SilentlyContinue
}
if (-not $Python) {
  Write-Error "Python 3 is required. Install it from https://www.python.org/downloads/windows/ and reopen the terminal."
}
& $Python.Source (Join-Path $Root "seedstick.py") @args
exit $LASTEXITCODE
