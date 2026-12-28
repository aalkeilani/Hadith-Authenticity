param([string[]]$Specs)
# each spec: tag=RULES=SEED ; RULES 'default' leaves G12_RULES unset; starts graph_rebuild_g12.py here
$g = Split-Path -Parent $MyInvocation.MyCommand.Path
foreach ($s in $Specs) {
    $parts = $s.Split('=')
    $env:PYTHONHASHSEED = $parts[2]
    $env:G12_TAG = $parts[0]
    if ($parts[1] -eq 'default') { Remove-Item Env:G12_RULES -ErrorAction SilentlyContinue } else { $env:G12_RULES = $parts[1] }
    $p = Start-Process -FilePath python -ArgumentList '-X', 'utf8', 'graph_rebuild_g12.py' -WorkingDirectory $g -RedirectStandardOutput "$g\run_$($parts[0]).log" -RedirectStandardError "$g\run_$($parts[0]).err" -WindowStyle Hidden -PassThru
    Write-Output "$($parts[0]) pid $($p.Id) rules $($parts[1]) seed $($parts[2])"
}
Remove-Item Env:G12_RULES, Env:G12_TAG, Env:PYTHONHASHSEED -ErrorAction SilentlyContinue
