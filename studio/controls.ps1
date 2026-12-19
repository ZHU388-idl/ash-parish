param([string]$Log="controls",[string]$Size="1280x720")
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$exe=Join-Path $root 'tools\Godot_v4.5.1-stable_win64_console.exe'
$record=Join-Path $root "checks\$Log.log"
$errors=Join-Path $root "checks\$Log-error.log"
$proc=Start-Process -FilePath $exe -ArgumentList @('--path','world','--windowed','--resolution',$Size,'--audio-driver','Dummy','--quit-after','3500','--script','res://tests/controls.gd') -WorkingDirectory $root -WindowStyle Hidden -PassThru -RedirectStandardError $errors -RedirectStandardOutput $record
if(-not $proc.WaitForExit(90000)){throw "Test timeout; inspect $record"}
Get-Content $record,$errors
if ($proc.ExitCode -ne 0 -or !(Select-String -LiteralPath $record -SimpleMatch 'CONTROL TEST | failures=0' -Quiet) -or (Select-String -LiteralPath $errors -Pattern 'ERROR:|SCRIPT ERROR' -Quiet)) {exit 1}



