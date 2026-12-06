# 小组协作

协作前核对远程、工作分支和提交记录。交付时使用经过验收的明确提交或源码包，小组成员按同一版本开展验证。

```powershell
git status
git branch --show-current
git remote -v
git log -5 --oneline
```

- Commit 只保存在本地；Push 才上传远程；Pull Request 供同学审核和合并。不要直接在 main 开发。
- 每项改动先运行相关测试及构建，核对 `git diff`、`git diff --check`，只暂存明确检查的文件。
- 保留未提交工作，不用 `reset --hard`、`clean -fd` 或 force push 处理一般问题。
- `.env`、数据库、日志、node_modules 和本地验收产物不进入提交；经使用者授权发布的data/szt业务JSON与私有运行数据分开管理。换电脑需自行配置密钥。
- 由项目负责人统一安排发布，经同学审核后同步代码和交付材料。
- 目录移动后的实际入口见 [README](../README.md)，业务边界见 [架构](architecture.md)。历史文件可从 Git 历史查阅，不必将全部旧资料留在工作树。
