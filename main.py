"""main.py
ai-test-agent 主流程（一条命令跑通全链路）：

  PRD接口文档 -> [1]AI生成测试用例 -> [2]自动生成pytest脚本
             -> [3]启动被测服务并执行 -> [4]AI失败根因分析 -> [5]用例质量评测

用法:
  python main.py                      # 离线 Mock 模式（无需任何 API Key）
  set OPENAI_API_KEY=sk-xxx           # 配置后自动切换真实大模型
  python main.py
"""
import datetime
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from case_generator import generate_cases_api, generate_cases_mock, parse_spec
from code_generator import _func_name, generate_pytest
from evaluate import evaluate, render_report, load_golden
from failure_analyzer import analyze
from llm_client import LLMClient

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "http://127.0.0.1:8765"


def start_mock_server():
    import mock_server
    t = threading.Thread(target=lambda: mock_server.ThreadingHTTPServer(
        ("127.0.0.1", mock_server.PORT), mock_server.Handler).serve_forever(), daemon=True)
    t.start()
    for _ in range(20):
        try:
            urllib.request.urlopen(BASE + "/", timeout=1)
        except urllib.error.HTTPError:
            return  # 服务已就绪(404也是通的)
        except Exception:
            time.sleep(0.3)


def call_api(case):
    body = json.dumps(case["params"]).encode("utf-8")
    req = urllib.request.Request(BASE + case["path"], data=body,
                                 headers={**case.get("headers", {}), "Content-Type": "application/json"},
                                 method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8") or "{}")


def main():
    prd = os.path.join(ROOT, "demo", "prd_order_api.md")
    llm = LLMClient()
    print("[ai-test-agent] 运行模式:", "真实大模型(" + llm.model + ")" if llm.mode == "api" else "离线Mock(未配置OPENAI_API_KEY)")

    # [1] 生成用例
    spec, golden = parse_spec(prd)
    cases = generate_cases_api(llm, spec) if llm.mode == "api" else generate_cases_mock(spec)
    with open(os.path.join(ROOT, "generated", "cases.json"), "w", encoding="utf-8") as f:
        json.dump(cases, f, ensure_ascii=False, indent=2)
    print("[1/7] AI 生成测试用例: %d 条 -> generated/cases.json" % len(cases))

    # [2] 生成 pytest 脚本（正向用例附带响应Schema字段断言）
    code = generate_pytest(
        cases,
        datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        success_data_fields=list((spec.get("response_success", {}).get("data", {}) or {}).keys()),
    )
    test_file = os.path.join(ROOT, "tests", "test_api_order.py")
    with open(test_file, "w", encoding="utf-8") as f:
        f.write(code)
    print("[2/7] 自动生成 pytest 脚本: tests/test_api_order.py (%d 个测试函数)" % len(cases))

    # [3] 启动被测服务并执行（junitxml 用于逐条解析结果）
    start_mock_server()
    t0 = time.time()
    junit_path = os.path.join(ROOT, "reports", "junit.xml")
    cmd = [sys.executable, "-m", "pytest", test_file, "-v", "--tb=line", "--junitxml=" + junit_path]
    try:
        import allure  # noqa: F401
        allure_dir = os.path.join(ROOT, "reports", "allure-results")
        cmd += ["--alluredir=" + allure_dir, "--clean-alluredir"]
    except ImportError:
        pass
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, timeout=300)
    duration = round(time.time() - t0, 1)
    out = r.stdout or ""
    with open(os.path.join(ROOT, "reports", "pytest_output.txt"), "w", encoding="utf-8") as f:
        f.write(out)
    name2case = {"test_" + _func_name(c): c for c in cases}
    passed, failed = [], []
    import xml.etree.ElementTree as ET
    tree = ET.parse(junit_path)
    matched = 0
    for tc in tree.iter("testcase"):
        fname = tc.get("name", "")
        c = name2case.get(fname)
        if not c:
            continue
        matched += 1
        failure = tc.find("failure") is not None or tc.find("error") is not None
        if failure:
            status_code, body = call_api(c)
            failed.append({"case_id": c["id"], "http_status": status_code, "body": body})
        else:
            passed.append(c)
    if matched == 0:
        raise RuntimeError("pytest 未产出任何匹配的用例结果（可能脚本生成或收集失败），"
                           "请查看 reports/pytest_output.txt")
    print("[3/7] 自动化执行完成: 通过 %d / 失败 %d (共%d) -> reports/pytest_output.txt" % (len(passed), len(failed), len(cases)))

    # [4] AI 失败根因分析
    report, bug_count = analyze(cases, failed, llm if llm.mode == "api" else None)
    with open(os.path.join(ROOT, "reports", "failure_analysis.md"), "w", encoding="utf-8") as f:
        f.write(report)
    print("[4/7] AI 根因分析: 定位服务端缺陷 %d 个 -> reports/failure_analysis.md" % bug_count)

    # [5] 用例质量评测（三维度：标题 + 入参 + 期望码）
    golden = load_golden(os.path.join(ROOT, "demo", "golden_cases.json"))
    metrics = evaluate(cases, golden)
    with open(os.path.join(ROOT, "reports", "eval_report.md"), "w", encoding="utf-8") as f:
        f.write(render_report(metrics, len(cases)))
    print("[5/7] 严格评测: 覆盖率 %s%% (%d/%d)，伪覆盖 %d 条 -> reports/eval_report.md"
          % (metrics["coverage_rate"], metrics["covered"], metrics["golden_total"], len(metrics["title_only"])))

    # [6] 汇总测试报告（执行统计 + 缺陷清单 + 评测结果 + 历史趋势，一份可直接提交的交付物）
    pass_rate = round(len(passed) / len(cases) * 100, 1)
    history_path = os.path.join(ROOT, "reports", "history.json")
    history = []
    if os.path.exists(history_path):
        try:
            history = json.load(open(history_path, encoding="utf-8"))
        except Exception:
            history = []
    summary = [
        "# AI 接口自动化测试汇总报告", "",
        f"- 执行时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 运行模式：{'真实大模型(' + llm.model + ')' if llm.mode == 'api' else '离线确定性生成(未配置API Key)'}",
        f"- 用例总数：{len(cases)}（P0 {sum(1 for c in cases if c['priority']=='P0')} / "
        f"P1 {sum(1 for c in cases if c['priority']=='P1')} / P2 {sum(1 for c in cases if c['priority']=='P2')}）",
        f"- 执行结果：通过 **{len(passed)}** / 失败 **{len(failed)}**，通过率 **{pass_rate}%**，耗时 {duration}s",
        f"- 金标准测试点覆盖率：{metrics['coverage_rate']}%，冗余用例 {metrics.get('redundant_cases', 0)} 条", "",
    ]
    if history:
        summary += ["## 历史质量趋势（近5次）", "",
                    "| 时间 | 模式 | 用例数 | 通过率 | 覆盖率 | 缺陷数 |",
                    "|---|---|---|---|---|---|"]
        for h in history[-5:]:
            summary.append("| {time} | {mode} | {total} | {pass_rate}% | {coverage}% | {defects} |".format(**h))
        summary.append("")
    summary += ["## 失败用例与缺陷清单", "",]
    if failed:
        for f_ in failed:
            c = {x["id"]: x for x in cases}[f_["case_id"]]
            summary.append(f"- **{f_['case_id']}** {c['title']}（期望 code={c['expect_code']}，"
                           f"实际 code={f_['body'].get('code')}）→ 详见 reports/failure_analysis.md")
    else:
        summary.append("- 无失败用例")
    summary += ["", "## 产物索引", "",
                "- AI 用例：`generated/cases.json`",
                "- 自动化脚本：`tests/test_api_order.py`",
                "- pytest 原始输出：`reports/pytest_output.txt`",
                "- AI 根因分析：`reports/failure_analysis.md`",
                "- 用例质量评测：`reports/eval_report.md`", ""]
    with open(os.path.join(ROOT, "reports", "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(summary))
    print("[6/7] 汇总报告: reports/summary.md (通过率 %s%%)" % pass_rate)

    # [7] 历史评测趋势：本次运行记录追加（history 已在步骤6读取）
    history.append({
        "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mode": llm.mode, "total": len(cases), "passed": len(passed),
        "pass_rate": pass_rate, "coverage": metrics["coverage_rate"],
        "defects": bug_count,
    })
    with open(history_path, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
    print("[7/7] 历史趋势: 已累计 %d 次运行记录 -> reports/history.json" % len(history))

    print("\n========== 运行摘要 ==========")
    print("AI生成用例数      : %d" % len(cases))
    print("自动化执行通过    : %d" % len(passed))
    print("自动化执行失败    : %d" % len(failed))
    print("定位服务端缺陷    : %d 个" % bug_count)
    print("金标准测试点覆盖率: %s%%" % metrics["coverage_rate"])
    if metrics["missing"]:
        print("未覆盖测试点      : %s" % "、".join(x["title"] for x in metrics["missing"]))
    if metrics["title_only"]:
        print("伪覆盖用例        : %d 条（标题对但入参/期望错）" % len(metrics["title_only"]))


if __name__ == "__main__":
    main()
