#Requires -Version 5.1
<#
.SYNOPSIS
    Link this repo's skills into Claude Code on this PC.

.DESCRIPTION
    Each folder under skills\ becomes a directory junction at ~\.claude\skills\<name>, so editing the repo
    edits the live skill. An existing real folder with the same name is moved to
    ~\.claude\skills-backup\<timestamp>\ first (never deleted). Junctions need no admin rights.

    USIPDIP-only skills (usipdip-* except usipdip-continue) get no junction: they live as copies in the project.

    -Project <path> also copies projects\usipdip\commands\*.md into <path>\.claude\commands and the USIPDIP-only
    skills into <path>\.claude\skills (copies, not links: the project lives in OneDrive, which does not follow
    junctions reliably).

    -LlmCouncil also runs tools\llm-council\setup.ps1.

.EXAMPLE
    .\install.ps1
    .\install.ps1 -Project "C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform" -LlmCouncil
#>
[CmdletBinding()]
param(
    [string] $Project,
    [switch] $LlmCouncil
)

$ErrorActionPreference = 'Stop'
$repo = $PSScriptRoot
$target = Join-Path $env:USERPROFILE '.claude\skills'
$backup = Join-Path $env:USERPROFILE ('.claude\skills-backup\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Force $target | Out-Null

# USIPDIP-only skills live as copies in the project's .claude\skills (tracked in git, so cloud sessions get them).
# A user-level junction too would load every one of them twice (15 Oct 2026), so they get no junction here.
# usipdip-continue stays user-level: its triggers work from any folder.
function Test-ProjectSkill([string] $name) { $name -like 'usipdip-*' -and $name -ne 'usipdip-continue' }

foreach ($skill in Get-ChildItem (Join-Path $repo 'skills') -Directory) {
    $link = Join-Path $target $skill.Name
    $existing = Get-Item -LiteralPath $link -Force -ErrorAction SilentlyContinue
    if (Test-ProjectSkill $skill.Name) {
        if ($existing -and $existing.LinkType) {
            [System.IO.Directory]::Delete($link)   # the link only, never its target
            Write-Host "unlinked $($skill.Name) (project skill)"
        }
        continue
    }
    if ($existing -and $existing.LinkType -eq 'Junction' -and $existing.Target -contains $skill.FullName) {
        Write-Host "ok      $($skill.Name)"
        continue
    }
    if ($existing -and $existing.LinkType) {
        # A link pointing elsewhere: remove the link only, never its target
        [System.IO.Directory]::Delete($link)
    }
    elseif ($existing) {
        New-Item -ItemType Directory -Force $backup | Out-Null
        Move-Item -LiteralPath $link -Destination (Join-Path $backup $skill.Name)
        Write-Host "backup  $($skill.Name) -> $backup"
    }
    New-Item -ItemType Junction -Path $link -Target $skill.FullName | Out-Null
    Write-Host "linked  $($skill.Name)"
}

if ($Project) {
    $commands = Join-Path $Project '.claude\commands'
    New-Item -ItemType Directory -Force $commands | Out-Null
    Copy-Item (Join-Path $repo 'projects\usipdip\commands\*.md') $commands -Force
    Write-Host "copied  USIPDIP commands -> $commands"
    $projectSkills = Join-Path $Project '.claude\skills'
    foreach ($skill in Get-ChildItem (Join-Path $repo 'skills') -Directory | Where-Object { Test-ProjectSkill $_.Name }) {
        Copy-Item -LiteralPath $skill.FullName -Destination $projectSkills -Recurse -Force
        Write-Host "copied  $($skill.Name) -> $projectSkills"
    }
}

if ($LlmCouncil) {
    & (Join-Path $repo 'tools\llm-council\setup.ps1')
}

Write-Host "Third-party skills and plugins are not in this repo: see third-party.md."
