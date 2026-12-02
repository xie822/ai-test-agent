"""verify_evaluator.py —— 评测器自身的有效性验证

目的：证明"三维度严格评测"确实比"仅看标题"更能反映真实用例质量。
方法：故意注入 3 个"标题正确但入参/期望错误"的伪覆盖用例，
      对比两种评测方式的结果差异。

用法: python verify_evaluator.py
"""
import copy
import json
import os

from evaluate import evaluate, load_golden

ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    golden = load_golden(os.path.join(ROOT, "demo", "golden_cases.json"))
    cases = json.load(open(os.path.join(ROOT, "generated", "cases.json"), encoding="utf-8"))

    print("=" * 60)
    print("评测器有效性验证：严格评测 vs 旧式(仅标题)评测")
    print("=" * 60)

    normal = evaluate(cases, golden)
    print("\n[1] 正常用例（18 条真实产出）")
    print("    严格覆盖率: %s%%  |  伪覆盖: %d 条" % (normal["coverage_rate"], len(normal["title_only"])))

    # 注入伪覆盖：标题对，但内容错
    bad = copy.deepcopy(cases)
    bad[0]["params"]["pay_type"] = "alipay"  # 标题"微信支付"，参数却是支付宝
    for c in bad:
        if "越界100" in c["title"] and "quantity" in c["title"]:
            c["expect_code"] = 0  # 标题"上越界100应拒绝"，期望却写成成功
        if "缺少Authorization" in c["title"]:
            c["headers"]["Authorization"] = "tk_test_001"  # 标题"缺少Token"，却带了Token

    injected = evaluate(bad, golden)
    print("\n[2] 注入 3 个伪覆盖用例（标题对 / 入参或期望错）")
    print("    严格覆盖率: %s%%  |  伪覆盖: %d 条" % (injected["coverage_rate"], len(injected["title_only"])))
    for x in injected["title_only"]:
        print("      - %s %s" % (x["id"], x["title"]))
        print("        %s" % "；".join(x["reasons"]))
    print("\n    旧式评测(仅看标题): %s%% —— 3 个错误用例全部漏判为通过" % injected["old_style_rate"])
    print("\n" + "=" * 60)
    if injected["coverage_rate"] < normal["coverage_rate"] and injected["title_only"]:
        print("✅ 验证通过：严格评测成功识别出旧式评测会漏掉的伪覆盖用例。")
    else:
        print("❌ 验证失败：严格评测未能识别伪覆盖。")
    print("=" * 60)


if __name__ == "__main__":
    main()
