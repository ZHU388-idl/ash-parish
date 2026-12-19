param([string]$Mode='route',[string]$Size='1280x720',[string]$Log='preview',[switch]$Import)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$engine=Join-Path $root 'tools\Godot_v4.5.1-stable_win64_console.exe'
if($Import){
    & $engine --headless --path world --import *> checks\import-last.log
    if($LASTEXITCODE -ne 0 -or (Select-String -Pattern 'ERROR:|SCRIPT ERROR' -Path checks\import-last.log -Quiet)){Get-Content checks\import-last.log -Tail 28;exit 1}
}
$flags=@('--path','world','--windowed','--resolution',$Size,'--disable-vsync','--audio-driver','Dummy','--quit-after','2400')
if ($Mode -in @('walk','quick','loop','granary-quick','granary','block','block-quick','orchard','orchard-quick','crossing','crossing-quick')) {$flags+=@('--fixed-fps','10')}
switch ($Mode){
    'route' {$flags+=@('--','--capture-route')}
    'crossing' {$flags+=@('--','--walk-test','--walk-crossing')}
    'crossing-quick' {$flags+=@('--','--walk-test','--walk-crossing','--no-photos')}
    'north' {$flags+=@('--','--capture-route','--north')}
    'grove' {$flags+=@('--','--capture-route','--grove')}
    'payloads' {$flags+=@('--','--capture-once','--verify-payloads')}
    'first' {$flags+=@('--','--capture-once')}
    'quick' {$flags+=@('--','--walk-test','--no-photos')}
    'walk' {$flags+=@('--','--walk-test')}
    'loop' {$flags+=@('--','--walk-test')}
    'granary-quick' {$flags+=@('--','--walk-test','--walk-granary','--no-photos')}
    'orchard-quick' {$flags+=@('--','--walk-test','--walk-orchard','--no-photos')}
    'orchard' {$flags+=@('--','--walk-test','--walk-orchard')}
    'block-quick' {$flags+=@('--','--walk-test','--walk-block','--no-photos')}
    'block' {$flags+=@('--','--walk-test','--walk-block')}
    'granary' {$flags+=@('--','--walk-test','--walk-granary')}
    default {throw 'Unknown mode'}
}
$record=Join-Path $root "checks\$Log.log"
$proc=Start-Process -FilePath $engine -ArgumentList $flags -WorkingDirectory $root -WindowStyle Hidden -PassThru -RedirectStandardError "checks\$Log-error.log" -RedirectStandardOutput $record
if(-not $proc.WaitForExit(180000)){throw "Godot still working, check $record"}
Get-Content -LiteralPath $record -Tail 4
$errors=Get-Content -LiteralPath "checks\$Log-error.log"; if($errors){$errors | Select-Object -Last 18}
if($proc.ExitCode -ne 0 -or $errors -match 'ERROR:|SCRIPT ERROR' -or (Select-String -LiteralPath $record -Pattern 'ERROR:|SCRIPT ERROR' -Quiet)){exit 1}
if ($Mode -in @('walk','quick','loop','granary-quick','granary','block','block-quick','orchard','orchard-quick','crossing','crossing-quick') -and -not (Select-String -LiteralPath $record -Pattern 'Walk test PASS:' -Quiet)) {exit 1}
