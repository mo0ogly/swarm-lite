# Offline, synthetic-only Swarm-Lite campaign. Compatible with Windows PowerShell 5.1 and PowerShell 7.
[CmdletBinding()]
param(
    [ValidateSet('admission', 'continuity', 'all')]
    [string] $Campaign = 'all',

    [switch] $Json
)

$ErrorActionPreference = 'Stop'
# Retain the Python program's own exit code even if the caller changed the PS7 preference.
$PSNativeCommandUseErrorActionPreference = $false

$root = [System.IO.Directory]::GetParent($PSScriptRoot).FullName
$entry = Join-Path (Join-Path $root 'examples') 'retex_campaign.py'
if (-not (Test-Path -LiteralPath $entry -PathType Leaf)) {
    [Console]::Error.WriteLine('Swarm-Lite campaign entry point not found: ' + $entry)
    exit 1
}

$python = $null
$prefix = @()
foreach ($name in @('python', 'python3', 'py')) {
    $cmd = Get-Command -Name $name -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($null -eq $cmd) { continue }

    $candidatePrefix = @()
    if ($name -eq 'py') { $candidatePrefix = @('-3') }
    try {
        # The launcher can exist even if no compatible Python interpreter is installed.
        & $cmd.Source @candidatePrefix -B -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' *> $null
        if ($LASTEXITCODE -eq 0) {
            $python = $cmd.Source
            $prefix = $candidatePrefix
            break
        }
    }
    catch {
        # Try the next executable only when probing Python itself fails.
        continue
    }
}
if ($null -eq $python) {
    [Console]::Error.WriteLine('Python 3.10 or later not found. Tried python, python3, and py -3.')
    exit 127
}

$demoArgs = @('-B', $entry, '--campaign', $Campaign.ToLowerInvariant())
if ($Json) { $demoArgs += '--json' }
& $python @prefix @demoArgs
exit $LASTEXITCODE
