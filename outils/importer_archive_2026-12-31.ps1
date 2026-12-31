param(
    [Parameter(Mandatory = $true)]
    [string]$ArchivePath
)

$ErrorActionPreference = "Stop"
$ExpectedSha256 = "ff8bd994bd18a8dc6cb350e866ab1ba153f1c28b6c3224eae843d5fa902cd052"
$ExpectedFiles = 10294
$Branch = "dev/d5-abstraction"

function Get-Sha256([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

if (-not (Test-Path -LiteralPath $ArchivePath -PathType Leaf)) {
    throw "Archive introuvable : $ArchivePath"
}
$ArchivePath = (Resolve-Path -LiteralPath $ArchivePath).Path
$actualSha = Get-Sha256 $ArchivePath
if ($actualSha -ne $ExpectedSha256) {
    throw "SHA-256 incorrect. Attendu=$ExpectedSha256 ; obtenu=$actualSha. Aucun fichier n'a été copié."
}

$repoRoot = (& git rev-parse --show-toplevel 2>$null)
if ($LASTEXITCODE -ne 0 -or -not $repoRoot) {
    throw "Lancez ce script depuis un clone local de YOOMBAL/MEC-LLM."
}
$repoRoot = (Resolve-Path $repoRoot).Path
$remote = (& git remote get-url origin 2>$null)
if ($LASTEXITCODE -ne 0 -or $remote -notmatch "github.com[:/]YOOMBAL/MEC-LLM(\.git)?$") {
    throw "Le remote origin ne correspond pas à YOOMBAL/MEC-LLM."
}
if ((& git status --porcelain).Length -gt 0) {
    throw "Arbre Git non propre. Sauvegardez/commitez vos changements avant l'import."
}

& git fetch origin
if ($LASTEXITCODE -ne 0) { throw "git fetch a échoué." }
& git switch $Branch 2>$null
if ($LASTEXITCODE -ne 0) {
    & git switch --track -c $Branch "origin/$Branch"
    if ($LASTEXITCODE -ne 0) { throw "Impossible de basculer sur $Branch." }
}
& git pull --ff-only origin $Branch
if ($LASTEXITCODE -ne 0) { throw "Mise à jour fast-forward impossible ; arrêt sans écraser l'historique." }

$temp = Join-Path ([System.IO.Path]::GetTempPath()) ("MEC-LLM-import-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $temp | Out-Null
try {
    Expand-Archive -LiteralPath $ArchivePath -DestinationPath $temp
    $sourceRoot = Join-Path $temp "MEC-LLM"
    if (-not (Test-Path -LiteralPath $sourceRoot -PathType Container)) {
        throw "Structure inattendue : dossier MEC-LLM absent dans l'archive."
    }

    $sourceFiles = @(Get-ChildItem -LiteralPath $sourceRoot -File -Recurse)
    $correspondance = Join-Path $temp "CORRESPONDANCE_CHEMINS.txt"
    $total = $sourceFiles.Count
    if (Test-Path -LiteralPath $correspondance -PathType Leaf) { $total++ }
    if ($total -ne $ExpectedFiles) {
        throw "Nombre de fichiers inattendu : $total au lieu de $ExpectedFiles. Aucun import Git n'est commité."
    }

    $filesToCopy = @($sourceFiles)
    if (Test-Path -LiteralPath $correspondance -PathType Leaf) {
        $filesToCopy += Get-Item -LiteralPath $correspondance
    }

    foreach ($file in $filesToCopy) {
        if ($file.Length -ge 100MB) {
            throw "Fichier >= 100 Mo refusé par GitHub : $($file.FullName)"
        }
        if ($file.FullName -eq $correspondance) {
            $relative = "CORRESPONDANCE_CHEMINS.txt"
        } else {
            $relative = $file.FullName.Substring($sourceRoot.Length).TrimStart('\','/')
        }
        $destination = Join-Path $repoRoot $relative
        $parent = Split-Path -Parent $destination
        if (-not (Test-Path -LiteralPath $parent)) {
            New-Item -ItemType Directory -Path $parent -Force | Out-Null
        }
        if (Test-Path -LiteralPath $destination -PathType Leaf) {
            if ((Get-Sha256 $destination) -ne (Get-Sha256 $file.FullName)) {
                throw "Collision avec contenu différent : $relative. Aucun commit ne sera créé."
            }
        } else {
            Copy-Item -LiteralPath $file.FullName -Destination $destination
        }
    }

    & git add --all
    if ($LASTEXITCODE -ne 0) { throw "git add a échoué." }
    $staged = (& git diff --cached --name-only)
    if (-not $staged) {
        Write-Host "Aucun changement : les fichiers de l'archive sont déjà présents et identiques."
        exit 0
    }

    & git commit -m "Importer l'instantané MEC-LLM du 2026-12-31 (10294 fichiers)"
    if ($LASTEXITCODE -ne 0) { throw "git commit a échoué." }
    & git push origin $Branch
    if ($LASTEXITCODE -ne 0) {
        throw "Commit local créé, mais push échoué. Ne recommencez pas l'import ; vérifiez git status puis relancez git push origin $Branch."
    }
    Write-Host "IMPORT TERMINE : $total fichiers contrôlés, branche $Branch poussée."
    Write-Host "Vérifiez ensuite la PR : https://github.com/YOOMBAL/MEC-LLM/pull/1"
}
finally {
    if (Test-Path -LiteralPath $temp) {
        Remove-Item -LiteralPath $temp -Recurse -Force
    }
}
