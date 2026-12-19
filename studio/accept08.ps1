$ErrorActionPreference='Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$failed = @()
function Verify([string]$label){ if($LASTEXITCODE -ne 0){$script:failed += $label; Write-Warning "$label failed"} }
& .\py.ps1 .\studio\mapgen.py
Verify 'mapgen'
& .\studio\review.ps1 -Mode payloads -Import -Size 1600x900 -Log payloads-08
Verify 'payloads'
foreach ($r in @(@('960x540','controls-compact-08'),@('1600x900','controls-08'))) {
    & .\studio\controls.ps1 -Size $r[0] -Log $r[1] | Select-Object -Last 3
    Verify $r[1]
    if ($r[0] -eq '960x540') {
        Copy-Item checks\controls_04_map.png checks\map-compact-08.png
        Copy-Item checks\controls_01_start.png checks\start-compact-08.png
    }
}
foreach ($r in @(@('orchard','walk-orchard-08','orchard'),@('walk','walk-main-08','main'),@('granary','granary-cross-08','granary'),@('block','walk-block-08','block'))) {
    & .\studio\review.ps1 -Mode $r[0] -Size 1600x900 -Log $r[1]
    Verify $r[1]
    if ($LASTEXITCODE -eq 0) { & .\py.ps1 .\studio\route_board.py --route $r[2] --tag v08; Verify ('board-'+$r[2]) }
}
& .\studio\review.ps1 -Mode grove -Size 1920x1080 -Log grove-08
Verify 'grove'
& .\studio\review.ps1 -Mode route -Size 1920x1080 -Log survey-08
Verify 'survey'
& .\py.ps1 .\studio\wood_board.py
Verify 'wood_board'
if($failed.Count){throw "Review failed: $failed"}
Write-Output 'All review runs finished.'
