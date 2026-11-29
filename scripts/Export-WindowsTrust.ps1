# Dot-source only when Windows already trusts a proxy issuer missing from certifi:
# . .\scripts\Export-WindowsTrust.ps1
# Exports public trusted roots; does not modify trust stores or disable TLS verification.
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$certificateFolder = Join-Path $projectRoot '.cache'
New-Item -ItemType Directory -Path $certificateFolder -Force | Out-Null
$certificatePath = Join-Path $certificateFolder 'windows-roots.pem'
$certificateText = New-Object System.Text.StringBuilder
foreach ($certificate in Get-ChildItem Cert:\CurrentUser\Root,Cert:\LocalMachine\Root) {
    [void]$certificateText.AppendLine('-----BEGIN CERTIFICATE-----')
    [void]$certificateText.AppendLine([Convert]::ToBase64String($certificate.RawData, [Base64FormattingOptions]::InsertLineBreaks))
    [void]$certificateText.AppendLine('-----END CERTIFICATE-----')
}
[IO.File]::WriteAllText($certificatePath, $certificateText.ToString(), [Text.Encoding]::ASCII)
$env:CURL_CA_BUNDLE = $certificatePath
Write-Output 'CURL_CA_BUNDLE now uses the exported Windows trusted public roots for this process.'
