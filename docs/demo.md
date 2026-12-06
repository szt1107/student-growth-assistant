# 匿名演示与浏览器验证

## 启动和停止

先按 [README](../README.md) 安装，再从根目录使用 `scripts/启动演示版.ps1`、`scripts/停止演示版.ps1`。显式 `-PythonExe` 优先，否则依次查找项目 `.venv`、已激活环境和系统解释器。安装、正常启动与演示共用 `scripts/codex/runtime.ps1`。PowerShell 文件以带 BOM 的 UTF-8 保存，兼容 Windows PowerShell 5.1。

默认前端 http://127.0.0.1:5174 ，后端 http://127.0.0.1:8001 。可显式设置 `-BackendPort 8002 -FrontendPort 5175`。浏览器默认同源请求，经 Vite 转发；端口被未知进程占用时拒绝启动，不会结束其他服务。

普通样例演示使用 **demo / demo-only-2026** 登录；账号绑定独立演示样例库。新注册账号仍是空白工作区。公开 `/api/health` 的时钟信息用于就绪检查，业务接口继续要求登录。`-MockIntegration` 是明确的隔离验收实例，关闭账号要求并阻止真实模型请求，与普通样例模式不同。

场景由 `scripts/demo_scenario.json` 定义，固定为 2026-10-14 18:00 +08:00，覆盖本周与下周。任务、课程和习惯样本均为匿名虚构数据；正常模式仍读取真实北京时间。

`-Reset` 新建 UUID 命名的 `scripts/.runtime/demo-*.db`，保留以前的演示库。默认不读取个人课表；只有显式传入 `-CourseSource <本地JSON路径>` 才导入指定文件。停止脚本仅关闭 PID、启动时间、执行文件路径均与记录一致的进程，不清除数据库。

## 课堂演示顺序

1. 在“日程”查看已有任务、截止时间和本周/下周安排。
2. 点击“新建日程”，手动填写并保存一个日历事项，刷新页面核对持久化。
3. 配置AI后，从首页聊天请求任务拆解或安排日程，查看并编辑草案，再确认保存。调整课程或保护时间后，从首页请求局部重规划，查看保留、移动及冲突原因。局部失败时可拒绝，或明确允许扩大范围后重新计算。
4. 记录部分完成或完成，核对剩余工作；切到复盘查看事实，说明计时结束不等于完成。
5. 在档案查看目标、类别、偏好和导出/恢复入口。需要真实模型的对话或解释取决于有效 API 配置，不能用预览图替代实际成功结果。

[规划预览](images/planning.png) · [复盘预览](images/review.png) · [档案预览](images/profile.png)

## 保留的验收工具

- `scripts/workspace_browser_acceptance.cjs`：当前工作台的会话、草案确认、四个主体页面、独立辅助栏、输入恢复及窄屏浏览器检查。用 `SGA_TEST_API`、`SGA_TEST_WEB` 指向新建的空匿名 Mock 集成实例；可用 `SGA_PLAYWRIGHT_PATH` 指定已有 Playwright 包路径。运行会写入合成数据。
- `scripts/scoped_browser_fixture.py --api <隔离API地址> --scenario single|expansion`：阶段 1 的专用场景，仅接受空匿名库，模拟时间必须为 2026-10-05 07:50 +08:00；不能对已有默认样例库运行。
- `scripts/smoke_constraints.py --output <本地报告路径>`：显式真实 Provider 解析检查，可能产生费用；不会被 pytest 或演示启动自动调用。

浏览器脚本需要调用者已配置 Playwright 和可用浏览器，属于可选验收工具；不是核心安装依赖。维护者需按需安装浏览器工具，并显式执行真实模型检查。工具输出位于 `scripts/.local/` 等忽略位置。无 Playwright 时仍可用实际浏览器打开演示做手动检查。

旧版本本地演示库继续被路径白名单兼容，但新脚本不会读取、移动或清空旧本地数据。数据迁移与恢复见 [数据库说明](database.md)。

## Mock 集成验收

无真实AI也能复核完整链路。先确认8001/5174未被其他服务占用；以下工具不停止未知进程。新开两个终端，从根目录运行：

维护者可直接使用 `& .\scripts\启动演示版.ps1 -MockIntegration`，每次新建空匿名 Mock 库，沿用现有 PID/启动时间/可执行路径记录；完成后用 `& .\scripts\停止演示版.ps1` 停止本次服务，保留数据库。该选项不会改写普通样例库的路径记录，切回普通演示仍使用原资料。

手动启动时，先在后端终端激活项目的 Python 环境，再在第二个终端运行前端。

```powershell
# 终端一：每次创建新的 scripts/.runtime/demo-integration-UUID.db
python scripts/integration_demo.py --serve --port 8001
# 终端二：已有Node环境，明确连接隔离后端
$env:VITE_API_BASE_URL='/'
$env:SGA_UI_PREVIEW_PROXY='http://127.0.0.1:8001'
npm --prefix frontend run dev -- --host 127.0.0.1 --port 5174 --strictPort
```

该进程固定2026-10-14 18:00+08，为指定的拆解、会话工具、档案与复盘验收场景提供Mock响应，仍通过正式草案校验与确认流程。该隔离进程屏蔽dotenv、模型密钥和真实模型请求。

在浏览器打开 http://127.0.0.1:5174 ，首页输入“匿名拆解课程项目”，编辑并确认拆解草案，再输入“匿名排程”生成安排并确认。调整课程规则后，再次发送“匿名排程”查看重规划结果。记录子任务反馈后查看复盘和父任务进度，刷新核对持久化。Mock仅支持脚本定义的固定输入场景。手动启动的服务在两个终端分别按Ctrl+C停止，启动器创建的服务使用停止脚本结束。

也可以在**另一份新启动的空演示库**上运行HTTP自动集成：

```powershell
python scripts/integration_demo.py --verify --output scripts/.local/integration-demo.json
```

该工具仅接受loopback HTTP和带本工具Mock标记、固定时钟、空任务的演示实例；正常演示服务缺少标记时在任何写操作前拒绝。运行后会产生匿名任务，不能对同一库重复要求“空库”验收。它验证Mock拆解→编辑时长/DDL/顺序→幂等确认→仅子任务排程→正式确认→新增课程→旧候选409拒绝且正式计划不变→局部修复移动1项并逐片段保留其他任务→确认→40分钟完成反馈→成长统计与1/2父进度。输出明确标为HTTP集成，不能当作浏览器E2E。

## 手动性能基准

显式运行 `python scripts/scheduling_benchmark.py --repeats 3 --output scripts/.local/scheduling-benchmark.json`。10个固定场景覆盖10/30/100任务、临近DDL、混合分段、锁定及既有历史、单任务局部调整、新课程、多周与确定不能完整排入。可用--cases指定小场景；默认普通场景3次、压力100任务1次，不修改算法预算。报告含Git版本、源码指纹、输入指纹、逐策略耗时、预算、有效候选、合法性、工作量和移动数。pure函数无SQL，query_count=0；未暴露的成功搜索扩展次数为null。

每个worker默认110秒保护，超时标为process_timeout并非成功；--profile指定本地.prof文件供标准库pstats检查，剖析会影响时间，不将剖析耗时与普通性能测量混用。原始输出应放在scripts/.local，CI只运行轻量正确性指纹及完整业务回归。
