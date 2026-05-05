param(
    [int]$Port = 8000,
    [string]$Root = (Split-Path -Parent $PSScriptRoot)
)

$resolvedRoot = (Resolve-Path $Root).Path
$listener = [System.Net.HttpListener]::new()
$prefix = "http://localhost:$Port/"
$listener.Prefixes.Add($prefix)
$listener.Start()

$contentTypes = @{
    ".css" = "text/css; charset=utf-8"
    ".csv" = "text/csv; charset=utf-8"
    ".html" = "text/html; charset=utf-8"
    ".js" = "application/javascript; charset=utf-8"
    ".json" = "application/json; charset=utf-8"
    ".png" = "image/png"
    ".svg" = "image/svg+xml"
    ".txt" = "text/plain; charset=utf-8"
}

Write-Host "VisEauOise servi depuis $resolvedRoot"
Write-Host "Ouvrir : ${prefix}dashboard/index.html"
Write-Host "Arret : Ctrl+C"

function Send-ResponseBytes {
    param(
        [Parameter(Mandatory = $true)]$Response,
        [Parameter(Mandatory = $true)][byte[]]$Bytes,
        [Parameter(Mandatory = $true)][string]$ContentType,
        [int]$StatusCode = 200
    )

    try {
        $Response.StatusCode = $StatusCode
        $Response.ContentType = $ContentType
        $Response.ContentLength64 = $Bytes.Length
        $Response.OutputStream.Write($Bytes, 0, $Bytes.Length)
    }
    catch [System.Net.HttpListenerException] {
        # Le navigateur a coupe la connexion avant la fin de l'ecriture.
    }
    catch [System.IO.IOException] {
        # Le client s'est deconnecte pendant l'envoi.
    }
    finally {
        try { $Response.OutputStream.Close() } catch {}
        try { $Response.Close() } catch {}
    }
}

try {
    while ($listener.IsListening) {
        try {
            $context = $listener.GetContext()
        }
        catch [System.Net.HttpListenerException] {
            break
        }

        $request = $context.Request
        $response = $context.Response

        $relativePath = [System.Uri]::UnescapeDataString($request.Url.AbsolutePath.TrimStart("/"))
        if ([string]::IsNullOrWhiteSpace($relativePath)) {
            $relativePath = "dashboard/index.html"
        }

        $candidatePath = Join-Path $resolvedRoot ($relativePath -replace "/", "\")
        $resolvedCandidate = Resolve-Path -LiteralPath $candidatePath -ErrorAction SilentlyContinue

        if ($resolvedCandidate -and $resolvedCandidate.Path.StartsWith($resolvedRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
            $localPath = $resolvedCandidate.Path
            if (Test-Path $localPath -PathType Container) {
                $localPath = Join-Path $localPath "index.html"
            }

            if (Test-Path $localPath -PathType Leaf) {
                $ext = [System.IO.Path]::GetExtension($localPath).ToLowerInvariant()
                $response.ContentType = $contentTypes[$ext]
                if (-not $response.ContentType) {
                    $response.ContentType = "application/octet-stream"
                }

                $bytes = [System.IO.File]::ReadAllBytes($localPath)
                Send-ResponseBytes -Response $response -Bytes $bytes -ContentType $response.ContentType -StatusCode 200
                continue
            }
        }

        $buffer = [System.Text.Encoding]::UTF8.GetBytes("404 - Fichier introuvable")
        Send-ResponseBytes -Response $response -Bytes $buffer -ContentType "text/plain; charset=utf-8" -StatusCode 404
    }
}
finally {
    $listener.Stop()
    $listener.Close()
}
