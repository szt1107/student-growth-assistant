param([string]$PythonExe)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $projectPythonExe = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
    if (!(Test-Path -LiteralPath $projectPythonExe)) {
        . (Join-Path $PSScriptRoot 'scripts/codex/runtime.ps1')
        $pythonRuntime = Resolve-SgaPython -ProjectRoot $PSScriptRoot -PythonExe $PythonExe -ForInstall
        & $pythonRuntime.python -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw '创建 Python 虚拟环境失败。' }
    }
    & $projectPythonExe -m pip install -r backend/requirements.txt -c backend/constraints.txt
    if ($LASTEXITCODE -ne 0) { throw '后端依赖安装失败。' }
    & $projectPythonExe -m pip check
    if ($LASTEXITCODE -ne 0) { throw '后端依赖检查失败。' }
    $npmExe = (Get-Command npm.cmd -ErrorAction Stop).Source
    & $npmExe --prefix frontend ci --no-audit --no-fund
    if ($LASTEXITCODE -ne 0) { throw '前端依赖安装失败；请检查 Node.js 22.12+ 和网络。' }
    Write-Output '安装完成。双击 启动软件.cmd 即可打开。'
} finally { Pop-Location }
