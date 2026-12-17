# -*- coding: utf-8 -*-
"""P11 v2 -> v3 贡献定位 sharpen 与 relevance 补强（纯文字 framing，数字零改）。

用法: python p11_v3_framing_edits.py
规则:
  - 每处 old 必须在源文本中恰好出现一次，否则断言失败（防止误替换/漏替换）。
  - v2.md 只读留痕；v3.md 为新文件。
  - 中文过程源 CN.md 先备份为 CN_v2.md，再按对应译法更新。
  - 打印每处替换的词数变化与摘要/正文总词数实测。
"""
import os
import re
import shutil

BASE = "D:/D/我的论文/新设计全球卫生/论文P11_PQ供应商格局测量_2026-12-10"
V2 = os.path.join(BASE, "manuscript", "Manuscript_P11_Bulletin_v2.md")
V3 = os.path.join(BASE, "manuscript", "Manuscript_P11_Bulletin_v3.md")
CN = os.path.join(BASE, "交付_Word与中文版_2026-12-17", "Manuscript_P11_Bulletin_CN.md")
CN_BAK = os.path.join(BASE, "交付_Word与中文版_2026-12-17", "Manuscript_P11_Bulletin_CN_v2.md")

EN_EDITS = [
    # T1-2 摘要 Objective：在描述性动作后补“首次”定位（等量压缩并列细节）
    (
        "**Objective.** WHO prequalification (PQ) lists quality-assured medicines and vaccines. "
        "We measured the supplier composition of the current lists, describing concentration, "
        "country of registration and therapeutic or vaccine-type distribution.",
        "**Objective.** WHO prequalification (PQ) lists quality-assured medicines and vaccines. "
        "To our knowledge, we provide the first measurement of supplier concentration and "
        "registration composition across the current WHO PQ medicine and vaccine lists, "
        "describing therapeutic or vaccine-type distribution.",
        "T1-2 摘要 Objective 补首次定位",
    ),
    # T1-3 + T2-1 摘要 Conclusion：首句前置可复现基线定位；末句压缩为一句边界
    (
        "**Conclusion.** The current PQ lists show a relatively dispersed medicine supplier base, "
        "a more concentrated vaccine supplier base and a large Indian share of both. These figures "
        "describe a December 2026 snapshot, not counts of certifications by year, procurement "
        "volumes or availability.",
        "**Conclusion.** The current PQ lists provide a reproducible baseline of supplier "
        "composition: dispersed for medicines, more concentrated for vaccines, with a large Indian "
        "share of both. They describe a December 2026 snapshot, not annual certification counts.",
        "T1-3+T2-1 摘要 Conclusion 定位前置+末句压缩",
    ),
    # T1-1 引言贡献句：升级为首次+可监测基线
    (
        "We add a transparent measurement of that composition. We report supplier concentration "
        "for medicine entries under two denominators",
        "To our knowledge, this is the first measurement of supplier concentration and "
        "registration composition across the current WHO PQ medicine and vaccine lists, and we "
        "provide a reproducible baseline against which future changes in the published lists can "
        "be monitored. We report supplier concentration for medicine entries under two denominators",
        "T1-1 引言贡献句升级",
    ),
    # T2-2 Methods L41：长否定收成一句并指向 Limitations
    (
        "We did not link procurement volumes, prices, coverage or health outcomes to listed "
        "products, and no such field was used to define a variable. The work is therefore separate",
        "No procurement, price, coverage or health-outcome field was used (see Limitations). "
        "The work is therefore separate",
        "T2-2 Methods 长否定收敛",
    ),
    # T1-4 Discussion 首段末句：否定改为正向落点
    (
        "These are properties of the current list. They characterize its composition and do not "
        "describe procurement markets or patient access.",
        "These are properties of the current list. These figures establish a baseline for "
        "monitoring how the composition of the published list changes over time.",
        "T1-4 Discussion 首段末句正向化",
    ),
    # T2 配套：被移走的“采购市场/患者可及性”边界并入 Limitations 第五条（不删不弱化）
    (
        "Fifth, the source is a single public administrative list: it contains no procurement "
        "quantity, price, stock or health-outcome field, and the composition reported here is not "
        "a measure of availability or use.",
        "Fifth, the source is a single public administrative list: it contains no procurement "
        "quantity, price, stock or health-outcome field, and the composition reported here "
        "describes neither procurement markets nor patient access and is not a measure of "
        "availability or use.",
        "T2 配套 Limitations 第五条吸收边界",
    ),
]

CN_EDITS = [
    (
        "**目的。** 世界卫生组织（WHO）预认证（prequalification, PQ）清单收录经质量保证的药品与疫苗。"
        "我们测量了现行清单的供应商构成，描述其集中度、注册国别以及治疗领域或疫苗类型分布。",
        "**目的。** 世界卫生组织（WHO）预认证（prequalification, PQ）清单收录经质量保证的药品与疫苗。"
        "据我们所知，我们首次对现行 WHO PQ 药品与疫苗清单的供应商集中度与注册国别构成进行测量，"
        "并描述其治疗领域或疫苗类型分布。",
        "C1 摘要目的补首次定位",
    ),
    (
        "**结论。** 现行 PQ 清单显示药品供应商基础相对分散、疫苗供应商基础相对集中，"
        "且两者中印度企业均占较大份额。这些数字描述的是 2026 年 12 月的快照，"
        "而非按年份计的认证数、采购量或可及性。",
        "**结论。** 现行 PQ 清单提供了可复现的供应商构成基线：药品较为分散、疫苗较为集中，"
        "且两者中印度企业均占较大份额。这些数字描述的是 2026 年 12 月的快照，而非历年认证数。",
        "C2 摘要结论定位前置+末句压缩",
    ),
    (
        "我们补充了对这一构成的透明测量。我们报告药品条目在两种分母下的供应商集中度",
        "据我们所知，这是首次对现行 WHO PQ 药品与疫苗清单的供应商集中度与注册国别构成进行测量，"
        "我们同时提供一个可复现的基线，用以监测已发布清单的未来变化。"
        "我们报告药品条目在两种分母下的供应商集中度",
        "C3 引言贡献句升级",
    ),
    (
        "我们未将采购量、价格、覆盖或健康结局与所列产品相连接，也未用此类字段定义任何变量。"
        "因此，本工作独立于以下三项",
        "本测量未使用采购、价格、覆盖或健康结局字段（见局限性）。因此，本工作独立于以下三项",
        "C4 Methods 长否定收敛",
    ),
    (
        "这些是现行清单的属性。它们刻画其构成，不描述采购市场或患者可及性。",
        "这些是现行清单的属性。这些数字确立了一个基线，可用于监测已发布清单的构成随时间的变化。",
        "C5 Discussion 首段末句正向化",
    ),
    (
        "第五，来源为单一公开行政清单：其中不含采购数量、价格、库存或健康结局字段，"
        "本文报告的构成并非可及性或使用程度的指标。",
        "第五，来源为单一公开行政清单：其中不含采购数量、价格、库存或健康结局字段，"
        "本文报告的构成既不描述采购市场或患者可及性，也并非可及性或使用程度的指标。",
        "C6 局限性第五条吸收边界",
    ),
]


def wc(t):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9''\-]*", t))


def metrics(s):
    abstract = s.split("## Abstract")[1].split("## 1. Introduction")[0]
    body = s.split("## 1. Introduction")[1].split("## Declarations")[0]
    lines = body.split("\n")
    prose = [
        ln for ln in lines
        if not (ln.strip().startswith("|") or ln.strip().startswith("**Table")
                or ln.strip().startswith("**Fig.") or ln.strip().startswith("*Note.")
                or ln.strip().startswith("#"))
    ]
    return {
        "abstract": wc(abstract.split("**Objective.**")[1]),
        "prose": wc("\n".join(prose)),
        "body_full": wc(body),
    }


def apply(text, edits, label):
    for old, new, name in edits:
        c = text.count(old)
        assert c == 1, "[%s] %s: old 出现 %d 次（应为1）" % (label, name, c)
        dw = wc(new) - wc(old)
        text = text.replace(old, new, 1)
        print("  OK %-34s 词数 %+d" % (name, dw))
    return text


def main():
    en = open(V2, encoding="utf-8").read()
    print("=== 英文 v2 基线词数 ===", metrics(en))
    en2 = apply(en, EN_EDITS, "EN")
    print("=== 英文 v3 改后词数 ===", metrics(en2))
    open(V3, "w", encoding="utf-8").write(en2)
    print("SAVED", V3)

    cn = open(CN, encoding="utf-8").read()
    if not os.path.exists(CN_BAK):
        shutil.copyfile(CN, CN_BAK)
        print("BAK ", CN_BAK)
    cn2 = apply(cn, CN_EDITS, "CN")
    open(CN, "w", encoding="utf-8").write(cn2)
    print("SAVED", CN)


if __name__ == "__main__":
    main()
