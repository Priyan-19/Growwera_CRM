param(
    [Parameter(Mandatory = $true)]
    [string]$BackendUrl,
    [string]$Version = "1.0.0",
    [int]$Build = 1
)

$base = $BackendUrl.TrimEnd('/')
Write-Host "Building Growwera CRM production APKs for $base (v$Version+$Build)..." -ForegroundColor Cyan

Push-Location $PSScriptRoot
try {
    flutter build apk --release --split-per-abi `
        --obfuscate --split-debug-info=build/debug-info `
        --build-name=$Version --build-number=$Build `
        --dart-define=ENV=prod `
        --dart-define=APP_VERSION=$Version `
        --dart-define=APP_BUILD=$Build `
        --dart-define="API_BASE_URL=$base/api/v1" `
        --dart-define="GRAPHQL_URL=$base/graphql/"
}
finally {
    Pop-Location
}
