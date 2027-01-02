<#
.SYNOPSIS
    Khoi tao Second Brain Vault (khong Obsidian, Python stdlib, ho tro tuy chon Global Read-Only MCP).
.EXAMPLE
    .\kiro-second-brain\init-vault.ps1 -TargetDir "D:\Workspace\my-second-brain"
    .\kiro-second-brain\init-vault.ps1 -TargetDir "D:\Workspace\my-second-brain" -InstallGlobalMcp
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$TargetDir,
    [switch]$SkipGitInit,
    [switch]$InstallGlobalMcp
)

$ErrorActionPreference = "Stop"
$KitRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $KitRoot

function Resolve-PythonCommand {
    foreach ($candidate in @("python", "py", "python3")) {
        $cmd = Get-Command $candidate -ErrorAction SilentlyContinue
        if ($null -eq $cmd) { continue }
        try {
            $ver = & $candidate -c "import sys; print(f'{sys.version_info[0]}.{sys.version_info[1]}')" 2>$null
            if ($LASTEXITCODE -eq 0 -and $ver) {
                return $candidate
            }
        } catch {
            continue
        }
    }
    return $null
}

$PythonCmd = Resolve-PythonCommand
$TargetFull = [System.IO.Path]::GetFullPath($TargetDir)
$EffectivePython = if ($PythonCmd) { $PythonCmd } else { "python" }

Write-Host "Khoi tao Second Brain Vault tai: $TargetFull"

# 1. Tao cau truc thu muc
New-Item -ItemType Directory -Force `
    "$TargetFull\.kiro\steering", `
    "$TargetFull\.kiro\skills", `
    "$TargetFull\.kiro\agents", `
    "$TargetFull\.kiro\hooks", `
    "$TargetFull\.kiro\settings", `
    "$TargetFull\tools" | Out-Null

# 2. Copy vault-template, steering, hooks, agents, skills, settings, tools
Copy-Item "$KitRoot\vault-template\*" "$TargetFull\" -Recurse -Force
Copy-Item "$KitRoot\vault-template\.gitignore", "$KitRoot\vault-template\.kiroignore" "$TargetFull\" -Force
Copy-Item "$KitRoot\steering\*.md" "$TargetFull\.kiro\steering\" -Force
Copy-Item "$KitRoot\hooks\brain-guardrails.json" "$TargetFull\.kiro\hooks\" -Force
Copy-Item "$KitRoot\agents\*.md" "$TargetFull\.kiro\agents\" -Force
Copy-Item "$KitRoot\skills\*" "$TargetFull\.kiro\skills\" -Recurse -Force
Copy-Item "$KitRoot\settings\mcp.json" "$TargetFull\.kiro\settings\mcp.json" -Force

if (Test-Path "$TargetFull\tools\brain-graph") {
    Remove-Item "$TargetFull\tools\brain-graph" -Recurse -Force
}
Copy-Item "$KitRoot\tools\brain-graph" "$TargetFull\tools\" -Recurse -Force
Get-ChildItem -Path "$TargetFull\tools\brain-graph" -Directory -Recurse -Filter "__pycache__" | Remove-Item -Recurse -Force

# 3. Copy 6 skill bo tro tu kiro-integration (neu co)
$IntegrationSkills = Join-Path $RepoRoot "kiro-integration\skills"
if (Test-Path $IntegrationSkills) {
    foreach ($s in @("domain-modeling", "to-questionnaire", "research", "handoff", "retro", "writing-for-agents")) {
        $src = Join-Path $IntegrationSkills $s
        if (Test-Path $src) {
            Copy-Item $src "$TargetFull\.kiro\skills\" -Recurse -Force
        }
    }
}

# 4. Dong bo ten lenh Python neu may khong dung 'python'
if ($PythonCmd -and $PythonCmd -ne "python") {
    $mcpPath = "$TargetFull\.kiro\settings\mcp.json"
    $hookPath = "$TargetFull\.kiro\hooks\brain-guardrails.json"
    (Get-Content $mcpPath -Raw -Encoding UTF8).Replace('"command": "python"', "`"command`": `"$PythonCmd`"") | Set-Content $mcpPath -Encoding UTF8
    (Get-Content $hookPath -Raw -Encoding UTF8).Replace('"python ', "`"$PythonCmd ") | Set-Content $hookPath -Encoding UTF8
    Write-Host "Da cau hinh lenh Python trong Kiro thanh: $PythonCmd"
}

# 5. Tuy chon cai Global Read-Only MCP (~/.kiro/settings/mcp.json) de query tu moi repo khac
if ($InstallGlobalMcp) {
    $GlobalSettingsDir = Join-Path $env:USERPROFILE ".kiro\settings"
    $GlobalMcpPath = Join-Path $GlobalSettingsDir "mcp.json"
    New-Item -ItemType Directory -Force $GlobalSettingsDir | Out-Null

    $VaultFwd = $TargetFull.Replace('\', '/')
    $Entry = [ordered]@{
        command     = $EffectivePython
        args        = @("$VaultFwd/tools/brain-graph/brain_graph/mcp_server.py", "--root", $VaultFwd, "--read-only")
        env         = @{ PYTHONUTF8 = "1" }
        disabled    = $false
        autoApprove = @("brain_search", "brain_context", "brain_impact", "brain_timeline")
    }

    if (Test-Path $GlobalMcpPath) {
        $Existing = Get-Content $GlobalMcpPath -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($null -eq $Existing.mcpServers) {
            $Existing | Add-Member -NotePropertyName "mcpServers" -NotePropertyValue ([pscustomobject]@{})
        }
        $Existing.mcpServers | Add-Member -NotePropertyName "brain-graph" -NotePropertyValue ([pscustomobject]$Entry) -Force
        $Existing | ConvertTo-Json -Depth 10 | Set-Content $GlobalMcpPath -Encoding UTF8
    } else {
        @{ mcpServers = @{ "brain-graph" = $Entry } } | ConvertTo-Json -Depth 10 | Set-Content $GlobalMcpPath -Encoding UTF8
    }
    Write-Host "Da cai Global Read-Only MCP tai: $GlobalMcpPath"
}

# 6. Chay lint, sync va tao Offline HTML Portal ban dau
if ($PythonCmd) {
    $ServerPy = "$TargetFull\tools\brain-graph\brain_graph\mcp_server.py"
    & $PythonCmd -B $ServerPy --root $TargetFull --sync-only
    & $PythonCmd -B $ServerPy --root $TargetFull --html "$TargetFull\.brain-index\portal.html"
    & $PythonCmd -B $ServerPy --root $TargetFull --lint
} else {
    Write-Warning "Khong tim thay python/py tren PATH. Hay cap nhat 'command' trong .kiro\settings\mcp.json va .kiro\hooks\brain-guardrails.json thu cong."
}

# 7. Khoi tao Git local (nguoi dung tu them remote GitLab noi bo neu can)
if (-not $SkipGitInit -and (Get-Command git -ErrorAction SilentlyContinue)) {
    if (-not (Test-Path "$TargetFull\.git")) {
        Push-Location $TargetFull
        try {
            git init | Out-Null
            git add . | Out-Null
            $hasName = git config user.name
            $hasEmail = git config user.email
            if (-not $hasName) { git config user.name "Banking Second Brain User" }
            if (-not $hasEmail) { git config user.email "local-only@localhost" }
            git commit -m "chore: initialize banking second brain vault" | Out-Null
            Write-Host "Da khoi tao Git local (chua gan remote)."
        } finally {
            Pop-Location
        }
    }
}

Write-Host ""
Write-Host "Hoan tat! Cac buoc tiep theo:"
Write-Host "  1. Mo thu muc $TargetFull trong Kiro IDE -> Manage -> Trust -> Ctrl+Shift+P: Developer: Reload Window"
Write-Host "  2. Mo $TargetFull\.brain-index\portal.html bang Edge/Chrome de xem Wiki & Knowledge Graph 100% offline."
Write-Host "  3. Neu sync len GitLab noi bo doanh nghiep: tu kiem tra khong con PII/secret roi moi them remote & push thu cong."
