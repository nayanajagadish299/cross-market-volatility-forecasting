param([ValidateSet('all','prepare','download','replicate','validate','freeze','evaluate','report','audit')][string]$Action = 'all')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
$preparedPython = Join-Path (Split-Path -Parent $projectRoot) '.tools\python\python.exe'
if (Test-Path -LiteralPath $venvPython) { $researchPython = $venvPython }
elseif (Test-Path -LiteralPath $preparedPython) { $researchPython = $preparedPython }
else { throw 'Install Python 3.12 and the project using README.md before running this helper.' }
$env:MPLCONFIGDIR = Join-Path $projectRoot '.cache\matplotlib'
& $researchPython -m volatility_research.cli $Action --root $projectRoot
exit $LASTEXITCODE
