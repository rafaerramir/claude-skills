#Requires -Version 5.1
<#
.SYNOPSIS
    Install the local llm-council fork used by the council-cascade skill.

.DESCRIPTION
    Clones karpathy/llm-council at UPSTREAM_COMMIT into -Dir, applies llm-council.patch (members run on the
    codex and claude CLIs instead of OpenRouter), adds council_cli.py and start.ps1, then creates .venv and
    installs the Python and frontend dependencies. Needs git, Python 3.10+, Node 20+.
    Then sign in once: `codex login` (ChatGPT plan) and `claude auth login` (Claude plan).
#>
[CmdletBinding()]
param(
    [string] $Dir = (Join-Path $env:USERPROFILE 'tools\llm-council'),
    [switch] $SkipFrontend
)

$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$commit = (Get-Content (Join-Path $here 'UPSTREAM_COMMIT') -TotalCount 1).Trim()

if (Test-Path $Dir) { throw "$Dir already exists; remove or rename it first." }
git clone --quiet https://github.com/karpathy/llm-council $Dir
if ($LASTEXITCODE -ne 0) { throw 'git clone failed' }
git -C $Dir checkout --quiet $commit
git -C $Dir apply (Join-Path $here 'llm-council.patch')
if ($LASTEXITCODE -ne 0) { throw 'patch did not apply' }
Copy-Item (Join-Path $here 'council_cli.py'), (Join-Path $here 'start.ps1') $Dir

python -m venv (Join-Path $Dir '.venv')
& (Join-Path $Dir '.venv\Scripts\python.exe') -m pip install --quiet --disable-pip-version-check `
    'fastapi>=0.115.0' 'uvicorn[standard]>=0.32.0' 'python-dotenv>=1.0.0' 'httpx>=0.27.0' 'pydantic>=2.9.0'
if ($LASTEXITCODE -ne 0) { throw 'pip install failed' }

if (-not $SkipFrontend) {
    Push-Location (Join-Path $Dir 'frontend')
    try { npm ci --no-audit --no-fund --loglevel=error } finally { Pop-Location }
}

if (-not (Get-Command codex -ErrorAction SilentlyContinue)) {
    Write-Warning 'Codex CLI missing: npm i -g @openai/codex  then  codex login'
}
Write-Host "llm-council ready in $Dir"
