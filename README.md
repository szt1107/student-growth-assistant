# 学生成长助手 · Student Growth Assistant

面向大学生的学习与任务管理工作台，也是软件工程课程项目。围绕“规划—执行—复盘—改进”，将任务、课程、日历、执行反馈和个人目标放在同一工作区中。

品牌名称为“生长”，软件名称为“学生成长助手”，英文名称为Student Growth Assistant。当前版本为 **v3.0.0**。支持本地注册登录，每个账号拥有独立的任务、对话、日历和档案数据。

[快速开始](#快速开始) · [测试账号与样例](#测试账号与样例) · [AI与语音配置](#ai与语音配置) · [常见问题](#常见问题) · [开发与验证](#开发与验证)

## 功能概览

| 入口 | 可以做什么 |
| --- | --- |
| 首页 | 创建独立对话，通过聊天查询资料、拆解任务，编辑并确认修改草案 |
| 日程 | 查看本周与下周安排，手动编辑日历，结合课程、保护时间和截止时间规划任务，处理局部冲突 |
| 任务详情 | 管理任务与两级子任务，开始、暂停和结束计时，记录完成、部分完成或暂缓 |
| 复盘 | 查看执行反馈、实际投入、完成趋势和估时比较，管理复盘记录 |
| 档案 | 管理目标、类别、偏好、课程和保护时间，导出与恢复业务数据 |

手动任务管理、日历编辑、执行反馈和统计可直接使用。AI聊天、自动拆解和解释需要有效的模型服务配置，语音输入使用独立的千问服务配置。

AI生成的修改先作为草案展示。用户确认时，后端会重新检查当前时间、课程占用、截止时间和数据版本，再保存正式结果。

## 快速开始

### 1. 准备环境

推荐在 Windows 上使用随附脚本安装和启动。

| 环境 | 要求 |
| --- | --- |
| Python | 3.11及以上，推荐3.11或3.12 |
| Node.js | 22.12及以上，推荐22或24系列 |
| npm | 随Node.js安装 |
| 浏览器 | 使用近期版本的Edge或Chrome |
| 网络 | 首次下载依赖，以及调用外部AI或语音服务时需要 |

获取小组最终提交的源码包并解压，或检出小组指定的Git版本。在包含本README、`backend/`和`frontend/`的项目根目录打开PowerShell。以下命令均从该目录执行。

可先检查环境是否可用。

```powershell
python --version
node --version
npm --version
```

### 2. 安装依赖

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\安装依赖.ps1
```

脚本会创建项目内的`.venv`，安装受约束的后端依赖，并根据`package-lock.json`安装前端依赖。首次安装完成后，日常使用直接执行启动命令即可。

电脑上有多个Python版本时，可指定所需解释器的完整路径。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\安装依赖.ps1 -PythonExe 'C:\Path\To\Python\python.exe'
```

### 3. 选择启动方式

| 使用目的 | 启动方式 | 页面地址 | 登录方式 |
| --- | --- | --- | --- |
| 使用自己的资料 | 双击`启动软件.cmd` | <http://127.0.0.1:5175/> | 首次注册账号，之后直接登录 |
| 体验现成测试数据 | 执行下方演示命令 | <http://127.0.0.1:5174/> | 使用`demo`测试账号 |

**正常使用**也可通过命令启动。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\启动软件.ps1 -OpenBrowser
```

打开页面后，首次使用点击“注册账号”。正常模式使用真实北京时间，新账号从空白工作区开始。

**体验测试账号**使用下面的命令，样例内容见下一节。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\启动演示版.ps1 -OpenBrowser
```

### 4. 停止服务

正常模式可双击`停止软件.cmd`，或执行对应命令。关闭浏览器后，如需结束本地服务，仍应执行停止脚本。

```powershell
# 停止正常模式
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\停止软件.ps1

# 停止演示模式
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\停止演示版.ps1
```

停止服务会保留账号和业务数据。

## 测试账号与样例

演示模式首次启动会在本机创建测试账号和独立样例库，每位下载者都可以直接登录并编辑自己的样例。

| 项目 | 内容 |
| --- | --- |
| 账号 | `demo` |
| 密码 | `demo-only-2026` |
| 登录地址 | <http://127.0.0.1:5174/> |
| 固定场景时间 | 2026-10-14 18:00，北京时间 |

固定时间便于反复测试课程、截止时间和日程冲突。`demo`账号在演示模式中使用，正常模式请注册个人账号。

### 预置数据

| 内容 | 初始样例 |
| --- | --- |
| 3个待办任务 | 软件工程报告120分钟、云计算作业90分钟、文献阅读60分钟，均有截止时间和日程 |
| 10个已完成任务 | 5次短报告写作和5次练习，带完成反馈及已结束的计时记录 |
| 课程与保护时间 | 示例课程A/B/C，以及午间、晚餐和休息时段 |
| 目标与档案 | 每周阅读三篇资料的目标、学习方向、任务类别和示例偏好 |
| 最近4周复盘 | 10项完成、680分钟实际投入，以及写作与练习的估时比较 |

### 建议体验顺序

1. **查看与执行任务。** 在“日程”打开“软件工程报告”的详情，尝试开始、暂停和结束计时，再记录部分完成或完成。
2. **核对复盘。** 先查看初始的10项历史完成和680分钟投入，再记录新的执行反馈，观察统计变化。实际投入按反馈累计，计时结束后需要另行填写反馈。
3. **管理档案与备份。** 查看目标、课程和偏好，导出业务数据。修改一项任务后恢复备份，核对恢复结果。
4. **体验AI拆解。** 配置AI后，在首页输入“帮我把课程项目报告拆成资料整理、撰写和检查三个步骤，总计180分钟，周日晚上8点截止”，编辑草案并确认，查看生成的父子任务。
5. **测试冲突调整。** 输入“今天19点到20点有临时课程，请先生成草案”。确认课程后尝试局部重规划，查看与原软件工程报告安排的冲突和调整结果。

前3项可以使用手动功能完成。后2项需要先配置自己的AI服务。操作会改变样例数据，重复测试前可以重置工作区。

### 重置样例

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\启动演示版.ps1 -Reset -OpenBrowser
```

重置会新建一份完整样例库，保留旧库文件。仍使用同一组测试账号密码登录。升级前已经启动过旧样例时，也可执行该命令获取当前样例。

> [!TIP]
> 正常模式和演示模式同时使用时，请使用不同浏览器配置或隐身会话，也可分别使用`127.0.0.1`和`localhost`访问，以免同一主机名的登录Cookie相互替换。

## AI与语音配置

### 聊天模型

先复制配置样例，已有配置文件时该命令会保留原文件。

```powershell
if (!(Test-Path backend/.env)) { Copy-Item backend/.env.example backend/.env }
```

编辑`backend/.env`，按服务商提供的信息填写对应配置组。

| 接口格式 | 需要填写的配置 |
| --- | --- |
| OpenAI Chat Completions兼容接口 | `AI_API_FORMAT=openai`、`OPENAI_API_KEY`、`OPENAI_BASE_URL`、`OPENAI_MODEL` |
| Anthropic Messages兼容接口 | `AI_API_FORMAT=anthropic`、`CLAUDE_API_KEY`、`CLAUDE_BASE_URL`、`CLAUDE_MODEL` |

`AI_API_FORMAT`决定实际读取哪组配置。地址和模型名须使用对应服务商支持的值，接口地址的填写规则见`backend/.env.example`。保存后停止并重新启动当前模式的服务。调用费用由所配置的服务商计收。

### 语音输入

语音使用独立的千问密钥。在启动脚本前，于同一PowerShell终端设置进程环境变量，再启动正常模式或演示模式。

```powershell
$env:QWEN_ASR_API_KEY = '填写自己的千问密钥'
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\启动软件.ps1 -OpenBrowser
```

也支持`DASHSCOPE_API_KEY`。普通识别默认使用`qwen3-asr-flash`，实时识别默认使用`qwen3-asr-flash-realtime`。首次使用请允许浏览器访问麦克风，并确认密钥地域与模型权限匹配。更多选项见语音配置说明。[查看配置](docs/codex/v3.0.md#语音配置)

> [!IMPORTANT]
> API密钥保存在本机配置或进程环境中。提交、分享源码和截图前请检查密钥内容，仓库中的`.env`、数据库和运行日志由Git忽略。

## 数据保存与恢复

正常模式的数据位于`backend/data/`。账号注册表为`app.accounts.db`，新账号业务库在`app.users/`目录中，`app.db`用于已有工作区兼容。演示库位于`scripts/.runtime/demo-*.db`。

在“档案 → 数据与备份”中导出JSON。恢复会替换当前登录账号的业务数据，并使旧草案失效，操作前请先导出自己的备份。JSON业务备份不包含账号密码和API密钥。

仓库还附有经授权发布的`szt`业务快照，可按其说明导入个人工作区。该快照包含使用者授权的业务内容，测试体验优先使用上述虚构样例。[样例快照说明](data/szt/README.md)

升级已有安装前，先停止写入同一业务库的服务并备份。启动器会执行已知数据库迁移，手动运行和旧工作区绑定方法见数据库文档。[数据库说明](docs/database.md)

## 常见问题

| 现象 | 处理方法 |
| --- | --- |
| 找不到Python、Node或npm | 检查安装和PATH，重新打开终端，再执行环境版本检查。多个Python版本时使用`-PythonExe`指定解释器 |
| 提示缺少依赖或`.venv` | 回到项目根目录，重新运行`安装依赖.ps1`，检查下载错误信息 |
| 端口被占用 | 先用对应停止脚本关闭本项目服务。普通启动器支持`-BackendPort 8012 -FrontendPort 5185`自定义端口，访问地址随前端端口改变 |
| 页面没有自动打开 | 手动访问当前模式的页面地址，确认启动脚本已显示成功信息 |
| `demo`登录失败或没有样例 | 确认启动的是演示模式且访问5174端口，必要时用`-Reset`创建新样例库 |
| AI提示未配置或请求失败 | 核对接口格式、密钥、地址和模型名，修改后重启后端，并检查服务额度和网络 |
| 语音无法使用 | 确认千问密钥已传给后端启动进程，检查浏览器麦克风权限及模型权限 |
| 提示草案已过期 | 刷新当前工作区并重新生成草案，按最新数据确认 |
| 正常版与演示版切换后需要重登 | 按测试账号章节使用不同浏览器会话或主机名 |

进一步排查可查看`scripts/.runtime/`中的`app-*`与`demo-*`启动日志。正常模式后端接口文档位于 <http://127.0.0.1:8002/docs>，演示模式位于 <http://127.0.0.1:8001/docs>。

## 开发与验证

### 技术结构

| 层次 | 技术与职责 |
| --- | --- |
| 前端 | React、Vite，负责对话、日历、档案及复盘交互 |
| 后端 | FastAPI，提供账号、任务、排程、执行和模型接入API |
| 数据 | SQLAlchemy、SQLite，保存账号隔离的业务数据；Alembic管理迁移 |
| 验证 | pytest、Node测试、前端构建，以及GitHub Actions工作流 |

### 手动运行

以下方式适用于开发和其他操作系统。先在项目根目录创建并激活Python虚拟环境，再安装依赖。

```text
python -m venv .venv
```

Windows PowerShell执行`.\.venv\Scripts\Activate.ps1`，macOS/Linux执行`source .venv/bin/activate`。随后运行以下命令。

```text
python -m pip install -r backend/requirements.txt -c backend/constraints.txt
python -m pip check
npm --prefix frontend ci
python scripts/migrate.py
```

在两个均已激活环境的终端中，从项目根目录分别启动后端和前端。

```text
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

```text
npm --prefix frontend run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

访问 <http://127.0.0.1:5173/>。前端通过同源`/api`代理访问8000端口，包含语音WebSocket。后端端口改变时，在启动前端的进程环境中设置`SGA_UI_PREVIEW_PROXY`为实际后端地址。

### 运行测试

安装依赖后，从项目根目录执行以下PowerShell命令。后端测试在`backend`目录运行，以保持子进程的模块导入路径正确。

```powershell
New-Item -ItemType Directory -Force codex | Out-Null
Push-Location backend
try {
    ..\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp=../codex/pytest
} finally {
    Pop-Location
}
npm --prefix frontend test
npm --prefix frontend run build
```

macOS/Linux可在激活的环境中进入`backend`执行`python -m pytest -q`，再回到项目根目录执行前端命令。自动测试使用隔离数据库和Mock模型。真实模型、语音及浏览器验收由维护者显式运行，相关方法见演示文档。[验收工具说明](docs/demo.md)

保留`.git`的完整Git工作树还可运行下面的仓库与历史检查。

```powershell
.\.venv\Scripts\python.exe scripts/check_repository.py
.\.venv\Scripts\python.exe scripts/publication_audit.py
```

### 目录说明

| 路径 | 用途 |
| --- | --- |
| `backend/app/` | API、数据模型、业务服务与运行时技能 |
| `backend/alembic/` | 数据库基线与迁移 |
| `backend/tests/`、`frontend/tests/` | 回归测试与测试辅助组件 |
| `frontend/src/` | 当前工作台页面、组件与样式 |
| `scripts/` | 启动、演示、迁移、导入及审计工具 |
| `data/szt/` | 经授权发布的业务快照 |
| `docs/` | 当前使用、架构、API与维护说明 |
| `codex/` | 本地开发与验收产物，已被Git忽略 |

`backend/app/skills/`属于运行依赖，打包源码时须保留。`.venv`、`node_modules`、数据库和日志在本机生成。

## 功能约定与更多文档

- 时间按北京时间解释，数据库时间戳使用UTC。
- 支持两级任务，子任务拆解确认后，安排日程仍需另行确认。
- 完成或取消任务会结束关联计时，实际投入以用户反馈为准。
- 排程使用有限搜索预算，未找到方案时可查看冲突提示并调整任务或约束。
- 产品版本为3.0.0，数据库迁移为`0006_calendar`，JSON备份格式为v6，三者分别维护。

[当前功能指南](docs/codex/v3.0.md) · [聊天模式](docs/chat-modes.md) · [系统架构](docs/architecture.md) · [API契约](docs/api-contract.md) · [小组协作](docs/collaboration.md)

项目保留原小组仓库的提交历史和作者贡献，第三方组件许可随源码保留。[原小组仓库](https://github.com/oliver-szr/student-growth-assistant)
