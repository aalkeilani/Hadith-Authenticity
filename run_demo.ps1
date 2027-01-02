# Hadith Explorer - one-command launch (Windows PowerShell 5+ / PowerShell 7).
#
#   .\run_demo.ps1                 build the index if needed, start the server, open the browser
#   .\run_demo.ps1 -Rebuild        rebuild the index first (after `git pull`)
#   .\run_demo.ps1 -Port 9000      use another port (default 8765; the next free one is taken if busy)
#   .\run_demo.ps1 -NoBrowser      do not open a browser window
#   .\run_demo.ps1 -Check          prepare everything, run the tests, do not start the server
#
# If PowerShell refuses to run scripts:  powershell -ExecutionPolicy Bypass -File .\run_demo.ps1
#
# A light checkout is enough (about 300 MB instead of 3 GB):
#   git clone --filter=blob:none --sparse -b claude/eloquent-fermi-z300ek https://github.com/aalkeilani/Hadith-Authenticity.git hadith-demo
#   cd hadith-demo; .\run_demo.ps1
# The script adds the folders the demo needs to the sparse checkout by itself.
# Read-only: it never writes under data\.
param([int]$Port = 8765, [switch]$Rebuild, [switch]$NoBrowser, [switch]$Check)
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

# 1. Python 3.9 or newer
$py = $null
foreach ($c in @("py", "python", "python3")) {
    if (Get-Command $c -ErrorAction SilentlyContinue) {
        & $c -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>$null
        if ($LASTEXITCODE -eq 0) { $py = $c; break }
    }
}
if (-not $py) {
    Write-Host "Python 3.9 or newer is required and was not found." -ForegroundColor Red
    Write-Host "Install it from https://www.python.org/downloads/ (tick 'Add python.exe to PATH') and run this script again."
    exit 1
}
Write-Host ("Python: " + (& $py -c "import sys; print(sys.version.split()[0])") + " ($py)")

# 2. The folders the demo reads. In a sparse checkout, add any that are missing.
$need = @("explorer", "tests", "tools", "data/canonical", "data/units", "docs/proposals/bukhari", "docs/proposals/muslim", "docs/proposals/abudawud", "docs/proposals/tirmidhi", "docs/proposals/nasai", "docs/proposals/ibnmajah", "docs/proposals/ibn_hibban", "docs/proposals/ahmad", "docs/proposals/darimi", "docs/proposals/ibn_khuzayma", "docs/proposals/muwatta", "docs/proposals/unit_texts", "docs/proposals/clusters")
$missing = @($need | Where-Object { -not (Test-Path $_) })
if ($missing.Count -gt 0) {
    $sparse = (& git config --get core.sparseCheckout 2>$null)
    if ($sparse -eq "true") {
        Write-Host ("Adding to the sparse checkout: " + ($missing -join " ") + " (downloads about 300 MB the first time)")
        & git sparse-checkout add @missing
    }
    foreach ($d in @("explorer", "data/canonical", "data/units")) {
        if (-not (Test-Path $d)) {
            Write-Host "Missing folder: $d" -ForegroundColor Red
            Write-Host ("Run: git sparse-checkout add " + ($need -join " "))
            exit 1
        }
    }
}

# 3. Index: build when missing, when asked, or when its inputs are newer.
$db = "explorer/explorer.db"
$build = $Rebuild -or -not (Test-Path $db)
if (-not $build) {
    $dbTime = (Get-Item $db).LastWriteTimeUtc
    $recut = @(Get-ChildItem "docs/proposals/*/*_recut_units.jsonl" -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })
    foreach ($f in @("explorer/build_index.py", "explorer/calibration.py", "explorer/recut_panel.py", "explorer/chapter_panel.py", "explorer/cluster_panel.py", "explorer/companion_panel.py", "data/canonical/six_books_fused_v61.json", "docs/proposals/bukhari/bukhari_v2_chains.json", "docs/proposals/unit_texts/unit_texts.jsonl", "docs/proposals/clusters/clusters_candidate.jsonl", "docs/proposals/companion_flag_rows.jsonl", "explorer/wrong_panel.py", "docs/proposals/wrong_bindings_units.jsonl", "docs/proposals/namesake_bindings_units.jsonl", "docs/proposals/kin_words_units.jsonl", "docs/proposals/no_name_units.jsonl", "docs/proposals/grandfather_links_units.jsonl", "docs/proposals/phrase_links_units.jsonl", "docs/proposals/by_name_links_units.jsonl", "docs/proposals/unnamed_rows_units.jsonl", "docs/proposals/given_names_units.jsonl", "docs/proposals/famous_links_units.jsonl", "docs/proposals/two_man_links_units.jsonl", "docs/proposals/skipped_father_units.jsonl", "docs/proposals/namesakes_main.json", "docs/proposals/namesakes_main_marks.jsonl", "explorer/unnamed_panel.py", "docs/proposals/unnamed_rows_notes.jsonl", "explorer/short_panel.py", "docs/proposals/short_chains_units.jsonl", "explorer/middle_panel.py", "docs/proposals/middle_names_units.jsonl", "explorer/misread_panel.py", "docs/proposals/negated_readings_rows.jsonl", "docs/proposals/negated_readings_about.tsv", "docs/proposals/negated_books_rows.jsonl", "docs/proposals/wrong_critic_rows.jsonl", "explorer/merged_panel.py", "docs/proposals/merged_biographies_rows.jsonl", "docs/proposals/merged_biographies_companions.jsonl", "docs/proposals/merged_biographies_no_verdict.tsv", "explorer/no_verdict_panel.py", "docs/proposals/no_verdict_words_rows.jsonl", "explorer/critic_panel.py", "docs/proposals/critic_names_rows.jsonl") + $recut) {
        if ((Test-Path $f) -and ((Get-Item $f).LastWriteTimeUtc -gt $dbTime)) { $build = $true; Write-Host "Index is older than $f"; break }
    }
}
if ($build) {
    Write-Host "Building the index (about 10 seconds) ..."
    & $py explorer/build_index.py | Select-Object -Last 1
    if ($LASTEXITCODE -ne 0) { exit 1 }
}

if ($Check) {
    Write-Host "Running the tests ..."
    & $py -m unittest discover -s tests
    if ($LASTEXITCODE -ne 0) { exit 1 }
    Write-Host "Ready. Start the demo with .\run_demo.ps1"
    exit 0
}

# 4. A free port, then the server; open the browser once it answers.
$free = $null
foreach ($p in $Port..($Port + 19)) {
    $l = New-Object System.Net.Sockets.TcpListener ([System.Net.IPAddress]::Loopback, $p)
    try { $l.Start(); $l.Stop(); $free = $p; break } catch { }
}
if (-not $free) { Write-Host "No free port near $Port" -ForegroundColor Red; exit 1 }
$url = "http://127.0.0.1:$free"
$server = Start-Process -FilePath $py -ArgumentList @("explorer/serve.py", "--port", "$free") -NoNewWindow -PassThru
try {
    $up = $false
    foreach ($i in 1..100) {
        try { Invoke-WebRequest -Uri "$url/api/overview" -UseBasicParsing -TimeoutSec 2 | Out-Null; $up = $true; break }
        catch { Start-Sleep -Milliseconds 200 }
    }
    if (-not $up) { throw "the server did not start" }
    Write-Host "Hadith Explorer is running at $url  (Ctrl+C to stop)"
    if (-not $NoBrowser) { Start-Process $url }
    $server.WaitForExit()
}
finally {
    if ($server -and -not $server.HasExited) { $server.Kill() }
}
