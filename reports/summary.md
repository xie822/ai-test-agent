# AI 接口自动化测试汇总报告

- 执行时间：2026-12-02 23:51:45
- 运行模式：离线确定性生成(未配置API Key)
- 用例总数：18（P0 3 / P1 12 / P2 3）
- 执行结果：通过 **16** / 失败 **2**，通过率 **88.9%**，耗时 3.0s
- 金标准测试点覆盖率：100.0%，冗余用例 0 条

## 历史质量趋势（近5次）

| 时间 | 模式 | 用例数 | 通过率 | 覆盖率 | 缺陷数 |
|---|---|---|---|---|---|
| 2026-12-02 19:54:57 | mock | 18 | 88.9% | 100.0% | 1 |
| 2026-12-02 19:57:05 | mock | 18 | 88.9% | 100.0% | 1 |
| 2026-12-02 20:02:18 | mock | 18 | 88.9% | 100.0% | 1 |
| 2026-12-02 23:42:23 | mock | 18 | 88.9% | 100.0% | 1 |

## 失败用例与缺陷清单

- **TC_014** quantity边界外-上越界100(校验PRD上限99)（期望 code=1，实际 code=0）→ 详见 reports/failure_analysis.md
- **TC_018** coupon_code传空字符串（期望 code=1，实际 code=0）→ 详见 reports/failure_analysis.md

## 产物索引

- AI 用例：`generated/cases.json`
- 自动化脚本：`tests/test_api_order.py`
- pytest 原始输出：`reports/pytest_output.txt`
- AI 根因分析：`reports/failure_analysis.md`
- 用例质量评测：`reports/eval_report.md`
