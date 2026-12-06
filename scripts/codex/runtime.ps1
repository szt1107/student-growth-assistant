function Resolve-SgaPython {
    param([string]$ProjectRoot, [string]$PythonExe, [switch]$ForInstall)
    $candidates = @()
    if ($PythonExe) { $candidates += @{Name=$PythonExe; Args=@()} }
    else {
        $candidates += @{Name=(Join-Path $ProjectRoot '.venv/Scripts/python.exe'); Args=@()}
        foreach ($prefix in @($env:VIRTUAL_ENV, $env:CONDA_PREFIX)) {
            if ($prefix) { $candidates += @{Name=(Join-Path $prefix 'python.exe'); Args=@()} }
        }
        foreach ($name in @('python.exe','python','python3')) { $candidates += @{Name=$name; Args=@()} }
        $candidates += @{Name='py'; Args=@('-3.11')}
        $candidates += @{Name='py'; Args=@('-3.12')}
        $candidates += @{Name='py'; Args=@('-3.13')}
    }
    $probe = "import sys,os,json; from pathlib import Path; assert sys.version_info >= (3,11); p=Path(sys.prefix); b=Path(sys.base_prefix); paths=[str(p),str(p/'Library/bin'),str(p/'Scripts'),str(b),str(b/'Library/bin'),str(b/'DLLs'),os.environ.get('PATH','')]; print(json.dumps(dict(python=sys.executable,prefix=sys.prefix,path=os.pathsep.join(paths))))"
    foreach ($candidate in $candidates) {
        $command = Get-Command $candidate.Name -ErrorAction SilentlyContinue
        if (!$command) { continue }
        $prefixArgs = $candidate.Args
        try {
            $probeCode = if ($ForInstall) { $probe } else { 'import fastapi,uvicorn,sqlalchemy; '+$probe }
            $runtimeText = & $command.Source @prefixArgs -c $probeCode 2>$null
            if ($LASTEXITCODE -ne 0) { continue }
            $runtimeInfo = ($runtimeText -join "`n").Trim() | ConvertFrom-Json
            if (Test-Path -LiteralPath $runtimeInfo.python) { return $runtimeInfo }
        } catch { continue }
    }
    if ($PythonExe) { throw 'The specified Python is unavailable, below 3.11, or missing project dependencies.' }
    throw 'No suitable Python found. Run 安装依赖.ps1 or pass -PythonExe with an installed project interpreter.'
}
