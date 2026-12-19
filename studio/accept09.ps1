$ErrorActionPreference='Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$failed = @()
function Verify([string]$label){ if($LASTEXITCODE -ne 0){$script:failed += $label; Write-Warning "$label failed"} }
foreach ($r in @(@('validate_binary','validate-09'),@('verify_wood','wood-09'),@('audit_assets','audit-09'))) {
    & .\py.ps1 "studio\$($r[0]).py" *> "checks\$($r[1]).log"
    Verify $r[1]
    Get-Content "checks\$($r[1]).log" -Tail 3
}
if($failed.Count){throw "Data review failed: $failed"}
& .\studio\review.ps1 -Mode payloads -Import -Size 1600x900 -Log payloads-09
Verify 'payloads'
foreach ($r in @(@('960x540','controls-compact-09'),@('1600x900','controls-09'))) {
    & .\studio\controls.ps1 -Size $r[0] -Log $r[1] | Select-Object -Last 3
    Verify $r[1]
    if ($r[0] -eq '960x540') {
        Copy-Item checks\controls_04_map.png checks\map-compact-09.png
        Copy-Item checks\controls_01_start.png checks\start-compact-09.png
    }
}
foreach ($r in @(@('crossing','walk-crossing-09','crossing'),@('orchard','walk-orchard-09','orchard'),@('walk','walk-main-09','main'),@('granary','granary-cross-09','granary'),@('block','walk-block-09','block'))) {
    & .\studio\review.ps1 -Mode $r[0] -Size 1600x900 -Log $r[1]
    Verify $r[1]
    if ($LASTEXITCODE -eq 0) { & .\py.ps1 .\studio\route_board.py --route $r[2] --tag v09; Verify ('board-'+$r[2]) }
}
& .\studio\review.ps1 -Mode grove -Size 1920x1080 -Log grove-09
Verify 'grove'
& .\studio\review.ps1 -Mode route -Size 1920x1080 -Log survey-09
Verify 'survey'

if($failed.Count){throw "Review failed: $failed"}
Write-Output 'All review runs finished.'
