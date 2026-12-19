$ErrorActionPreference='Stop'
$env:PYTHONPATH = "$PSScriptRoot\tools\lib"
$env:PYTHONUTF8='1'
$python=Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    $python = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
    if (-not (Test-Path -LiteralPath $python)) { $python = 'python' }
}
foreach ($folder in 'cache','checks','gallery','world\geometry') {
    [System.IO.Directory]::CreateDirectory((Join-Path $PSScriptRoot $folder)) | Out-Null
}
& $python @args
exit $LASTEXITCODE
