# ECO346 Assignment 3 (Python). Run:  python a3.py
# pip install geopandas pyogrio matplotlib pandas requests numpy
import io, numpy as np, pandas as pd, geopandas as gpd, requests
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

REG_NO = "FA24-BED-096"          # <-- apni registration number likho (last 3 digits use hote hain)
N = int(REG_NO[-3:]); K = ((N - 1) % 217) + 1

B = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
RAW = B + "external/wb_remittances_raw/"
def get(p):                         # read straight from the repo (no local copies)
    r = requests.get(B + p, timeout=120); r.raise_for_status(); return io.BytesIO(r.content)

world = gpd.read_file(get("geo/world_ne110.gpkg"))
raw   = pd.read_csv(get("external/wb_remittances_raw/API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"), skiprows=4)
meta  = pd.read_csv(get("external/wb_remittances_raw/Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"))
ctry  = pd.read_csv(get("countries.csv"))
wdi   = pd.read_csv(get("wdi_multi.csv"))

# ---------------- Q1.1 reshape + remove aggregates ----------------
raw = raw.loc[:, ~raw.columns.str.startswith("Unnamed")]
years = [c for c in raw.columns if c.isdigit()]
long = raw.melt(id_vars=["Country Name", "Country Code"], value_vars=years,
                var_name="year", value_name="remit")
long["year"] = long["year"].astype(int)
chk = long.merge(meta[["Country Code", "Region", "IncomeGroup"]], on="Country Code", how="left", indicator=True)
print("Q1.1 rows matched in metadata:", (chk["_merge"] == "both").sum(), "of", len(chk))
d = chk[chk["Region"].notna()].drop(columns="_merge")        # aggregates have no Region
print("Q1.1 economies remaining:", d["Country Code"].nunique())
v23 = d[(d.year == 2023) & d.remit.notna()]
print("Q1.1 with a 2023 value:", v23["Country Code"].nunique())

# ---------------- Q1.2 three joins ----------------
w23 = v23[["Country Code", "remit"]].rename(columns={"Country Code": "code"})
for key in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]:
    j = world.merge(w23, left_on=key, right_on="code", how="left")
    print(f"Q1.2 {key}: {j.remit.notna().sum()} of {len(world)} map units get a value")

# ---------------- Q1.3 anti-joins with the best key ----------------
best = "ISO_A3_EH"   # sabse zyada matches (143) isi key se aate hain
j = world.merge(w23, left_on=best, right_on="code", how="left")
print("\nQ1.3 map units with NO value (anti-join 1):")
print(j.loc[j.remit.isna(), ["ADMIN", "ISO_A3", "ISO_A3_EH", "ADM0_A3"]].to_string())
print("\nQ1.3 WB values not on map (anti-join 2):")
print(w23[~w23.code.isin(world[best])].merge(d[["Country Code", "Country Name"]].drop_duplicates(),
      left_on="code", right_on="Country Code")[["code", "Country Name", "remit"]].to_string())
world["key"] = world[best].where(world.ADMIN != "Kosovo", "XKX")  # Kosovo: key -99 on the map -> World Bank XKX
j = world.merge(w23, left_on="key", right_on="code", how="left")
print("Q1.3 final map units with a value:", j.remit.notna().sum())

# ---------------- Q1.4 focus country ----------------
fc = ctry.iloc[K - 1]
print(f"\nQ1.4 k={K}, focus country: {fc.country} ({fc.iso3})")
val = w23.loc[w23.code == fc.iso3, "remit"]
print("   2023 value:", round(val.iloc[0], 2) if len(val) else "no value")
print("   has a map unit after join:", bool(j.loc[j.key == fc.iso3].shape[0]))

# ---------------- Q1.5 map (Equal Earth, no Antarctica) ----------------
EA, WM = "EPSG:8857", "EPSG:3857"
def choropleth(ax, gdf, col, proj, title, cmap, norm=None, label=""):
    g = gdf[gdf.ADMIN != "Antarctica"].to_crs(proj)
    g[g[col].isna()].plot(ax=ax, color="#bdbdbd", edgecolor="white", linewidth=.3)
    kw = dict(norm=norm) if norm is not None else {}
    g[g[col].notna()].plot(ax=ax, column=col, cmap=cmap, edgecolor="white", linewidth=.3,
                           legend=True, legend_kwds={"label": label, "shrink": .6}, **kw)
    ax.set_title(title, fontsize=10); ax.axis("off")
    ax.text(.01, .02, f"Projection: {proj.replace('EPSG:8857','Equal Earth (EPSG:8857)').replace('EPSG:3857','Web Mercator (EPSG:3857)')}\nGray = no data",
            transform=ax.transAxes, fontsize=7)

T = "Personal remittances received, 2023 (% of GDP). Source: World Bank WDI (BX.TRF.PWKR.DT.GD.ZS)"
fig, ax = plt.subplots(figsize=(11, 6))
choropleth(ax, j, "remit", EA, T, "YlGnBu", label="% of GDP")
fig.savefig("figures/q1_map_equal_earth.svg", bbox_inches="tight"); plt.close(fig)

# ---------------- Q2 continent area shares ----------------
nw = world[world.ADMIN != "Antarctica"]
sh = pd.DataFrame({
    "Web Mercator %": nw.to_crs(WM).groupby(nw.CONTINENT).apply(lambda x: x.area.sum()),
    "Equal Earth %":  nw.to_crs(EA).groupby(nw.CONTINENT).apply(lambda x: x.area.sum())})
sh = (sh / sh.sum() * 100).round(1)
print("\nQ2.1 continent share of total area (excl. Antarctica):\n", sh.to_string())
fig, axs = plt.subplots(1, 2, figsize=(16, 6))
choropleth(axs[0], j, "remit", WM, "Web Mercator\n" + T, "YlGnBu", label="% of GDP")
choropleth(axs[1], j, "remit", EA, "Equal Earth\n" + T, "YlGnBu", label="% of GDP")
fig.savefig("figures/q2_mercator_vs_equal_earth.svg", bbox_inches="tight"); plt.close(fig)

# ---------------- Q3 change 2013 -> 2023 ----------------
p = d[d.year.isin([2013, 2023])].pivot(index="Country Code", columns="year", values="remit")
p = p.dropna(subset=[2013, 2023]); p["chg"] = p[2023] - p[2013]
ch = p[["chg"]].reset_index().rename(columns={"Country Code": "code"})
jc = world.merge(ch, left_on="key", right_on="code", how="left")
print("\nQ3.1 countries with a change (all):", len(ch), "| on the map:", jc.chg.notna().sum())
m = jc[jc.chg.notna()]
print("   falls on the map:", (m.chg < 0).sum(), "| falls (all):", (ch.chg < 0).sum())
print("   largest rise:", m.loc[m.chg.idxmax(), ["ADMIN", "chg"]].tolist())
print("   largest fall:", m.loc[m.chg.idxmin(), ["ADMIN", "chg"]].tolist())
x = ch.loc[ch.code == fc.iso3, "chg"]
print("   focus country change:", round(x.iloc[0], 2) if len(x) else "no change can be computed")
lim = m.chg.abs().max()                                      # symmetric limits -> equal sides
fig, ax = plt.subplots(figsize=(11, 6))
choropleth(ax, jc, "chg", EA, "Change in remittances received, 2013 to 2023 (percentage points of GDP). Source: World Bank WDI",
           "RdBu_r", norm=TwoSlopeNorm(vcenter=0, vmin=-lim, vmax=lim), label="pp of GDP (2023 minus 2013)")
fig.savefig("figures/q3_change_map.svg", bbox_inches="tight"); plt.close(fig)

# ---------------- Bonus: Dorling cartogram ----------------
pop = wdi[wdi.year == 2023][["iso3", "pop"]]
b = j.merge(pop, left_on="key", right_on="iso3", how="left")
b = b[b.ADMIN != "Antarctica"].dropna(subset=["pop"]).to_crs(EA)
xy = np.c_[b.geometry.centroid.x, b.geometry.centroid.y]
r = np.sqrt(b["pop"].values); r = r / r.max() * 1.6e6          # radius ~ sqrt(population), metres
c = xy.copy()
for _ in range(400):                                           # simple overlap-removal
    for i in range(len(c)):
        dv = c[i] - c; dist = np.hypot(dv[:, 0], dv[:, 1]); need = r[i] + r
        bad = (dist < need) & (np.arange(len(c)) != i)
        if bad.any():
            push = (dv[bad] / np.maximum(dist[bad, None], 1)) * ((need[bad] - dist[bad]) / 2)[:, None]
            c[i] += push.sum(0) * .5
            c[bad] -= push * .5
fig, ax = plt.subplots(figsize=(12, 6.5))
world[world.ADMIN != "Antarctica"].to_crs(EA).plot(ax=ax, color="#eeeeee", edgecolor="white", linewidth=.2)
vals = b["remit"].values; nd = np.isnan(vals)
sc = ax.scatter(c[:, 0], c[:, 1], s=(r / 1.6e6 * 38) ** 2, c=np.where(nd, np.nan, vals), cmap="YlGnBu",
                edgecolor="k", linewidth=.3, alpha=.9)
ax.scatter(c[nd, 0], c[nd, 1], s=(r[nd] / 1.6e6 * 38) ** 2, color="#bdbdbd", edgecolor="k", linewidth=.3)
plt.colorbar(sc, ax=ax, shrink=.6, label="% of GDP"); ax.axis("off")
ax.set_title("Dorling cartogram: remittances received, 2023 (% of GDP); circle size = population 2023. "
             "Sources: World Bank WDI", fontsize=10)
ax.text(.01, .02, "Projection: Equal Earth (EPSG:8857). Gray = no data", transform=ax.transAxes, fontsize=7)
fig.savefig("figures/bonus_dorling.svg", bbox_inches="tight"); plt.close(fig)
