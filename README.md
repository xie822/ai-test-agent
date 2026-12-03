# ai-test-agent · AI 接口测试用例生成智能体

![CI](https://github.com/xie822/ai-test-agent/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/Python-3.8%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green)

> 基于大模型的接口自动化测试工具：输入 PRD 接口文档，自动生成测试用例 → 自动生成 pytest 脚本 → 自动执行 → AI 根因分析失败用例 → 用例质量评测闭环。
>
> 支持 OpenAI 兼容协议的任意大模型（DeepSeek / 通义千问 / Kimi / GPT 等），未配置 API Key 时自动降级为离线确定性生成模式，**零依赖可运行**。

## 一条命令跑通全链路

```bash
pip install -r requirements.txt
python main.py
```

输出（真实运行结果）：

```
[ai-test-agent] 运行模式: 离线Mock(未配置OPENAI_API_KEY)
[1/7] AI 生成测试用例: 18 条 -> generated/cases.json
[2/7] 自动生成 pytest 脚本: tests/test_api_order.py (18 个测试函数)
[3/7] 自动化执行完成: 通过 16 / 失败 2 (共18) -> reports/pytest_output.txt
[4/7] AI 根因分析: 定位服务端缺陷 1 个 + 需求语义歧义 1 处 -> reports/failure_analysis.md
[5/7] 用例质量评测: 金标准覆盖率 100.0% (18/18) -> reports/eval_report.md
[6/7] 汇总报告: reports/summary.md (通过率 88.9%)
[7/7] 历史趋势: 追加本次运行记录 -> reports/history.json
```

接入真实大模型（任选其一，OpenAI 兼容协议）：

```bash
# DeepSeek 示例（Windows CMD）
set OPENAI_API_KEY=sk-xxxx
set OPENAI_BASE_URL=https://api.deepseek.com/v1
set MODEL_NAME=deepseek-chat
python main.py
```

```bash
# Linux / macOS
export OPENAI_API_KEY=sk-xxxx
export OPENAI_BASE_URL=https://api.deepseek.com/v1
export MODEL_NAME=deepseek-chat
python main.py
```

## 架构

```
PRD接口文档(Markdown+JSON Schema)
        │
        ▼
[1] case_generator   ── 结构化Prompt(角色+方法论+约束+JSON输出格式+Few-shot) ──> LLM
        │  离线模式: 等价类/边界值规则引擎(确定性可复现)
        ▼
generated/cases.json (标准化用例: 优先级/入参/期望结果)
        │
        ▼
[2] code_generator   ── 用例 → pytest+requests 脚本(断言HTTP状态码+业务code+响应字段)
        ▼
[3] 执行层: pytest --junitxml 逐条收集结果, 被测服务为本地 Mock 商城下单接口
        │
        ▼
[4] failure_analyzer ── 失败用例上下文(入参/期望/实际) ──> LLM 根因归因
        │  (缺陷归属: 服务端缺陷/脚本问题/环境问题 + 修复建议 + 回归方法)
        ▼
[5] evaluate ── AI用例 vs 结构化金标准(标题+入参+期望码三维度) → 严格评测报告(Prompt回归闭环)
```

## 核心能力

1. **测试从"验证功能"到"验证能力"的落地**：AI 不是噱头，而是嵌进测试流程的每个环节——用例生成、脚本生成、失败归因、质量评测。

2. **结构化 Prompt 工程**：角色设定（10 年 QA）+ 方法论约束（等价类 / 边界值 / 错误推测）+ 严格 JSON 输出格式 + Few-shot 示例，保证产出用例可直接机读、可执行。

3. **三维度严格评测（区别于只看标题的伪评测）**：金标准为结构化清单（`demo/golden_cases.json`），一个测试点只有**标题命中 + 入参符合规则 + 期望业务码正确**三者同时满足才算覆盖，能抓出"标题写对但参数 / 期望是错的"伪覆盖用例。

   为什么需要三维度？早期评测只比对标题关键词——把用例标题全部换成无意义文字后，覆盖率依然显示 100%，说明那只是字符串匹配完全可能"标题写对但参数错"却算通过。升级为三维度后，配合 `python verify_evaluator.py` 自验证脚本：注入 3 个"标题对但内容错"的用例，严格评测从 100% 掉到 83.3%，而旧式评测仍显示 100% 全部漏判。金标准用 `eq` / `regex` / `type` / `nin` / `missing` 等操作符表达每类校验。

4. **评测闭环 + 历史趋势**：每次运行记录通过率 / 覆盖率 / 缺陷数到 `reports/history.json`，Prompt 或模型变更后可回归评测并观察质量趋势。评测集是度量 Prompt / 模型变更影响的核心手段——没有评测的 Prompt 改动就是赌博。

5. **AI 根因分析 + 真实缺陷捕获**：失败用例的入参 / 期望 / 实际结果交由大模型归因，区分服务端缺陷 / 脚本问题 / 环境问题三级分类，自动生成含修复建议的分析报告。被测服务内置了一个按 off-by-one 逻辑实现的边界校验（quantity 上限 PRD 要求 ≤99，服务实现为 ≤100），模拟真实开发中高频的边界错误——属于**变异测试（Mutation Testing）**实践：通过构造含已知缺陷的场景，验证检测工具的检出能力是否达标，每次运行都能稳定复现完整链路。AI 生成的边界用例成功检出该缺陷，另识别出 1 处需求语义歧义（空优惠券码）。

6. **工程化设计**：
   - 断言四层递进：HTTP 状态码 → 业务 code → 关键 msg → 响应 Schema 字段；
   - Allure 报告集成（严重级别标记 + 请求 / 响应附件，未安装时自动降级不影响执行）；
   - GitHub Actions CI：每次 push 自动跑全链路并归档报告（见 `.github/workflows/ci.yml`）；
   - 模型可插拔（OpenAI 兼容协议）、离线降级模式保证可复现、junit.xml 结构化解析——生产实践中对应"AI 不可用时的降级策略"。

## 目录结构

```
ai-test-agent/
├── main.py              # 全链路编排入口
├── llm_client.py        # 大模型客户端(OpenAI兼容协议 + 离线降级)
├── prompts.py           # 结构化Prompt模板(用例设计/失败归因)
├── case_generator.py    # 用例生成(LLM模式 + 离线规则引擎)
├── code_generator.py    # 用例 → pytest脚本渲染(含Allure集成/Schema断言)
├── failure_analyzer.py  # 失败用例AI根因分析
├── evaluate.py          # 三维度严格评测(标题+入参+期望码)
├── verify_evaluator.py  # 评测器自验证(注入伪覆盖用例, 证明严格评测有效性)
├── mock_server.py       # 被测系统(商城下单接口, 内置可被AI发现的缺陷)
├── .github/workflows/ci.yml  # GitHub Actions 持续集成
├── demo/prd_order_api.md    # 输入: 接口PRD文档
├── demo/golden_cases.json   # 结构化金标准(标题关键词+入参规则+期望码)
├── generated/cases.json     # 产出: AI测试用例
├── tests/test_api_order.py  # 产出: 自动生成的自动化脚本
└── reports/                 # 产出: 汇总报告/根因分析/评测报告/趋势数据
```

## 查看可视化报告（可选）

```bash
pip install allure-pytest          # 生成侧已内置集成, 未安装也不影响运行
# 本机安装 Allure 命令行后:
allure serve reports/allure-results
```

## 后续规划

- 支持 Swagger / OpenAPI 规范直接解析，扩展到多接口批量生成
- 引入 DeepEval 做大模型输出的自动化指标评测（准确性 / 忠实度）
- 配置 OPENAI_API_KEY 后运行真实大模型模式，与离线规则引擎对比用例质量（评测集已就绪）

## License

MIT
