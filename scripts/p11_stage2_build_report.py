# -*- coding: utf-8 -*-
"""P11 Stage 2 - assemble the Stage 2 protocol-freeze report, embedding the protocol verbatim.

Writes only inside the P11 working directory. Embeds 02_PROTOCOL_冻结区.md verbatim so the two
copies cannot diverge. No formal analysis, no manuscript text.

AI assistance disclosure: Hy4 (Tencent Hunyuan)
"""
import os

P11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
proto_path = os.path.join(P11, "02_PROTOCOL_冻结区.md")
report_path = os.path.join(P11, "p11_stage2_protocol_freeze_report.md")
with open(proto_path, encoding="utf-8") as f:
    proto = f.read().rstrip()

head = """# P11 Stage 2 report: protocol freeze (2026-12-10)

Date: 2026-12-10 | Stage: Stage 2 (analysis-plan freeze) | Prepared by: P11 analysis workflow

**Declaration: no formal analysis was run, no manuscript text was drafted, and no submission-readiness claim is made in this round.**

---

## 1. Verbatim protocol text (for line-by-line verification)

The full text of `02_PROTOCOL_冻结区.md` follows below; it is embedded programmatically in this same batch and is character-identical to the source file.

---

"""

tail = """

---

## 2. Country-of-registration mapping notes and the ViiV Healthcare BV determination

- **Mapping table status**: Stage 2 freezes only the rule and the known entries; the row-by-row mapping of all 189 firms is completed at Stage 3. Known entries are recorded in Section 4 of `02_PROTOCOL_冻结区.md`; the pilot corrections are stored in `results/applicant_country_pilot.csv` (regenerated after the source fix in `scripts/p11_stage1_pilot_country.py`).
- **ViiV Healthcare BV**: reassigned from United Kingdom to Netherlands; the verdict remains uncertain. Rationale: `BV` is the Dutch legal form, and under the registration-country rule the country of incorporation (Netherlands) applies. The London headquarters and the GSK (UK) / Pfizer (US) / Shionogi (JP) shareholders are background only and do not enter country shares. The uncertain verdict is retained because the separation between headquarters and legal person is real (the consolidation_note in the mapping table reads "headquarters UK, multi-country shareholders as background only, not counted in country shares").
- **Consistency check**: GSK Biologicals SA remains assigned to Belgium by registered office (same rule as ViiV); the two spellings of Guilin are consolidated into one Chinese legal entity (24 entries); Shanghai Desano remains separate and is not merged into Guilin.

## 3. Mylan registered-office verification and conclusion

- **Conclusion**: Mylan Laboratories Ltd. is registered in **India**; the verdict is upgraded from probable to **confirmed**; its 43 entries (the second-largest medicine supplier) enter the main results without a probable flag.
- **Sources** (accessed 2026-12-10):
  1. Viatris Connect India contact page https://www.viatrisconnect.in/en-IN/Contact-Us -- "Mylan Laboratories Limited Registered office: Plot No. 564/A/22, Road No. 92, Jubilee Hills, Hyderabad, Telangana 500096, India; CIN U24231TG1984PLC005146".
  2. InstaFinancials company record (citing MCA data) https://www.instafinancials.com/company/mylan-laboratories-limited-U24231TG1984PLC005146/contact-us.html -- incorporated 1984-11-29, ROC Hyderabad, an Indian non-government company.
  3. FDA facility registration (corroboration) https://www.fdagent.app/facility/3007720135 -- multiple Mylan Laboratories sites in India; registrant Viatris Inc. (parent, background only).
- **Rule**: the applicant/manufacturer Mylan Laboratories Limited is incorporated in Telangana, India; parent Viatris (USA) is background only and does not enter country shares under the registration-country rule.

## 4. Items for verification

1. Whether the eight protocol sections in Section 1 match verbatim;
2. Whether the 0-1 HHI scale (with x10000 shown alongside) is accepted;
3. Whether the Stage 2 boundary (rule and known entries only; full mapping filled at Stage 3) is accepted.

Stage 3 proceeds after these items are confirmed. This text is not a manuscript and has not undergone a pre-submission audit.

---

*Please review this text manually once more before submission; even after an audit, AI review depends on model reasoning depth and cannot guarantee that no issue remains.*
"""

with open(report_path, "w", encoding="utf-8") as f:
    f.write(head + proto + tail)
print("report written:", report_path)
print("embedded protocol chars:", len(proto))
