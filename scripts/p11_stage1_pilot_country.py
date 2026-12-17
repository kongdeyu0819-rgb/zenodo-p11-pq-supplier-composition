# -*- coding: utf-8 -*-
"""P11 Stage 1 - 20-applicant country-coding PILOT (read-only, writes P11 results only).

PURPOSE: feasibility probe only. NOT the full 189-applicant mapping, NOT formal analysis.
Each row: raw applicant name -> country + basis type + evidence + ambiguity/consolidation note.
Country coding here follows a documented rule set; uncertain cases are flagged, never guessed.

AI assistance disclosure: Hy4 (Tencent Hunyuan)
Run: <python> scripts/p11_stage1_pilot_country.py
"""
import os, csv

P11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(P11, "results")
ACCESS_DATE = "2026-12-10"

# basis_type: official_site | annual_report | registry | who_listing_ctx | group_policy
# verdict: confirmed | probable | uncertain
# 20 rows: medicines 15 + vaccines 5. Selected to span top-concentration firms,
# China-vs-India contrast, and multi-entity / multi-national ambiguity.
pilot = [
    # dataset, raw_name, products, country, basis_type, evidence, verdict, ambiguity/consolidation note
    ("M", "Macleods Pharmaceuticals Ltd", 83, "India", "official_site", "Macleods Pharma, Mumbai HQ; https://www.macleodspharma.com/", "confirmed", "印度系；名变体核对：Macleods Pharmaceuticals Ltd 统一归并"),
    ("M", "Mylan Laboratories Ltd.", 43, "India", "registry", "Mylan Laboratories Limited, CIN U24231TG1984PLC005146, ROC Hyderabad, 注册地 Plot 564/A/22 Jubilee Hills Hyderabad, Telangana, India, 1984注册; https://www.viatrisconnect.in/en-IN/Contact-Us (accessed 2026-12-10)", "confirmed", "注册地口径=India，已坐实；母公司 Viatris(US) 仅作背景不计入国别份额；43条为药品第2大厂商，不带probable进主结果"),
    ("M", "Lupin Ltd", 32, "India", "official_site", "Lupin Limited, Mumbai HQ; https://www.lupin.com/", "confirmed", "印度系"),
    ("M", "Cipla Ltd", 31, "India", "official_site", "Cipla Limited, Mumbai HQ; https://www.cipla.com/", "confirmed", "印度系"),
    ("M", "Micro Labs Limited", 30, "India", "official_site", "Micro Labs Ltd, Bengaluru HQ; https://www.microlabsindia.com/", "confirmed", "印度系"),
    ("M", "Aurobindo Pharma Ltd", 28, "India", "official_site", "Aurobindo Pharma, Hyderabad HQ; https://www.aurobindo.com/", "confirmed", "印度系"),
    ("M", "Guilin Pharmaceutical Co Ltd", 17, "China", "official_site", "桂林南药/桂林制药, 广西桂林, 复星医药子公司; https://en.guilinpharma.com/about.aspx?TypeId=1 (accessed %s)" % ACCESS_DATE, "confirmed", "中国；清单内另有 'Guilin Pharmaceutical Co., Ltd.'（7条）为同一主体标点变体，须归并"),
    ("M", "ViiV Healthcare BV", 8, "Netherlands", "registry", "'BV'=荷兰法人(Besloten Vennootschap); GSK/辉瑞/盐野义合资; https://www.gsk.com/ 及公司公告 (accessed %s)" % ACCESS_DATE, "uncertain", "按注册地口径=Netherlands(BV法人); 总部UK、股东多国仅作背景不计入国别份额; uncertain标记保留(总部与法人分离属实)"),
    ("M", "Sun Pharmaceutical Industries Limited", 8, "India", "official_site", "Sun Pharma, Mumbai HQ; https://www.sunpharma.com/", "confirmed", "印度系"),
    ("M", "Shanghai Desano Bio-Pharmaceutical Co., Ltd.", 7, "China", "official_site", "上海迪赛诺, 上海; 复星医药/迪赛诺集团; 中国化学制药企业", "confirmed", "中国；与桂林同属复星系但为独立申请主体，不合并到 Guilin"),
    ("M", "Antibiotice SA", 7, "Romania", "official_site", "Antibiotice SA, Iasi, Romania (listed company); https://www.antibiotice.ro/", "confirmed", "罗马尼亚；东欧厂商，非印度系样本"),
    ("M", "Roche Registration GmbH", 6, "Switzerland", "official_site", "Roche Registration GmbH, Basel, Switzerland (法人注册地); https://www.roche.com/", "confirmed", "跨国母公司在瑞士；以注册实体国编码"),
    ("M", "Celltrion Inc.", 5, "South Korea", "official_site", "Celltrion Inc., Incheon, South Korea; https://www.celltrion.com/", "confirmed", "韩国"),
    ("M", "Hetero Labs Ltd", 28, "India", "official_site", "Hetero Labs, Hyderabad HQ; https://www.hetero.in/", "confirmed", "印度系"),
    ("M", "Strides Pharma Science Limited", 13, "India", "official_site", "Strides Pharma Science, Bengaluru HQ; https://www.strides.com/", "confirmed", "印度系"),
    # vaccine pilot (5): include non-India / non-Western / multi-entity cases
    ("V", "Serum Institute of India Pvt. Ltd.", 69, "India", "official_site", "Serum Institute of India, Pune; https://www.seruminstitute.com/", "confirmed", "印度；疫苗清单第一大供应商，决定性影响疫苗集中度"),
    ("V", "PT Bio Farma (Persero)", 16, "Indonesia", "official_site", "PT Bio Farma, Bandung, Indonesia (state-owned); https://www.biofarma.co.id/", "confirmed", "印尼；国有疫苗厂"),
    ("V", "GlaxoSmithKline Biologicals SA", 25, "Belgium", "official_site", "GSK Biologicals SA, Rixensart, Belgium (疫苗法人/生产主体); https://www.gsk.com/", "confirmed", "母公司UK、疫苗实体比利时；按申请/生产实体注册地=比利时编码，须在协议写明"),
    ("V", "Sinovac Biotech Co. Ltd", 4, "China", "official_site", "Sinovac Biotech, Beijing, China; https://www.sinovac.com/", "confirmed", "中国疫苗代表；用于中印疫苗对比"),
    ("V", "«Chumakov Federal Scientific Center for Research & Development of Immune-And Biological Products», Russian Academy of Sciences", 4, "Russia", "official_site", "Chumakov FSC R&D, Russian Academy of Sciences, Moscow, Russia; https://www.chumakovs.ru/", "confirmed", "俄罗斯；名称含书名号/俄语转写，长名称解析与去歧义是编码难点"),
]

fields = ["dataset", "raw_applicant", "n_products", "country", "basis_type", "evidence",
          "verdict", "access_date", "ambiguity_consolidation_note"]
out = os.path.join(RES, "applicant_country_pilot.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(fields)
    for ds, name, n, country, basis, ev, verdict, note in pilot:
        w.writerow([ds, name, n, country, basis, ev, verdict, ACCESS_DATE, note])

from collections import Counter
verdicts = Counter(p[6] for p in pilot)
confirmed = verdicts["confirmed"]
probable = verdicts["probable"]
uncertain = verdicts["uncertain"]
print("pilot rows:", len(pilot))
print("confirmed:", confirmed, "probable:", probable, "uncertain:", uncertain)
print("confirmed+probable rate: %d/%d = %.0f%%" % (confirmed + probable, len(pilot), 100.0 * (confirmed + probable) / len(pilot)))
print("->", out)
