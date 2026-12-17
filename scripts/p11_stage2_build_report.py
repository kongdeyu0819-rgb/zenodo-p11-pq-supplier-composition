# -*- coding: utf-8 -*-
"""P11 Stage 2 - assemble the report to lead, embedding PROTOCOL verbatim.

Writes ONLY into P11 dir. Embeds 02_PROTOCOL_冻结区.md verbatim so the two
copies cannot diverge. No formal analysis, no manuscript text.

AI assistance disclosure: Hy4 (Tencent Hunyuan)
"""
import os

P11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
proto_path = os.path.join(P11, "02_PROTOCOL_冻结区.md")
report_path = os.path.join(P11, "回报主控_阶段二冻结_2026-12-10.md")
with open(proto_path, encoding="utf-8") as f:
    proto = f.read().rstrip()

head = """# P11 回报主控｜阶段二冻结（2026-12-10）

日期：2026-12-10｜阶段：阶段二（分析计划冻结）｜执行人：P11 子对话
依据：主控《P11 阶段一裁定与阶段二放行指令》

**声明：本轮未跑任何正式分析、未写正文、未宣布可投。**

---

## 一、协议全文逐字回贴（请主控逐字核对）

以下为 `02_PROTOCOL_冻结区.md` 全文，与本文件同批生成、逐字一致（由脚本内嵌，非手写副本）。

---

"""

tail = """

---

## 二、修正后的国别归并表路径与 ViiV 新判定依据

- **归并表附件**：阶段二按裁定只冻结"规则 + 已知条目"，全表 189 家逐行映射在阶段三填充。已知条目已写入 `02_PROTOCOL_冻结区.md` 第 4 节（表格）；试点修正已落入 `results/applicant_country_pilot.csv`（脚本 `scripts/p11_stage1_pilot_country.py` 源头修正后重生）。
- **ViiV Healthcare BV 新判定**：由 United Kingdom **改判 Netherlands**，verdict 仍为 uncertain。依据：`BV` = Besloten Vennootschap，荷兰法人形式；按主控裁定的"注册地口径"应取法人注册地 NL；总部伦敦(UK)、股东 GSK(UK)/辉瑞(US)/盐野义(JP) 仅作背景，不计入国别份额。uncertain 保留，因总部与法人分离属实（归并表 consolidation_note 已写明"总部UK、股东多国仅作背景，不计入国别份额"）。
- 同批自检：GSK Biologicals SA 仍按注册地判 Belgium（与 ViiV 同口径，两行不再打架）；桂林两种写法归并为一个中国法人（24条）；上海迪赛诺保持独立、不并入桂林。

## 三、Mylan 注册地核实来源与结论

- **结论**：Mylan Laboratories Ltd. 注册地 = **India**，verdict 由 probable **升 confirmed**；43 条（药品第 2 大厂商）不带 probable 进主结果。
- **来源**（访问日 2026-12-10）：
  1. Viatris Connect India 官方联系页 https://www.viatrisconnect.in/en-IN/Contact-Us ——"Mylan Laboratories Limited Registered office: Plot No. 564/A/22, Road No. 92, Jubilee Hills, Hyderabad, Telangana 500096, India; CIN U24231TG1984PLC005146"。
  2. InstaFinancials 公司注册档案（引 MCA 官方数据）https://www.instafinancials.com/company/mylan-laboratories-limited-U24231TG1984PLC005146/contact-us.html —— 1984-11-29 注册，ROC Hyderabad，印度法人（Indian Non-Government Company）。
  3. FDA 设施登记（旁证）https://www.fdagent.app/facility/3007720135 —— 多个 Mylan Laboratories 印度厂区，注册人为 Viatris Inc.（母公司，仅背景）。
- 判定逻辑：申请/生产主体 Mylan Laboratories Limited 的法人注册地在印度 Telangana；母公司 Viatris 为美国实体仅作背景，按注册地口径不计入国别份额。

## 四、待主控核对点

1. 第 1 节协议全文 8 条是否逐字通过；
2. HHI 用 0–1 小数口径（必要时并列 ×10000）是否认可；
3. 国别全表"阶段三按规则填充、阶段二只冻结规则与已知条目"的边界是否认可（避免阶段二越界跑实质编码）。

核对通过后方放行阶段三（出结果）。本稿尚未成文，未做投稿前终审。

---

*交稿前请再人工仔细审查一遍；即使终审 Bot 已审完，也建议人工再看一遍，AI 审查受模型推理深度影响，不能保证完全没有问题。*
"""

with open(report_path, "w", encoding="utf-8") as f:
    f.write(head + proto + tail)
print("report written:", report_path)
print("embedded protocol chars:", len(proto))
