$ErrorActionPreference = "Stop"

Write-Host "=== AI381 LAB 6 FINALIZER ===" -ForegroundColor Cyan

if (-not (Test-Path ".git")) {
    throw "Run this script from the AI381_MLflow_Churn_FINAL repository root."
}

$branch = (git branch --show-current).Trim()
if ($branch -ne "lab6") {
    throw "Safety stop: current branch is '$branch', not 'lab6'. No changes were committed."
}

$py = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    throw "Project virtual environment not found at .venv\Scripts\python.exe."
}
if (-not (Test-Path ".\README_LAB6_FINAL.md")) {
    throw "README_LAB6_FINAL.md must be in the repository root beside this script."
}

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
Copy-Item ".\pyproject.toml" ".\pyproject.toml.backup_$stamp"
Copy-Item ".\README.md" ".\README.md.backup_$stamp"

# The existing CI lint failure is confined to these two Lab 5 helper files:
# import ordering / one unused import, plus long embedded report/query strings.
# Ruff auto-fixes import ordering and the unused import; E501 is narrowly
# ignored only for these two embedded-content helper scripts.
$config = [System.IO.File]::ReadAllText((Resolve-Path ".\pyproject.toml"))
$rules = @(
    '"drift/drift_report.py" = ["E501"]',
    '"finish_lab5.py" = ["E501"]'
)
foreach ($rule in $rules) {
    if (-not $config.Contains($rule)) {
        $anchor = '"llm/tests/fake_llm.py" = ["E501"]'
        if (-not $config.Contains($anchor)) {
            throw "Could not find the expected Ruff per-file-ignores section anchor. No automatic config edit made."
        }
        $config = $config.Replace($anchor, $anchor + "`r`n" + $rule)
    }
}
[System.IO.File]::WriteAllText(
    (Resolve-Path ".\pyproject.toml"),
    $config,
    [System.Text.UTF8Encoding]::new($false)
)

Copy-Item ".\README_LAB6_FINAL.md" ".\README.md" -Force

Write-Host "`n=== AUTO-FIX IMPORTS ===" -ForegroundColor Cyan
& $py -m ruff check .\drift\drift_report.py .\finish_lab5.py --fix
if ($LASTEXITCODE -ne 0) { throw "Ruff auto-fix failed. Review the working tree; nothing was committed." }

Write-Host "`n=== FULL REPOSITORY LINT ===" -ForegroundColor Cyan
& $py -m ruff check .
if ($LASTEXITCODE -ne 0) { throw "Full Ruff check failed. Review the reported issues; nothing was committed." }

Write-Host "`n=== FULL TEST SUITE ===" -ForegroundColor Cyan
& $py -m pytest -q
if ($LASTEXITCODE -ne 0) { throw "Tests failed. Nothing was committed." }

Write-Host "`n=== DIFF CHECK ===" -ForegroundColor Cyan
git diff --check
if ($LASTEXITCODE -ne 0) { throw "git diff --check failed. Nothing was committed." }

Write-Host "`n=== STAGE ONLY THE INTENDED FILES ===" -ForegroundColor Cyan
git add README.md pyproject.toml drift/drift_report.py finish_lab5.py
git status --short

Write-Host "`n=== COMMIT ===" -ForegroundColor Cyan
git commit -m "Fix CI lint and document Lab 6"
if ($LASTEXITCODE -ne 0) { throw "Commit failed. Inspect git status." }

Write-Host "`n=== PUSH LAB6 ===" -ForegroundColor Cyan
git push origin lab6
if ($LASTEXITCODE -ne 0) { throw "Push failed. The local commit is preserved; inspect the remote status." }

Write-Host "`n=== FINAL LOCAL STATUS ===" -ForegroundColor Green
git status -sb
git log -1 --oneline

Write-Host "`nFinalizer completed. Check GitHub Actions for the new CI run." -ForegroundColor Green
