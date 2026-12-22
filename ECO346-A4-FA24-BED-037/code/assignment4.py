# ECO346 Assignment 4 - Food insecurity across Pakistan's districts
# FA24-BED-037
# Needs: pip install geopandas pandas numpy matplotlib mapclassify
# Run from the main folder of the repository:  python code/assignment4.py

import os
import numpy as np
import pandas as pd
import geopandas as gpd
import mapclassify
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIG = "figures"
os.makedirs(FIG, exist_ok=True)
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["hatch.linewidth"] = 0.7

GRAY = "#c9c9c9"                       # not surveyed
REDS = ["#fee5d9", "#fcae91", "#fb6a4a", "#cb181d", "#67000d"]      # one hue, light to dark
# equal-area projection centred on Pakistan, so district sizes are comparable
LAEA = "+proj=laea +lat_0=30 +lon_0=69.5 +datum=WGS84 +units=m"
PROJ = "Projection: Lambert azimuthal equal-area (centre 30N, 69.5E)"
TITLE = "Food-insecure households (4 or more of 8 FIES items), 2019-20"
SOURCE = "Source: PSLM 2019-20"

# ---------------------------------------------------------------- read data
dist_map = gpd.read_file(BASE + "geo/pak_districts_pslm2019.gpkg")
cols = ["psu", "dist_code", "hhweight", "fies_raw"]
hh = pd.read_csv(BASE + "pslm_hh_subset.csv", usecols=cols)
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")

# focus district
N = 37
k = ((N - 1) % 126) + 1
focus = codes.iloc[k - 1]              # -1 because Python counts from 0
print("Focus district: k =", k, focus["dist_code"], focus["pslm_name"])

# ================================================================ Question 1
valid = hh[hh["fies_raw"].notna()].copy()               # drop households with missing FIES
valid["insecure"] = (valid["fies_raw"] >= 4).astype(int)
valid["w_insecure"] = valid["insecure"] * valid["hhweight"]
valid["w2"] = valid["hhweight"] ** 2

g = valid.groupby("dist_code")
res = pd.DataFrame({
    "share": 100 * g["w_insecure"].sum() / g["hhweight"].sum(),      # weighted share, %
    "n_valid": g.size(),
    "n_insecure": g["insecure"].sum(),
    "n_eff": g["hhweight"].sum() ** 2 / g["w2"].sum()})              # effective sample size
res["n_hh"] = hh.groupby("dist_code").size()                         # all households in the file

m = dist_map.merge(res, left_on="dist_code", right_index=True, how="left").to_crs(LAEA)
small = m["n_hh"] < 50
print("\nQ1 households in file:", len(hh), "| missing FIES:", hh["fies_raw"].isna().sum())
print("   map units:", len(m), "| with a value:", m["share"].notna().sum())
print("   districts with fewer than 50 households:", small.sum())
print(m.loc[small, ["district", "n_hh", "share"]].round(1).to_string(index=False))
print("   not surveyed:", list(m.loc[m["share"].isna(), "district"]))

# ================================================================ Question 2
v = m["share"].dropna()
q = mapclassify.Quantiles(v, k=5)
fj = mapclassify.FisherJenks(v, k=5)
m.loc[v.index, "class_q"] = q.yb + 1
m.loc[v.index, "class_fj"] = fj.yb + 1
print("\nQ2 minimum:", round(v.min(), 1))
print("   quantile breaks (top of each class):    ", q.bins.round(1), "districts:", q.counts)
print("   Fisher-Jenks breaks (top of each class):", fj.bins.round(1), "districts:", fj.counts)


def classes(ax, col):
    """District map colored by class number, gray where not surveyed, hatched where n < 50."""
    m.plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.4)
    for c in range(1, 6):
        m[m[col] == c].plot(ax=ax, color=REDS[c - 1], edgecolor="white", linewidth=0.4)
    m[small].plot(ax=ax, facecolor="none", edgecolor="black", hatch="////", linewidth=1.0)
    ax.set_axis_off()


def class_legend(ax, bins, counts):
    lows = [v.min()] + list(bins[:-1])
    h = [Patch(facecolor=REDS[i], edgecolor="#8a8a8a", linewidth=0.5,
               label=f"{lows[i]:.1f} to {bins[i]:.1f}  ({counts[i]} districts)") for i in range(5)]
    h += [Patch(facecolor=GRAY, label="Not surveyed"),
          Patch(facecolor="white", edgecolor="black", hatch="////", label="Fewer than 50 households")]
    ax.legend(handles=h, title="% of households", loc="upper left", bbox_to_anchor=(0.0, 1.0),
              frameon=False, fontsize=8.5, title_fontsize=9)


def header(fig, title, extra=""):
    fig.suptitle(title, fontsize=14, fontweight="bold", x=0.02, y=0.985, ha="left")
    fig.text(0.02, 0.925, f"{SOURCE}, weighted.  {PROJ}.{extra}", fontsize=9.5, color="#444444")


fig, axs = plt.subplots(1, 2, figsize=(14, 7.6))
for ax, col, c, name in [(axs[0], "class_q", q, "Quantile breaks"), (axs[1], "class_fj", fj, "Fisher-Jenks breaks")]:
    classes(ax, col)
    ax.set_title(name, fontsize=12)
    class_legend(ax, c.bins, c.counts)
    pt = m[m["dist_code"] == focus["dist_code"]].geometry.iloc[0].representative_point()
    ax.annotate("Chakwal\n(focus district)", (pt.x, pt.y), xytext=(105, -95), textcoords="offset points",
                fontsize=9, ha="center", arrowprops=dict(arrowstyle="-", color="black", linewidth=0.9))
header(fig, TITLE)
fig.subplots_adjust(left=0.02, right=0.98, top=0.87, bottom=0.02, wspace=0.03)
fig.savefig(f"{FIG}/q2_quantile_vs_fisher_jenks.svg", bbox_inches="tight")

# ================================================================ Question 3
names = {1: "Khyber Pakhtunkhwa", 2: "Punjab (with Islamabad)", 3: "Sindh", 4: "Balochistan"}
valid = valid.merge(dist_map[["dist_code", "pslm_prov"]], on="dist_code", how="left")
p = valid.groupby("pslm_prov")[["w_insecure", "hhweight"]].sum()
prov = 100 * p["w_insecure"] / p["hhweight"]
print("\nQ3 provincial shares (%)")
for c in prov.index:
    print("  ", names[int(c)], round(prov[c], 1))
national = 100 * valid["w_insecure"].sum() / valid["hhweight"].sum()
print("   all four provinces together:", round(national, 1))

prov_map = m[m["pslm_prov"].notna()].dissolve("pslm_prov")[["geometry"]]
prov_map["share"] = prov
fig, axs = plt.subplots(1, 2, figsize=(14, 7.6))
cmap, norm = LinearSegmentedColormap.from_list("reds", REDS), Normalize(0, 60)     # one scale for both maps
for ax, gdf, name in [(axs[0], prov_map, "Provinces"), (axs[1], m[m["share"].notna()], "Districts")]:
    m.plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.4)
    gdf.plot(ax=ax, column="share", cmap=cmap, norm=norm, edgecolor="white", linewidth=0.4)
    ax.set_title(name, fontsize=12)
    ax.set_axis_off()
short = {1: "Khyber\nPakhtunkhwa", 2: "Punjab", 3: "Sindh", 4: "Balochistan"}
for c, row in prov_map.iterrows():
    pt = row.geometry.representative_point()
    axs[0].text(pt.x, pt.y, f"{short[int(c)]}\n{row['share']:.1f}%", ha="center", va="center", fontsize=9.5)
m[small].plot(ax=axs[1], facecolor="none", edgecolor="black", hatch="////", linewidth=1.0)
axs[1].legend(handles=[Patch(facecolor=GRAY, label="Not surveyed"),
                       Patch(facecolor="white", edgecolor="black", hatch="////", label="Fewer than 50 households")],
              loc="upper left", frameon=False, fontsize=9)
axs[0].legend(handles=[Patch(facecolor=GRAY, label="Not surveyed")], loc="upper left", frameon=False, fontsize=9)
header(fig, TITLE, "  Islamabad is grouped with Punjab.")
fig.subplots_adjust(left=0.02, right=0.98, top=0.87, bottom=0.1, wspace=0.03)
cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=fig.add_axes([0.3, 0.06, 0.4, 0.022]),
                  orientation="horizontal")
cb.set_label("% of households (same scale on both maps)", fontsize=9)
cb.outline.set_visible(False)
fig.savefig(f"{FIG}/q3_province_vs_district.svg", bbox_inches="tight")

# ================================================================ Question 4
# 95% Wilson interval, using the effective sample size because of the weights
z, ph, n = 1.96, m["share"] / 100, m["n_eff"]
mid = (ph + z**2 / (2 * n)) / (1 + z**2 / n)
half = z * np.sqrt(ph * (1 - ph) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
m["low"], m["high"] = 100 * (mid - half), 100 * (mid + half)
f = m[m["dist_code"] == focus["dist_code"]].iloc[0]
print("\nQ4", f["district"], "| share", round(f["share"], 1), "| households", int(f["n_hh"]),
      "| with FIES", int(f["n_valid"]), "| food insecure", int(f["n_insecure"]),
      "| PSUs", hh.loc[hh["dist_code"] == f["dist_code"], "psu"].nunique())
print("   class: quantile", int(f["class_q"]), ", Fisher-Jenks", int(f["class_fj"]))
print("   95% interval:", round(f["low"], 1), "to", round(f["high"], 1))

# ================================================================ Question 5: redesign
fig, axs = plt.subplots(1, 4, figsize=(16, 9.5), sharex=True)
for ax, c in zip(axs, [4, 3, 2, 1]):
    d = m[m["pslm_prov"] == c].sort_values("share").reset_index(drop=True)
    y = np.arange(len(d)) + (37 - len(d))                 # line the panels up at the top
    few = d["n_hh"] < 50
    ax.axvline(national, color="#555555", linewidth=1, linestyle="--", zorder=1)
    ax.hlines(y, d["low"], d["high"], color="#b9b9b9", linewidth=2, zorder=2)
    ax.scatter(d.loc[~few, "share"], y[~few], s=30, color="#cb181d", zorder=3)
    ax.scatter(d.loc[few, "share"], y[few], s=34, facecolor="white", edgecolor="#cb181d", linewidth=1.5, zorder=3)
    ax.set_yticks(y, d["district"], fontsize=7.8)
    for lab, name in zip(ax.get_yticklabels(), d["district"]):
        if name == f["district"]:
            lab.set_fontweight("bold")
    ax.set_ylim(-1, 37.2)
    ax.set_title(f"{names[c]}: {prov[c]:.1f}%", fontsize=11, loc="left")
    ax.set_xlabel("% of households")
    ax.set_xlim(0, 80)
    ax.grid(axis="x", color="#ececec"); ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
fig.suptitle(TITLE + ": how sure are we?", fontsize=14, fontweight="bold", x=0.02, y=0.985, ha="left")
fig.text(0.02, 0.94, f"{SOURCE}, weighted.  Districts sorted within each province; unsurveyed districts are not shown.",
         fontsize=9.5, color="#444444")
fig.legend(handles=[Line2D([], [], marker="o", linestyle="", color="#cb181d", label="Estimate"),
                    Line2D([], [], marker="o", linestyle="", markerfacecolor="white", markeredgecolor="#cb181d",
                           markeredgewidth=1.5, label="Estimate, fewer than 50 households"),
                    Line2D([], [], color="#b9b9b9", linewidth=2, label="95% interval"),
                    Line2D([], [], color="#555555", linestyle="--", linewidth=1, label=f"All surveyed districts: {national:.1f}%")],
           loc="lower center", ncol=4, frameon=False, fontsize=9.5)
fig.subplots_adjust(left=0.08, right=0.985, top=0.89, bottom=0.1, wspace=0.62)
fig.savefig(f"{FIG}/q5_redesign_dot_interval.svg", bbox_inches="tight")

lay, awa = m[m["district"] == "Layyah"].iloc[0], m[m["district"] == "Awaran"].iloc[0]
kas, she = m[m["district"] == "Kasur"].iloc[0], m[m["district"] == "Sherani"].iloc[0]
print("\nQ5 intervals")
for t in (awa, lay, kas, she):
    print("  ", t["district"], round(t["share"], 1), "n =", int(t["n_hh"]), "interval", round(t["low"], 1), "to", round(t["high"], 1))
top = m[m["class_q"] == 5]
print("   quantile class 5 runs from", round(top["share"].min(), 1), "to", round(top["share"].max(), 1))
m.drop(columns="geometry")[["dist_code", "district", "province", "share", "low", "high", "n_hh", "n_valid", "class_q", "class_fj"]]\
    .round(2).to_csv("district_results.csv", index=False)
print("\nDone: figures saved in", FIG)
