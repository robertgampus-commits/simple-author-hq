param(
    [string]$OutPath = "",
    [int]$Dpi = 300,
    [ValidateSet("Color", "Grayscale", "BW")]
    [string]$Mode = "Color"
)

$ErrorActionPreference = "Stop"

# Generisch in den aktuellen Buchprojekt-Ordner (01_Skizzen/scans/) speichern
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
if ([string]::IsNullOrWhiteSpace($OutPath)) {
    $stamp = Get-Date -Format "yyyyMMdd_HHmmss"
    $OutPath = Join-Path $projectRoot "01_Skizzen\scans\Scan_$stamp.png"
}

$outDir = Split-Path -Parent $OutPath
if ($outDir -and -not (Test-Path $outDir)) {
    New-Item -ItemType Directory -Path $outDir -Force | Out-Null
}

$dm = New-Object -ComObject WIA.DeviceManager
$scannerInfo = $null
foreach ($d in $dm.DeviceInfos) {
    if ($d.Type -eq 1) { # ScannerDeviceType
        $scannerInfo = $d
        break
    }
}

if (-not $scannerInfo) {
    Write-Error "Kein WIA-Scanner gefunden. Ist der Scanner eingeschaltet und per USB oder WLAN verbunden?"
    exit 1
}

$deviceName = $scannerInfo.Properties("Name").Value
Write-Host "Verbinde mit Scanner: $deviceName ..."
$device = $scannerInfo.Connect()
$item = $device.Items[1]

# Farbmodus: 1 = Color, 2 = Grayscale, 4 = Black & White
$intentMap = @{ "Color" = 1; "Grayscale" = 2; "BW" = 4 }
function Set-WiaProp($props, $id, $val) {
    foreach ($p in $props) {
        if ($p.PropertyID -eq $id) {
            try { $p.Value = $val } catch { Write-Warning "Konnte Property $id nicht auf $val setzen: $_" }
            return
        }
    }
}

Set-WiaProp $item.Properties 6146 $intentMap[$Mode]
Set-WiaProp $item.Properties 6147 $Dpi
Set-WiaProp $item.Properties 6148 $Dpi

$wiaFormatPNG = "{B96B3CAF-0728-11D3-9D7B-0000F81EF32E}"

Write-Host "Scanne Papier-Skizze ($Mode, $Dpi DPI) ..."
try {
    $img = $item.Transfer($wiaFormatPNG)
} catch {
    $img = $item.Transfer()
}

if (Test-Path $OutPath) {
    Remove-Item $OutPath -Force
}

$tmpRaw = "$OutPath.raw"
$img.SaveFile($tmpRaw)

Add-Type -AssemblyName System.Drawing
$bmp = [System.Drawing.Image]::FromFile($tmpRaw)
$bmp.Save($OutPath, [System.Drawing.Imaging.ImageFormat]::Png)
$w = $bmp.Width
$h = $bmp.Height
$bmp.Dispose()
Remove-Item $tmpRaw -Force
Write-Host "Gespeichert (PNG): $OutPath (${w}x${h} px)"
