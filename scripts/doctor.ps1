param(
    [string]$InstallRoot = "$env:LOCALAPPDATA\Grandakun-DCC\zbrush",
    [string]$HostName,
    [ValidateRange(1, 65535)][int]$Port
)

$command = Join-Path $InstallRoot "venv\Scripts\zbrush-mcp.exe"
if (-not (Test-Path -LiteralPath $command)) {
    throw "zbrush-mcp is not installed at $command"
}

$doctorArgs = @("doctor")
if ($PSBoundParameters.ContainsKey("HostName")) { $doctorArgs += @("--host", $HostName) }
if ($PSBoundParameters.ContainsKey("Port")) { $doctorArgs += @("--port", $Port) }
& $command @doctorArgs
exit $LASTEXITCODE
