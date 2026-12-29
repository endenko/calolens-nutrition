# Build CaloLens Native Flutter APK (~30-55 MB) with bundled 170 Vietnamese foods, 10 WebP photos,
# real launcher icons, and Android permissions (INTERNET, CAMERA, READ_MEDIA_IMAGES).

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path "$PSScriptRoot\..").Path
$MobileDir = Join-Path $RepoRoot "apps\mobile"

function Patch-AndroidProject {
    param([string]$Dir)
    $Manifest = Join-Path $Dir "android\app\src\main\AndroidManifest.xml"
    if (Test-Path $Manifest) {
        $xml = Get-Content $Manifest -Raw
        if ($xml -notmatch "android.permission.INTERNET") {
            $xml = $xml -replace "<application", "    <uses-permission android:name=`"android.permission.INTERNET`" />`n    <uses-permission android:name=`"android.permission.CAMERA`" />`n    <uses-permission android:name=`"android.permission.READ_MEDIA_IMAGES`" />`n    <application"
        }
        $xml = $xml -replace 'android:label="calolens"', 'android:label="CaloLens"'
        Set-Content -Path $Manifest -Value $xml -Encoding UTF8
        Write-Host "[OK] Patched AndroidManifest.xml (permissions + label)"
    }
    $Mip3x = Join-Path $Dir "android\app\src\main\res\mipmap-xxxhdpi"
    $Mip2x = Join-Path $Dir "android\app\src\main\res\mipmap-xxhdpi"
    if (Test-Path $Mip3x) { Copy-Item (Join-Path $Dir "assets\icons\icon-512.png") (Join-Path $Mip3x "ic_launcher.png") -Force }
    if (Test-Path $Mip2x) { Copy-Item (Join-Path $Dir "assets\icons\icon-192.png") (Join-Path $Mip2x "ic_launcher.png") -Force }
    Write-Host "[OK] Applied real CaloLens launcher icons"
}

if (Get-Command flutter -ErrorAction SilentlyContinue) {
    Write-Host "[1/3] Using local Flutter SDK..."
    Push-Location $MobileDir
    if (-not (Test-Path "android")) {
        flutter create --platforms=android --org com.calolens --project-name calolens .
    }
    Patch-AndroidProject -Dir $MobileDir
    flutter pub get
    flutter analyze
    flutter test
    flutter build apk --release --no-tree-shake-icons
    Pop-Location
    $OutApk = Join-Path $MobileDir "build\app\outputs\flutter-apk\app-release.apk"
    Copy-Item $OutApk (Join-Path $RepoRoot "deploy\android\CaloLens-Flutter-Native.apk") -Force
    Write-Host "[DONE] Built deploy/android/CaloLens-Flutter-Native.apk"
    exit 0
}

Write-Host "[INFO] Local Flutter SDK not found. Checking Docker Desktop..."
$DockerOk = $false
try {
    docker info --format "{{.ServerVersion}}" | Out-Null
    $DockerOk = ($LASTEXITCODE -eq 0)
} catch {}

if (-not $DockerOk) {
    Write-Host "[BLOCKED] Neither Flutter SDK nor a running Docker daemon is available."
    Write-Host "Choose one of:"
    Write-Host "  1) Start Docker Desktop, then re-run: powershell -ExecutionPolicy Bypass -File scripts/build_native_flutter_apk.ps1"
    Write-Host "  2) Install Flutter SDK (https://docs.flutter.dev/get-started/install/windows) and re-run this script"
    Write-Host "  3) Run 'gh auth refresh -s workflow' and push to GitHub Actions (.github/workflows/build_flutter_apk.yml)"
    exit 1
}

Write-Host "[1/2] Building native Flutter APK inside Docker (ghcr.io/cirruslabs/flutter:stable)..."
docker run --rm -v "${MobileDir}:/app" -w /app ghcr.io/cirruslabs/flutter:stable sh -c "if [ ! -d android ]; then flutter create --platforms=android --org com.calolens --project-name calolens .; fi && flutter pub get && flutter analyze || true"
Patch-AndroidProject -Dir $MobileDir
docker run --rm -v "${MobileDir}:/app" -w /app ghcr.io/cirruslabs/flutter:stable sh -c "flutter build apk --release --no-tree-shake-icons"
$OutApk = Join-Path $MobileDir "build\app\outputs\flutter-apk\app-release.apk"
if (Test-Path $OutApk) {
    Copy-Item $OutApk (Join-Path $RepoRoot "deploy\android\CaloLens-Flutter-Native.apk") -Force
    Write-Host "[DONE] Built deploy/android/CaloLens-Flutter-Native.apk"
}
