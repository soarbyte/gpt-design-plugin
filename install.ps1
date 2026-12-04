param(
    [string]$Version = 'latest',
    [string]$Prefix = '',
    [switch]$NoRegister
)
$ErrorActionPreference = 'Stop'
$taskFile = Join-Path ([System.IO.Path]::GetTempPath()) ([System.IO.Path]::GetRandomFileName() + '.py')
try {
    if (Get-Command py -ErrorAction SilentlyContinue) { $python = 'py'; $pythonArgs = @('-3') }
    elseif (Get-Command python3 -ErrorAction SilentlyContinue) { $python = 'python3'; $pythonArgs = @() }
    elseif (Get-Command python -ErrorAction SilentlyContinue) { $python = 'python'; $pythonArgs = @() }
    else { throw 'Python 3.9+ is required. Install Python and reopen PowerShell.' }
    Invoke-WebRequest -Uri 'https://github.com/soarbyte/gpt-design-plugin/releases/latest/download/install.py' -OutFile $taskFile
    $installerArgs = @($taskFile, '--version', $Version)
    if ($Prefix) { $installerArgs += @('--prefix', $Prefix) }
    if ($NoRegister) { $installerArgs += '--no-register' }
    & $python @pythonArgs @installerArgs
    if ($LASTEXITCODE -ne 0) { throw "Installer exited with code $LASTEXITCODE" }
} finally {
    Remove-Item -LiteralPath $taskFile -ErrorAction SilentlyContinue
}
