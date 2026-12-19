param([switch]$Board,[string]$Take='', [switch]$Single,[switch]$North)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$engine=Join-Path $root 'tools\Godot_v4.5.1-stable_win64_console.exe'
$size = if($Board){'960x540'}else{'1920x1080'}
$hz = if($Single -or $Board){'24'}else{'48'}
$label = if($Board){'film-board'}elseif($Single){'film-single'}else{'film-master'}
if($Take){if($Take -notmatch '^[a-z,]+$'){throw 'Invalid take id'}; $label+='-'+$Take.Replace(',','-')}
$flags=@('--path','world','--windowed','--resolution',$size,'--disable-vsync','--fixed-fps',$hz,'--audio-driver','Dummy','--quit-after','7500','--script','res://film/Shoot.gd','--','--film')
if($North){$flags+='--north'; $label='north-'+$label}
if($Board){$flags+='--board'}
if($Single){$flags+='--single'}
if($Take){$flags+="--take=$Take"}
$log=Join-Path $root "checks\$label.log"
$err=Join-Path $root "checks\$label-error.log"
$p=Start-Process -FilePath $engine -ArgumentList $flags -WorkingDirectory $root -WindowStyle Hidden -PassThru -RedirectStandardError $err -RedirectStandardOutput $log
if(-not $p.WaitForExit(1800000)){throw "Check progress: $log"}
Get-Content -LiteralPath $log,$err
if($p.ExitCode -ne 0 -or !(Select-String -LiteralPath $log -SimpleMatch 'FILM OK' -Quiet) -or (Select-String -LiteralPath $err -Pattern 'ERROR:|SCRIPT ERROR' -Quiet)){throw 'Film render failed'}
