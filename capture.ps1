$root=$PSScriptRoot
$engine=Join-Path $root 'tools\Godot_v4.5.1-stable_win64.exe'
$params=@('--path','world','--windowed','--resolution','1440x810','--position','0,0','--audio-driver','Dummy','--log-file',(Join-Path $root 'checks\engine.log'))+$args
$proc=Start-Process -FilePath $engine -ArgumentList $params -WorkingDirectory $root -WindowStyle Hidden -PassThru -RedirectStandardError checks\err.txt -RedirectStandardOutput checks\out.txt
if (-not $proc.WaitForExit(300000)){Write-Output 'Capture still running'; return}
Write-Output $proc.ExitCode; Get-Content checks\err.txt,checks\out.txt -Tail 95
