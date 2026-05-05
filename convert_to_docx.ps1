#Requires -Version 5.1
<#
.SYNOPSIS
    Convertit le rapport Markdown en Word (.docx) conforme CDC UniLaSalle.

.DESCRIPTION
    Pipeline complet :
      1. Detecte Pandoc dans le PATH. S'il est absent, telecharge la version
         portable Windows dans .\tools\pandoc\.
      2. Genere un reference.docx pre-configure selon le CDC UniLaSalle :
           - Police Arial 11 (taille de base)
           - Interligne 1.15
           - Alignement justifie
           - Marges 2 cm sur les 4 cotes (format A4 portrait)
           - Langue par defaut : francais (fr-FR)
      3. Convertit MIR_S8_VIS_EAUOISE_RAPPORT.md vers .docx avec :
           - Sommaire automatique (3 niveaux)
           - Tableaux preserves
           - Caracteres speciaux francais (UTF-8)

.PARAMETER InputFile
    Fichier Markdown d'entree (defaut : MIR_S8_VIS_EAUOISE_RAPPORT.md).

.PARAMETER OutputFile
    Fichier Word de sortie (defaut : MIR_S8_VIS_EAUOISE_RAPPORT.docx).

.PARAMETER ForceRegenRef
    Force la regeneration du reference.docx meme s'il existe deja.

.EXAMPLE
    .\convert_to_docx.ps1

.EXAMPLE
    .\convert_to_docx.ps1 -InputFile "MIR_SCRIPT_VIDEO_180sec.md" -OutputFile "video.docx"

.EXAMPLE
    .\convert_to_docx.ps1 -ForceRegenRef

.NOTES
    Auteur : Projet VisEauOise - MIR S8 UniLaSalle Beauvais
    Requiert : PowerShell 5.1+ et une connexion internet au premier lancement.
#>

[CmdletBinding()]
param(
    [string]$InputFile = "MIR_S8_VIS_EAUOISE_RAPPORT.md",
    [string]$OutputFile = "MIR_S8_VIS_EAUOISE_RAPPORT.docx",
    [switch]$ForceRegenRef
)

# ==========================================================================
# Initialisation
# ==========================================================================
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding          = [System.Text.Encoding]::UTF8

$ProjectRoot = if ($PSScriptRoot) { $PSScriptRoot } else { (Get-Location).Path }
Set-Location -LiteralPath $ProjectRoot

function Write-Step {
    param([string]$Message, [string]$Color = "Cyan")
    Write-Host ""
    Write-Host ("=== " + $Message + " ===") -ForegroundColor $Color
}

function Write-Ok    { param([string]$m) Write-Host ("[OK]    " + $m) -ForegroundColor Green }
function Write-Info  { param([string]$m) Write-Host ("[INFO]  " + $m) -ForegroundColor Gray }
function Write-Warn2 { param([string]$m) Write-Host ("[WARN]  " + $m) -ForegroundColor Yellow }
function Write-Err   { param([string]$m) Write-Host ("[ERROR] " + $m) -ForegroundColor Red }

# ==========================================================================
# 1. Detection / Installation de Pandoc
# ==========================================================================
function Get-PandocExecutable {
    # (a) Pandoc dans le PATH ?
    $sys = Get-Command pandoc -ErrorAction SilentlyContinue
    if ($sys) { return $sys.Source }

    # (b) Pandoc local dans ./tools/pandoc/ ?
    $local = Join-Path $ProjectRoot "tools\pandoc\pandoc.exe"
    if (Test-Path $local) { return $local }

    return $null
}

function Install-PandocPortable {
    Write-Step "Telechargement de Pandoc portable (Windows x86_64)" "Yellow"

    $toolsDir = Join-Path $ProjectRoot "tools"
    if (-not (Test-Path $toolsDir)) {
        New-Item -ItemType Directory -Path $toolsDir | Out-Null
    }

    # Version pinnee stable. Modifier ici si une version plus recente est requise.
    $version = "3.2"
    $url = "https://github.com/jgm/pandoc/releases/download/$version/pandoc-$version-windows-x86_64.zip"
    $zip = Join-Path $toolsDir "pandoc-portable.zip"

    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Write-Info ("URL : " + $url)
        Write-Info "Telechargement en cours (environ 40 Mo)..."
        Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing
    }
    catch {
        Write-Err ("Echec du telechargement : " + $_.Exception.Message)
        Write-Host ""
        Write-Host "Solution manuelle :" -ForegroundColor Yellow
        Write-Host "  1. Telecharger https://github.com/jgm/pandoc/releases/latest"
        Write-Host "  2. Extraire dans $toolsDir\pandoc\"
        Write-Host "  3. Verifier que .\tools\pandoc\pandoc.exe existe"
        Write-Host "  4. Relancer ce script."
        throw
    }

    Write-Info "Extraction..."
    Expand-Archive -Path $zip -DestinationPath $toolsDir -Force
    Remove-Item -LiteralPath $zip

    # Renommer le dossier extrait "pandoc-X.Y" en "pandoc"
    $extracted = Get-ChildItem -Path $toolsDir -Directory |
                 Where-Object { $_.Name -like "pandoc-*" } |
                 Select-Object -First 1

    if (-not $extracted) {
        throw "Archive extraite mais dossier pandoc-* introuvable dans $toolsDir"
    }

    $finalDir = Join-Path $toolsDir "pandoc"
    if (Test-Path $finalDir) { Remove-Item -LiteralPath $finalDir -Recurse -Force }
    Move-Item -Path $extracted.FullName -Destination $finalDir

    $exe = Join-Path $finalDir "pandoc.exe"
    if (-not (Test-Path $exe)) {
        throw "pandoc.exe introuvable dans $finalDir apres extraction."
    }

    Write-Ok ("Pandoc installe dans : " + $exe)
    return $exe
}

# ==========================================================================
# 2. Generation du reference.docx CDC UniLaSalle
# ==========================================================================
function Invoke-PandocBinary {
    <#
        Lance Pandoc avec redirection binaire de stdout vers un fichier.
        Necessaire car PowerShell 5.1 convertit stdout en UTF-16 par defaut,
        ce qui corromprait un fichier binaire (.docx).
    #>
    param(
        [string]$PandocExe,
        [string]$Arguments,
        [string]$OutputFile
    )
    $cmdLine = '"{0}" {1} > "{2}"' -f $PandocExe, $Arguments, $OutputFile
    & cmd /c $cmdLine
    if ($LASTEXITCODE -ne 0) {
        throw ("Pandoc a retourne le code d'erreur " + $LASTEXITCODE)
    }
}

function New-ReferenceDocxCDC {
    <#
        Genere un reference.docx conforme au CDC UniLaSalle :
          - Arial 11, interligne 1.15, justifie, langue fr-FR
          - Marges 2 cm, A4 portrait
    #>
    param(
        [string]$PandocExe,
        [string]$OutputPath
    )

    Write-Step "Generation du reference.docx CDC UniLaSalle" "Yellow"

    if (Test-Path $OutputPath) { Remove-Item -LiteralPath $OutputPath }

    # --- (a) Obtenir le reference.docx par defaut de Pandoc ----------------
    $defaultRef = Join-Path $env:TEMP ("pandoc_ref_default_" + [guid]::NewGuid().ToString() + ".docx")
    Write-Info "Extraction du reference.docx par defaut de Pandoc..."
    Invoke-PandocBinary -PandocExe $PandocExe `
                        -Arguments "--print-default-data-file=reference.docx" `
                        -OutputFile $defaultRef

    if (-not (Test-Path $defaultRef) -or (Get-Item $defaultRef).Length -eq 0) {
        throw "Le reference.docx par defaut est vide ou manquant."
    }

    # --- (b) Extraire le .docx (c'est un ZIP OOXML) ------------------------
    $tempDir = Join-Path $env:TEMP ("docx_cdc_" + [guid]::NewGuid().ToString())
    New-Item -ItemType Directory -Path $tempDir -Force | Out-Null

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::ExtractToDirectory($defaultRef, $tempDir)
    Remove-Item -LiteralPath $defaultRef

    # --- (c) Patcher word/styles.xml --------------------------------------
    #   docDefaults : police Arial 11 (sz=22 demi-points), interligne 1.15
    #   (line=276 avec lineRule=auto => 1.15 * 240 = 276), justifie (jc=both)

    $stylesPath = Join-Path $tempDir "word\styles.xml"
    $stylesXml  = [IO.File]::ReadAllText($stylesPath, [Text.Encoding]::UTF8)

    $newDocDefaults = @'
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial" w:eastAsia="Arial"/><w:sz w:val="22"/><w:szCs w:val="22"/><w:lang w:val="fr-FR" w:eastAsia="fr-FR" w:bidi="ar-SA"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/><w:jc w:val="both"/></w:pPr></w:pPrDefault></w:docDefaults>
'@

    # Remplacer le bloc <w:docDefaults>...</w:docDefaults> (mode singleline)
    $pattern = '(?s)<w:docDefaults>.*?</w:docDefaults>'
    if ($stylesXml -match $pattern) {
        $stylesXml = [regex]::Replace($stylesXml, $pattern, $newDocDefaults)
    } else {
        # Injection au debut de <w:styles> si docDefaults absent
        $stylesXml = $stylesXml -replace '(<w:styles[^>]*>)', ('$1' + $newDocDefaults)
    }

    # Forcer Arial sur les titres principaux (Heading1/2/3)
    # On ajoute une rPr Arial dans chacun des styles Heading s'ils existent.
    $headingPattern = '(?s)(<w:style w:type="paragraph" w:styleId="Heading[1-4]">.*?)(</w:style>)'
    $stylesXml = [regex]::Replace($stylesXml, $headingPattern, {
        param($m)
        $body = $m.Groups[1].Value
        if ($body -notmatch '<w:rFonts[^/]*Arial') {
            # Inserer un bloc rPr Arial avant </w:style>
            $rPrInject = '<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:b/></w:rPr>'
            return $body + $rPrInject + $m.Groups[2].Value
        }
        return $m.Value
    })

    # Ecrire en UTF-8 SANS BOM (crucial pour OOXML)
    [IO.File]::WriteAllText($stylesPath, $stylesXml, (New-Object Text.UTF8Encoding $false))
    Write-Info "styles.xml patche (Arial 11, interligne 1.15, justifie)."

    # --- (d) Patcher word/document.xml : marges 2 cm ----------------------
    #   2 cm = 1134 twips (1 twip = 1/1440 pouce ; 2 cm = 0.787 pouce = 1134 twips)
    $docPath = Join-Path $tempDir "word\document.xml"
    $docXml  = [IO.File]::ReadAllText($docPath, [Text.Encoding]::UTF8)

    $newPgMar = '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="567" w:footer="567" w:gutter="0"/>'
    if ($docXml -match '<w:pgMar[^/]*?/>') {
        $docXml = [regex]::Replace($docXml, '<w:pgMar[^/]*?/>', $newPgMar)
    }

    [IO.File]::WriteAllText($docPath, $docXml, (New-Object Text.UTF8Encoding $false))
    Write-Info "document.xml patche (marges 2 cm)."

    # --- (e) Re-compresser le reference.docx ------------------------------
    [IO.Compression.ZipFile]::CreateFromDirectory($tempDir, $OutputPath)
    Remove-Item -LiteralPath $tempDir -Recurse -Force

    Write-Ok ("reference.docx personnalise CDC genere : " + $OutputPath)
}

# ==========================================================================
# 3. Pipeline principal
# ==========================================================================
Write-Step "VisEauOise - Conversion Markdown vers Word (CDC UniLaSalle)" "Magenta"

# --- Verifier le fichier d'entree -----------------------------------------
$inputPath = if ([IO.Path]::IsPathRooted($InputFile)) { $InputFile } `
             else { Join-Path $ProjectRoot $InputFile }

if (-not (Test-Path $inputPath)) {
    Write-Err ("Fichier d'entree introuvable : " + $inputPath)
    Write-Host ""
    Write-Host "Fichiers Markdown disponibles dans le projet :" -ForegroundColor Yellow
    Get-ChildItem -Path $ProjectRoot -Filter "*.md" | ForEach-Object {
        Write-Host ("  - " + $_.Name)
    }
    exit 1
}
Write-Info ("Entree : " + $inputPath)

# --- Obtenir Pandoc -------------------------------------------------------
$pandocExe = Get-PandocExecutable
if (-not $pandocExe) {
    Write-Warn2 "Pandoc non detecte dans le PATH ni en local."
    $pandocExe = Install-PandocPortable
}
Write-Info ("Pandoc : " + $pandocExe)

# Afficher la version de Pandoc
$pandocVersion = & $pandocExe --version | Select-Object -First 1
Write-Info ("Version : " + $pandocVersion)

# --- Obtenir le reference.docx -------------------------------------------
$refDocx = Join-Path $ProjectRoot "reference.docx"
if ((-not (Test-Path $refDocx)) -or $ForceRegenRef) {
    New-ReferenceDocxCDC -PandocExe $pandocExe -OutputPath $refDocx
} else {
    Write-Info ("reference.docx reutilise : " + $refDocx)
    Write-Info "  (utiliser -ForceRegenRef pour le regenerer)"
}

# --- Conversion Markdown -> Word -----------------------------------------
Write-Step "Conversion Markdown -> Word" "Yellow"
$outputPath = if ([IO.Path]::IsPathRooted($OutputFile)) { $OutputFile } `
              else { Join-Path $ProjectRoot $OutputFile }

# Note : pas de --number-sections car le rapport a deja sa propre numerotation
# (I., II., III., 1.1, 1.2, ...) conforme CDC UniLaSalle.
$pandocArgs = @(
    $inputPath,
    "--from=markdown+smart+auto_identifiers",
    "--to=docx",
    "--reference-doc=$refDocx",
    "--toc",
    "--toc-depth=3",
    "--standalone",
    "-o", $outputPath
)

Write-Info ("Commande : pandoc " + ($pandocArgs -join ' '))
& $pandocExe @pandocArgs

if ($LASTEXITCODE -ne 0) {
    Write-Err ("Conversion echouee (code " + $LASTEXITCODE + ").")
    exit $LASTEXITCODE
}

# --- Succes --------------------------------------------------------------
$size = (Get-Item $outputPath).Length / 1KB
Write-Step "CONVERSION REUSSIE" "Green"
Write-Ok ("Fichier : " + $outputPath)
Write-Ok ("Taille  : " + [math]::Round($size, 1) + " Ko")
Write-Host ""
Write-Host "Actions manuelles restantes dans Word :" -ForegroundColor Cyan
Write-Host "  1. Sommaire : clic droit sur la table des matieres > Mettre a jour les champs"
Write-Host "  2. En-tete / pied de page : Insertion > En-tete ; Insertion > Numero de page"
Write-Host "  3. Legendes figures (sous) : selectionner > References > Inserer une legende > Figure"
Write-Host "  4. Legendes tableaux (au-dessus) : idem avec l'etiquette 'Tableau'"
Write-Host "  5. Page de titre : ajouter saut de section apres (Mise en page > Sauts > Page suivante)"
Write-Host "  6. Recto-verso : Fichier > Imprimer > Imprimer recto-verso (retourner les pages sur le bord long)"
Write-Host "  7. Verifier que les marqueurs [A COMPLETER] sont tous renseignes (Ctrl+F)"
Write-Host ""

# --- Ouverture automatique (optionnelle) ---------------------------------
try {
    $open = Read-Host "Ouvrir le document Word maintenant ? [O/n]"
    if ($open -eq "" -or $open -eq "O" -or $open -eq "o") {
        Start-Process -FilePath $outputPath
    }
} catch {
    # Pas de TTY interactif (ex. execute depuis CI) : on ignore.
}
