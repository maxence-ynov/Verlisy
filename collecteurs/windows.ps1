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
$nonVerifiables  = [System.Collections.Generic.List[string]]::new()
$geresParSysteme = 0

foreach ($p in $paquets) {
    if (-not $p.Source -or $p.InstalledVersion -eq 'Unknown' -or $p.InstalledVersion -match '^[<>]') {
        if ($p.Id -like 'MSIX\*') {
            $geresParSysteme++
        } else {
            $nonVerifiables.Add($p.Name)
        }
        continue
    }

    if ($p.IsUpdateAvailable -and $p.AvailableVersions.Count -gt 0) {
        $disponible = $p.AvailableVersions[0]
    } else {
        $disponible = $p.InstalledVersion
    }

    $logiciels.Add([ordered]@{
        nom        = $p.Name
        installee  = $p.InstalledVersion
        disponible = $disponible
        a_jour     = -not $p.IsUpdateAvailable
        securite   = $null
    })
}

[ordered]@{
    machine           = $env:COMPUTERNAME
    os                = $os
    logiciels         = @($logiciels | Sort-Object { $_.nom })
    geres_par_systeme = $geresParSysteme
    non_verifiables   = @($nonVerifiables | Sort-Object -Unique)
} | ConvertTo-Json -Depth 4