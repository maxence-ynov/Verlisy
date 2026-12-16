[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

if (-not (Get-Module -ListAvailable -Name Microsoft.WinGet.Client)) {
    Write-Error "Module Microsoft.WinGet.Client absent. Installez-le avec : Install-Module Microsoft.WinGet.Client -Scope CurrentUser"
    exit 1
}

$cle = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
$versionOs = if ($cle.DisplayVersion) { $cle.DisplayVersion } else { $cle.ReleaseId }

$os = [ordered]@{
    nom     = (Get-CimInstance Win32_OperatingSystem).Caption
    version = $versionOs
}

try {
    $paquets = Get-WinGetPackage -ErrorAction Stop
} catch {
    Write-Error "Impossible de lire les logiciels avec winget : $($_.Exception.Message)"
    exit 1
}

$logiciels       = [System.Collections.Generic.List[object]]::new()
$geresParSysteme = 0

foreach ($p in $paquets) {
    $installee = if ($p.InstalledVersion) { [string]$p.InstalledVersion } else { 'inconnue' }
    $horsWinget = -not $p.Source
    $versionIncertaine = $p.InstalledVersion -eq 'Unknown' -or $p.InstalledVersion -match '^[<>]'

    if ($horsWinget -or $versionIncertaine) {
        if ($p.Id -like 'MSIX\*') {
            $geresParSysteme++
            continue
        }

        if ($horsWinget) {
            $source = 'Hors winget'
            $raison = 'Absent du catalogue winget'
        } else {
            $source = 'winget'
            $raison = 'Version exacte inconnue de winget'
        }

        $logiciels.Add([ordered]@{
            nom        = $p.Name
            installee  = $installee
            disponible = $null
            a_jour     = $null
            securite   = $null
            source     = $source
            verifiable = $false
            raison     = $raison
        })
        continue
    }

    if ($p.IsUpdateAvailable -and $p.AvailableVersions.Count -gt 0) {
        $disponible = [string]$p.AvailableVersions[0]
    } else {
        $disponible = $installee
    }

    $logiciels.Add([ordered]@{
        nom        = $p.Name
        installee  = $installee
        disponible = $disponible
        a_jour     = -not $p.IsUpdateAvailable
        securite   = $null
        source     = 'winget'
        verifiable = $true
        raison     = $null
    })
}

$tries = @($logiciels | Sort-Object { $_.nom })

[ordered]@{
    machine           = $env:COMPUTERNAME
    os                = $os
    logiciels         = $tries
    geres_par_systeme = $geresParSysteme
    non_verifiables   = @($tries | Where-Object { -not $_.verifiable } | ForEach-Object { $_.nom })
} | ConvertTo-Json -Depth 4