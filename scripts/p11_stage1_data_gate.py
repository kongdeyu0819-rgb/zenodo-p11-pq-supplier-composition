# -*- coding: utf-8 -*-
"""P11 Stage 1 - DATA GATE + load check + applicant roster extraction.

Reads ONLY P10 raw files (read-only). Writes ONLY into P11 results/.
No formal analysis (no HHI/CR/shares), no causal inference, no manuscript text.

AI assistance disclosure: Hy4 (Tencent Hunyuan)
Run: <python> scripts/p11_stage1_data_gate.py
"""
import os, csv, json, io, tarfile, base64, hashlib, collections

P11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P10 = os.path.join(os.path.dirname(P11), "论文P10_WHO_PQ认证采购效应_2026-12-10")
MEDS = os.path.join(P10, "data", "raw", "pq_meds_export.csv")
VAX = os.path.join(P10, "data", "raw", "vax_package.tgz")
RES = os.path.join(P11, "results")
os.makedirs(RES, exist_ok=True)

EXPECT_M = "e5acb971cf9c025ffb9278bb7e417f16e40fca2b8702b45f01f07b87e8107c5a"
EXPECT_V = "ce7ddeeab3fa3ed2daa1bfbff886c7f634355146e22e91f2498d72782e6e8d5e"

gate = []
def g(item, expected, observed, ok, note=""):
    gate.append({"gate_item": item, "expected": expected, "observed": observed,
                 "status": "PASS" if ok else "FAIL", "note": note})

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

# ---------- gate 1: hashes ----------
sm = sha256(MEDS); sv = sha256(VAX)
g("hash_meds_csv", EXPECT_M, sm, sm == EXPECT_M, "pq_meds_export.csv")
g("hash_vax_tgz", EXPECT_V, sv, sv == EXPECT_V, "vax_package.tgz")

# ---------- gate 2: medicines load ----------
with open(MEDS, encoding="utf-8-sig", newline="") as f:
    meds = list(csv.DictReader(f))
cols_m = list(meds[0].keys())
n_m = len(meds)
area = collections.Counter((r.get("Therapeutic Area") or "").strip() for r in meds if (r.get("Therapeutic Area") or "").strip())
app_m = collections.Counter((r.get("Applicant") or "").strip() for r in meds if (r.get("Applicant") or "").strip())
date_nonempty = sum(1 for r in meds if (r.get("Date of Prequalification") or "").strip())
years_m = []
def year_of(datestr):
    # WHO export format: '25  Jun,  2026' (day month, year) -> take last 4-digit token
    import re
    m = re.findall(r"(?:19|20)\d{2}", datestr)
    return int(m[-1]) if m else None
for r in meds:
    d = (r.get("Date of Prequalification") or "").strip()
    if d:
        y = year_of(d)
        if y: years_m.append(y)
basis_alt = sum(1 for r in meds if "alternative" in (r.get("Basis of Listing") or "").lower())

g("meds_rows", 655, n_m, n_m == 655)
g("meds_columns", 8, len(cols_m), len(cols_m) == 8, "|".join(cols_m))
g("meds_therapeutic_areas", 16, len(area), len(area) == 16)
g("meds_applicants_distinct", 137, len(app_m), len(app_m) == 137)
g("meds_date_nonempty", 564, date_nonempty, date_nonempty == 564, "86.1% of 655")
g("meds_year_min", 2002, min(years_m), min(years_m) == 2002)
g("meds_year_max", 2026, max(years_m), max(years_m) == 2026)
g("meds_alt_listing_note", "informational", basis_alt, True, "alternative-listing rows (mostly no date)")

# ---------- gate 3: vaccine load (reuse P10 decoder) ----------
pq = []
with tarfile.open(VAX, "r:gz") as tf:
    for m in tf.getmembers():
        if not (m.isfile() and "/Binary-" in m.name and m.name.endswith(".json")):
            continue
        j = json.load(tf.extractfile(m))
        try:
            d = json.loads(base64.b64decode(j["data"]).decode("utf-8"))
        except Exception:
            continue
        if d.get("resourceType", "").endswith("/PreQualDBwithIds"):
            pq.append(d)

def man_text(d):
    return (d.get("manufacturer", {}) or {}).get("text")
def vt_code(d):
    try: return d["vaccineType"]["coding"][0].get("code")
    except Exception: return None
def vt_disp(d):
    try: return d["vaccineType"]["coding"][0].get("display")
    except Exception: return None

n_v = len(pq)
man_v = collections.Counter((man_text(d) or "").strip() for d in pq if (man_text(d) or "").strip())
vcodes = set(vt_code(d) for d in pq if vt_code(d))
vdisp = set(vt_disp(d) for d in pq if vt_disp(d))
years_v = [int(d["dateOfPrequal"][:4]) for d in pq if d.get("dateOfPrequal")]
commercial = [d.get("commercialName") for d in pq]
pref = set()
for d in pq:
    r = (d.get("productReference", {}) or {}).get("reference")
    if r: pref.add(r)

g("vax_prequal_records", 275, n_v, n_v == 275)
g("vax_manufacturers_distinct", 52, len(man_v), len(man_v) == 52)
g("vax_vaccineType_codes", 47, len(vcodes), len(vcodes) == 47)
g("vax_vaccineType_displays", 57, len(vdisp), len(vdisp) == 57)
g("vax_year_min", 1987, min(years_v), min(years_v) == 1987)
g("vax_year_max", 2025, max(years_v), max(years_v) == 2025)
g("vax_commercialName_distinct", "169 (non-unique)", len(set(commercial)), True, "use productReference as unit")
g("vax_productReference_distinct", 275, len(pref), len(pref) == 275, "analysis unit")

# ---------- write gate table ----------
with open(os.path.join(RES, "data_gate_P11.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["gate_item", "expected", "observed", "status", "note"])
    w.writeheader(); w.writerows(gate)

# ---------- applicant rosters (for country-coding pilot, read-only view) ----------
with open(os.path.join(RES, "_roster_meds.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["applicant", "n_products"])
    for name, n in app_m.most_common():
        w.writerow([name, n])
with open(os.path.join(RES, "_roster_vax.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["manufacturer", "n_products"])
    for name, n in man_v.most_common():
        w.writerow([name, n])

n_fail = sum(1 for x in gate if x["status"] == "FAIL")
print("data_gate_P11.csv written; gates=%d fail=%d" % (len(gate), n_fail))
print("MEDS sha:", sm)
print("VAX  sha:", sv)
print("meds rows=%d areas=%d applicants=%d date_nonempty=%d" % (n_m, len(area), len(app_m), date_nonempty))
print("vax records=%d manufacturers=%d vcodes=%d vdisp=%d productRef=%d" % (n_v, len(man_v), len(vcodes), len(vdisp), len(pref)))
