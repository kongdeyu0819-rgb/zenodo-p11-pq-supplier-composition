# -*- coding: utf-8 -*-
"""P11 Stage 3 - descriptive measurement ONLY (no causal inference, no p-values).

Reads P10 raw (read-only) + P11 country map. Writes ONLY into P11 results/.
Outputs: concentration (HHI/CR4/CR8, dual denominators), therapeutic-area
distribution, country shares (product-weighted primary + firm-count parallel),
year distributions. Figures generated in a separate script from these CSVs.

Denominators kept SEPARATE, never merged:
  medicines: all 655 / dated 564 ; vaccines: 275 (date 100%)
Suppliers = legal entities after standard_name consolidation.

AI assistance disclosure: Hy4 (Tencent Hunyuan)
Run: <python> scripts/p11_stage3_measure.py
"""
import os, csv, re, tarfile, base64, json
from collections import Counter, defaultdict

P11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P10 = os.path.join(os.path.dirname(P11), "论文P10_WHO_PQ认证采购效应_2026-12-10")
RES = os.path.join(P11, "results")
MEDS = os.path.join(P10, "data", "raw", "pq_meds_export.csv")
VAX = os.path.join(P10, "data", "raw", "vax_package.tgz")
os.makedirs(RES, exist_ok=True)

def wcsv(name, fieldnames, rows):
    path = os.path.join(RES, name)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames); w.writeheader(); w.writerows(rows)
    return path

def year_of(s):
    m = re.findall(r"(?:19|20)\d{2}", s or "")
    return int(m[-1]) if m else None

# ---------- country map ----------
cmap = {}
with open(os.path.join(RES, "applicant_country_map.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        cmap[(r["dataset"], re.sub(r"\s+"," ",r["raw_name"]).strip())] = r

# ---------- medicines ----------
with open(MEDS, encoding="utf-8-sig", newline="") as f:
    meds = list(csv.DictReader(f))

def med_supplier(raw):
    r = cmap.get(("M", re.sub(r"\s+"," ",raw).strip()))
    return (r["standard_name"], r["country"], r["verdict"]) if r else (raw, "uncertain", "uncertain")

# supplier consolidation for concentration (by standard_name legal entity)
med_ent_all = Counter(); med_ent_dated = Counter()
area_all = Counter(); area_dated = Counter()
country_prod = Counter(); country_firm = defaultdict(set)
verdict_prod = Counter()
year_dist = Counter()
for r in meds:
    raw = (r.get("Applicant") or "").strip()
    ent, country, verdict = med_supplier(raw)
    d = (r.get("Date of Prequalification") or "").strip()
    yr = year_of(d)
    area = (r.get("Therapeutic Area") or "").strip() or "(blank)"
    med_ent_all[ent] += 1
    country_prod[country] += 1
    verdict_prod[verdict] += 1
    if verdict in ("confirmed", "probable"):
        country_firm[country].add(ent)
    area_all[area] += 1
    if yr:
        med_ent_dated[ent] += 1
        area_dated[area] += 1
        year_dist[yr] += 1

def concentration(counter):
    total = sum(counter.values())
    shares = sorted((n/total for n in counter.values()), reverse=True)
    hhi = sum(s*s for s in shares)
    cr4 = sum(shares[:4]); cr8 = sum(shares[:8])
    return total, len(counter), hhi, cr4, cr8, shares

m_all = concentration(med_ent_all)
m_dated = concentration(med_ent_dated)

# ---------- vaccines ----------
pq = []
with tarfile.open(VAX, "r:gz") as tf:
    for mem in tf.getmembers():
        if not (mem.isfile() and "/Binary-" in mem.name and mem.name.endswith(".json")):
            continue
        j = json.load(tf.extractfile(mem))
        try:
            d = json.loads(base64.b64decode(j["data"]).decode("utf-8"))
        except Exception:
            continue
        if d.get("resourceType", "").endswith("/PreQualDBwithIds"):
            pq.append(d)

def man_text(d):
    return (d.get("manufacturer", {}) or {}).get("text") or ""
def vt_disp(d):
    try: return d["vaccineType"]["coding"][0].get("display") or "(blank)"
    except Exception: return "(blank)"

vax_ent = Counter(); vax_area = Counter(); vax_country_prod = Counter()
vax_country_firm = defaultdict(set); vax_verdict = Counter(); vax_year = Counter()
for d in pq:
    raw = man_text(d)
    r = cmap.get(("V", re.sub(r"\s+"," ",raw).strip()))
    ent, country, verdict = (r["standard_name"], r["country"], r["verdict"]) if r else (raw, "uncertain", "uncertain")
    vax_ent[ent] += 1
    vax_area[vt_disp(d)] += 1
    vax_country_prod[country] += 1
    vax_verdict[verdict] += 1
    if verdict in ("confirmed", "probable"):
        vax_country_firm[country].add(ent)
    dop = d.get("dateOfPrequal", "")
    if dop: vax_year[int(dop[:4])] += 1

v_all = concentration(vax_ent)

# ---------- Tab1/Tab2 concentration ----------
def conc_rows(label, res, denom_note):
    total, nent, hhi, cr4, cr8, _ = res
    return [
        {"dataset": label, "denominator": denom_note, "n_products": total, "n_legal_entities": nent,
         "metric": "HHI_sum_sq", "value": round(hhi, 6), "value_x10000": round(hhi*10000, 1)},
        {"dataset": label, "denominator": denom_note, "n_products": total, "n_legal_entities": nent,
         "metric": "CR4", "value": round(cr4, 6), "value_x10000": ""},
        {"dataset": label, "denominator": denom_note, "n_products": total, "n_legal_entities": nent,
         "metric": "CR8", "value": round(cr8, 6), "value_x10000": ""},
    ]
conc = []
conc += conc_rows("medicines", m_all, "all 655 rows")
conc += conc_rows("medicines", m_dated, "dated 564 rows (86.1%)")
conc += conc_rows("vaccines", v_all, "all 275 productReference (date 100%)")
wcsv("concentration_summary.csv",
     ["dataset","denominator","n_products","n_legal_entities","metric","value","value_x10000"], conc)

# top suppliers table (all rows, by consolidated entity)
def top_rows(counter, label, denom):
    total = sum(counter.values())
    rows = []
    for i, (ent, n) in enumerate(counter.most_common(), 1):
        rows.append({"dataset": label, "denominator": denom, "rank": i,
                     "legal_entity": ent, "n_products": n, "share": round(n/total, 6)})
    return rows
supp = []
supp += top_rows(med_ent_all, "medicines", "all 655")
supp += top_rows(med_ent_dated, "medicines", "dated 564")
supp += top_rows(vax_ent, "vaccines", "all 275")
wcsv("supplier_shares.csv", ["dataset","denominator","rank","legal_entity","n_products","share"], supp)

# ---------- Tab3 therapeutic area ----------
ta_rows = []
for area, n in area_all.most_common():
    ta_rows.append({"dataset":"medicines","stratum":area,"n_products":n,
                    "share":round(n/655,6),"denominator":"all 655"})
wcsv("therapeutic_area_meds.csv", ["dataset","stratum","n_products","share","denominator"], ta_rows)
vt_rows = []
for disp, n in vax_area.most_common():
    vt_rows.append({"dataset":"vaccines","stratum":disp,"n_products":n,
                    "share":round(n/275,6),"denominator":"all 275"})
wcsv("vaccine_type_dist.csv", ["dataset","stratum","n_products","share","denominator"], vt_rows)

# ---------- Tab4 country shares ----------
def country_rows(label, prod, firm, nprod):
    rows = []
    for country, n in prod.most_common():
        rows.append({"dataset":label,"country":country,"n_products":n,
                     "product_share":round(n/nprod,6),
                     "n_firms":len(firm.get(country,set())) if country!="uncertain" else "",
                     "primary_basis":"product-weighted"})
    return rows
crows = []
crows += country_rows("medicines", country_prod, country_firm, 655)
crows += country_rows("vaccines", vax_country_prod, vax_country_firm, 275)
wcsv("country_shares.csv", ["dataset","country","n_products","product_share","n_firms","primary_basis"], crows)

# firm-count parallel (confirmed+probable only, uncertain excluded)
fc_rows = []
for ds, firm in [("medicines", country_firm), ("vaccines", vax_country_firm)]:
    tot = sum(len(v) for k,v in firm.items() if k!="uncertain")
    for country, s in sorted(firm.items(), key=lambda kv: -len(kv[1])):
        if country=="uncertain": continue
        fc_rows.append({"dataset":ds,"country":country,"n_firms":len(s),
                        "firm_share":round(len(s)/tot,6),"denominator":"firms with country resolved"})
wcsv("country_firm_counts.csv", ["dataset","country","n_firms","firm_share","denominator"], fc_rows)

# verdict / coverage
cov_rows = []
for ds, vc, tot in [("medicines", verdict_prod, 655), ("vaccines", vax_verdict, 275)]:
    for v in ["confirmed","probable","uncertain"]:
        cov_rows.append({"dataset":ds,"verdict":v,"n_firms":vc[v],"n_products_affected":""})
# firm-level coverage from map
from collections import Counter as C
firm_verd = {"M":C(), "V":C()}
with open(os.path.join(RES,"applicant_country_map.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        firm_verd["M" if r["dataset"]=="M" else "V"][r["verdict"]] += 1
cov2=[]
for ds,key in [("medicines","M"),("vaccines","V")]:
    tot=sum(firm_verd[key].values())
    for v in ["confirmed","probable","uncertain"]:
        cov2.append({"dataset":ds,"verdict":v,"n_firms":firm_verd[key][v],
                     "share_of_firms":round(firm_verd[key][v]/tot,6),"n_firms_total":tot})
wcsv("country_coverage.csv", ["dataset","verdict","n_firms","share_of_firms","n_firms_total"], cov2)

# ---------- year distributions ----------
yr_rows=[]
for y in sorted(year_dist): yr_rows.append({"dataset":"medicines","year":y,"n":year_dist[y]})
for y in sorted(vax_year): yr_rows.append({"dataset":"vaccines","year":y,"n":vax_year[y]})
wcsv("year_distribution.csv", ["dataset","year","n"], yr_rows)

# undated breakdown
wcsv("undated_breakdown.csv", ["dataset","reason","n"], [
    {"dataset":"medicines","reason":"Alternative Listing (no PQ date)",
     "n":sum(1 for r in meds if not (r.get("Date of Prequalification") or "").strip() and "alternative" in (r.get("Basis of Listing") or "").lower())},
    {"dataset":"medicines","reason":"blank date (non-alternative)",
     "n":sum(1 for r in meds if not (r.get("Date of Prequalification") or "").strip() and "alternative" not in (r.get("Basis of Listing") or "").lower())},
])

# ---------- console summary ----------
def fmt(tag,res):
    t,n,h,c4,c8,_=res
    print(f"{tag}: n={t} entities={n} HHI={h:.4f} (x10000={h*10000:.0f}) CR4={c4:.4f} CR8={c8:.4f}")
fmt("MED all-655",m_all); fmt("MED dated-564",m_dated); fmt("VAX all-275",v_all)
print("MED area top:", area_all.most_common(5))
print("MED country top:", country_prod.most_common(8))
print("VAX country top:", vax_country_prod.most_common(8))
print("firm verdict:", {k:dict(v) for k,v in firm_verd.items()})
print("WROTE: concentration_summary.csv supplier_shares.csv therapeutic_area_meds.csv vaccine_type_dist.csv country_shares.csv country_firm_counts.csv country_coverage.csv year_distribution.csv undated_breakdown.csv")
