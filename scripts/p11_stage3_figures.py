# -*- coding: utf-8 -*-
"""P11 Stage 3 - figures from frozen result CSVs (no recomputation, no causal language).

Titles follow the frozen wording exactly: "截至2026-12在册产品的认证日期分布".
Reads ONLY P11 results CSVs; writes figures into P11 results/figures/.

AI assistance disclosure: Hy4 (Tencent Hunyuan)
Run: <python> scripts/p11_stage3_figures.py
"""
import os, csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

P11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(P11, "results")
FIG = os.path.join(RES, "figures")
os.makedirs(FIG, exist_ok=True)
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

def read(name):
    with open(os.path.join(RES, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

# Fig1 / Fig2 - year distribution
yr = read("year_distribution.csv")
for ds, fname, n in [("medicines","Fig1_medicine_prequalification_dates.png",564),
                     ("vaccines","Fig2_vaccine_prequalification_dates.png",275)]:
    rows = [r for r in yr if r["dataset"]==ds]
    years = [int(r["year"]) for r in rows]; vals=[int(r["n"]) for r in rows]
    fig, ax = plt.subplots(figsize=(9,4.2))
    ax.bar(years, vals, color="#4472C4" if ds=="medicines" else "#70AD47", width=0.8)
    ax.set_title("截至2026-12在册产品的认证日期分布（%s，n=%d）" % ("药品" if ds=="medicines" else "疫苗", n))
    ax.set_xlabel("预认证日期所在年份"); ax.set_ylabel("产品条目数")
    ax.text(0.01, 0.95, "仅为当前在册产品的日期分布，非历年认证量",
            transform=ax.transAxes, fontsize=9, color="#666666", va="top")
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    fig.tight_layout()
    path=os.path.join(FIG,fname); fig.savefig(path,dpi=160); plt.close(fig)
    print("->",path)

# Fig3 - country composition, two panels (medicines / vaccines)
cs = read("country_shares.csv")
def grouped(ds):
    g={"India":0,"China":0,"Other":0,"uncertain":0}
    for r in cs:
        if r["dataset"]!=ds: continue
        c=r["country"]; n=int(r["n_products"])
        if c in ("India","China","uncertain"): g[c]+=n
        else: g["Other"]+=n
    return g
mg=grouped("medicines"); vg=grouped("vaccines")
fig, axes=plt.subplots(1,2,figsize=(11,4.6))
colors={"India":"#E15759","China":"#F28E2B","Other":"#4E79A7","uncertain":"#BAB0AC"}
for ax,g,title,total in [(axes[0],mg,"药品（n=655）",655),(axes[1],vg,"疫苗（n=275）",275)]:
    labels=[("India","印度"),("China","中国"),("Other","其他"),("uncertain","不确定")]
    ks=[k for k,_ in labels]; vs=[g[k] for k in ks]
    ax.pie(vs, labels=[lbl for _,lbl in labels], autopct=lambda p: f"{p:.1f}%",
           colors=[colors[k] for k in ks], startangle=90,
           textprops={"fontsize":10}, wedgeprops={"edgecolor":"white"})
    ax.set_title("国别构成："+title)
    ax.text(0,-1.35,f"（不确定={g['uncertain']}条，单列不剔除）",ha="center",fontsize=8,color="#666666")
fig.suptitle("WHO 预认证在册产品供应商国别构成（按产品条目加权）",fontsize=12)
fig.tight_layout(rect=[0,0,1,0.93])
p3=os.path.join(FIG,"Fig3_country_composition_medicines_vaccines.png"); fig.savefig(p3,dpi=160); plt.close(fig)
print("->",p3)
print("MED group:",mg,"  VAX group:",vg)
