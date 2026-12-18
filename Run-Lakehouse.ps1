#requires -Version 5.1
param([switch]$Test, [switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if ($Test) {
        & py -3.12 -B -m unittest -v test_lake
        if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
    } else {
        $result = & py -3.12 -B lake.py
        if ($LASTEXITCODE -ne 0) { throw 'Snapshot failed' }
        $result
        if (!$NoBrowser) { Invoke-Item -LiteralPath (Join-Path $result[-1] 'Dashboard.html') }
    }
} finally { Pop-Location }
