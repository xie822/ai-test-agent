# ai-test-agent 上传 GitHub 完整清单

> 按顺序做，全程约 5 分钟。把文中的 `你的用户名` 替换成你自己的 GitHub 用户名。

## 第 0 步：推送前检查（重要）

- [x] 项目里没有真实密钥：`llm_client.py` 只读环境变量，无硬编码 Key
- [x] `reports/history.json` 的调试记录已清理，只保留正常运行结果
- [x] `.gitignore` 已配置（忽略缓存、allure 原始结果、虚拟环境）
- [x] `README.md` 含项目说明、简历写法、面试问答
- [x] `.github/workflows/ci.yml` 已备好（push 后自动跑测试）
- [ ] 确认 `tests/test_api_order.py` 和 `reports/` 下的产物是最新一次运行的（不想带产物可删掉，CI 会自动再生成）

## 第 1 步：安装与配置 Git（已装可跳过）

```bash
git --version
```

如果没装：到 https://git-scm.com/download/win 下载安装，一路默认即可。

配置提交身份（只需做一次，换成你自己的信息）：

```bash
git config --global user.name "你的GitHub用户名"
git config --global user.email "你的GitHub注册邮箱"
```

## 第 2 步：在 GitHub 网页新建仓库

1. 打开 https://github.com/new 并登录
2. Repository name 填：`ai-test-agent`
3. 选 **Public**（公开才能让面试官看到）
4. **不要勾选** "Add a README file"、".gitignore"、"license"（本地都已备好，勾了会冲突）
5. 点 **Create repository**

## 第 3 步：本地上传（复制整段执行）

```bash
cd C:/Users/32839/WorkBuddy/2026-12-02-19-19-40/ai-test-agent
git init
git add .
git status
git commit -m "feat: AI-powered API testing agent with full pipeline"
git branch -M main
git remote add origin https://github.com/你的用户名/ai-test-agent.git
git push -u origin main
```

`git status` 那一步应该看到所有文件变成绿色（已暂存），确认没有 `history.json` 调试残留再 commit。

## 第 4 步：验证 CI 自动跑起来了

1. 刷新你的 GitHub 仓库页面，确认文件都在
2. 点顶部 **Actions** 标签 → 左侧应看到 "ai-test-agent CI" 正在运行（绿色对勾表示成功）
3. 点进这次运行 → 右侧 **Artifacts** 里有 `test-reports`，可下载查看报告

如果 CI 是红色失败，点进去看日志，常见原因：
- requirements.txt 缺少依赖 → 本地 `pip freeze` 核对
- 路径大小写问题 → GitHub 用 Linux，注意文件名大小写

## 第 5 步：把项目写进简历

在简历项目经历里加上仓库链接，格式参考：

> **AI 接口测试用例生成智能体**（个人开源项目）  2026.12 – 至今
> GitHub：github.com/你的用户名/ai-test-agent ｜ 技术栈：Python / Pytest / Requests / LLM API / Allure / GitHub Actions
>
> - 独立实现基于大模型的接口测试工具链：PRD 文档 → 结构化 Prompt 生成用例 → 自动渲染 pytest 脚本 → 执行 → AI 失败根因分析，全链路自动化；
> - 设计金标准评测集度量 AI 用例质量（覆盖率 100%），沉淀通过率/覆盖率历史趋势报告；
> - 接入 Allure 报告与 GitHub Actions，AI 边界用例实测发现服务端参数校验缺陷 2 个。

## 常见报错处理

| 报错 | 原因 | 解决 |
|---|---|---|
| `fatal: not a git repository` | 没进对目录 | 确认 `cd` 到 ai-test-agent 目录 |
| `Author identity unknown` | 没配用户名邮箱 | 回到第 1 步执行 `git config --global ...` |
| `remote origin already exists` | 重复添加远程 | `git remote set-url origin https://github.com/你的用户名/ai-test-agent.git` |
| push 时要求登录 | GitHub 不再支持密码 | 去 GitHub → Settings → Developer settings → Personal access tokens 生成 token，当密码用；或安装 GitHub Desktop 免命令行登录 |
| `rejected: non-fast-forward` | 远端有本地没有的提交 | 先 `git pull origin main --allow-unrelated-histories` 再 push |
| 文件太大被拒 | 单文件超 100MB | 检查是否误传了虚拟环境/缓存，删掉后重新 add |

## 小建议

- 首次上传后，可以再补一个 commit 修改 README（比如加一张运行截图），让仓库有 2-3 次提交记录，看起来更像持续维护的项目；
- 把 README 里"面试常见追问"那一节自己读 3 遍，面试官很可能就按那个方向问。
