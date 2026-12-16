"""Build the GitHub Pages site into docs/. Run from anywhere: python analysis/build_site.py"""
import json, zipfile
from pathlib import Path
import folium, geopandas as gpd, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from branca.element import Element

ROOT = Path(__file__).resolve().parents[1]
DATA, DOCS = ROOT / "data/processed", ROOT / "docs"
(DOCS / "maps").mkdir(parents=True, exist_ok=True)

projects = pd.read_csv(DATA / "ctcac_bayarea_cleaned.csv").merge(
    pd.read_csv(DATA / "ctcac_geocoded.csv"), on="row_id", how="left")
projects.loc[~projects.year_placed.between(1980, 2026), "year_placed"] = None  # drops the 2500 typo
located_sites = projects.dropna(subset=["lon", "lat"]).copy()
pts = gpd.GeoSeries(gpd.points_from_xy(located_sites.lon, located_sites.lat), crs=4326, index=located_sites.index).to_crs(3310)
faults = gpd.read_file(DATA / "ap_fault_zones_clean.gpkg").to_crs(3310)
liq = gpd.read_file(DATA / "hazards/liq.gpkg").to_crs(3310)
located_sites["km"] = pts.distance(faults.union_all()) / 1000
located_sites["liq"] = pts.intersects(liq.union_all())
located_sites["units"] = located_sites["Low Income Units"].fillna(0)

def geo(g, tol):
    g = g[["geometry"]].copy()
    g["geometry"] = g.simplify(tol)
    return json.loads(g.to_crs(4326).to_json())

sites = [[round(r.lat, 5), round(r.lon, 5), str(r["Project Name"]).replace("<", ""), int(r.units),
          None if pd.isna(r.year_placed) else int(r.year_placed), round(r.km, 3)]
         for _, r in located_sites.iterrows()]

def make(name, mode, lo, hi, step):
    m = folium.Map([37.85, -122.2], zoom_start=9, tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}", attr="Esri", prefer_canvas=True)
    if mode == "dist":
        folium.GeoJson(geo(liq, 80), name="Liquefaction zones", style_function=lambda _: {
            "color": "#8a63b8", "weight": 0, "fillOpacity": .35}).add_to(m)
    folium.GeoJson(geo(faults, 30), name="Alquist-Priolo fault zones", style_function=lambda _: {
        "color": "#de431c", "weight": 1, "fillOpacity": .35}).add_to(m)
    folium.LayerControl(collapsed=False).add_to(m)
    ui = """<div id="bar" style="position:fixed;z-index:999;left:10px;right:10px;bottom:22px;background:#121718;color:#e8eeee;
padding:10px;border-radius:6px;font:14px system-ui;box-shadow:0 1px 6px #0004">
<button id="play">Play</button> <input id="rng" type="range" min="LO" max="HI" step="STEP" value="HI"
 style="width:45%;vertical-align:middle" aria-label="LABEL"> <b id="out" aria-live="polite"></b>
<div>Orange: highlighted site. Blue: other site. Red-orange areas: fault zones.</div></div>""".replace(
        "LO", str(lo)).replace("STEP", str(step)).replace("HI", str(hi)).replace("LABEL", mode)
    js = """window.addEventListener('load',function(){
var S=DATA, mode='MODE', el=id=>document.getElementById(id), rng=el('rng'), timer;
var dots=S.map(r=>L.circleMarker([r[0],r[1]],{weight:0}).bindTooltip(
 r[2]+'<br>'+r[3]+' low-income units<br>'+(r[4]||'Year missing')+'<br>'+r[5].toFixed(2)+' km from a fault zone'));
function draw(){var v=+rng.value,n=0,k=0,u=0;
 S.forEach((r,i)=>{var p=dots[i];
  if(mode=='year' && !(r[4]&&r[4]<=v)){p.remove();return}
  var hot=r[5]<=(mode=='year'?1:v); n++; if(hot){k++;u+=r[3]}
  p.addTo(MAP).setStyle({fillColor:hot?'#e69f00':'#56b4e9',fillOpacity:hot?.95:.45});
  p.setRadius(mode=='year'&&r[4]==v?8:4)});
 el('out').textContent=mode=='year'
  ? 'Through '+v+': '+n+' sites, '+k+' within 1 km'
  : 'Within '+v.toFixed(2)+' km: '+k+' of '+n+' sites, '+u.toLocaleString()+' units'}
function stop(){clearInterval(timer);timer=null;el('play').textContent='Play'}
el('play').onclick=()=>{if(timer)return stop(); if(+rng.value>=+rng.max)rng.value=rng.min; draw();
 el('play').textContent='Pause';
 timer=setInterval(()=>{rng.stepUp();draw();if(+rng.value>=+rng.max)stop()},450)};
rng.oninput=()=>{stop();draw()}; draw()});""".replace("DATA", json.dumps(sites)).replace(
        "MODE", mode).replace("MAP", m.get_name())
    m.get_root().html.add_child(Element(ui))
    m.get_root().script.add_child(Element(js))
    m.save(DOCS / "maps" / name)

make("timeline.html", "year", 1990, int(located_sites.year_placed.max()), 1)
make("distance.html", "dist", 0, 5, .25)


IMG = DOCS / "img"; IMG.mkdir(exist_ok=True)
(IMG / "hero.png").write_bytes((ROOT / "analysis/hero.png").read_bytes())  # title skyline, from our slides
BLUE, ORANGE = "#0173b2", "#de8f05"  # seaborn colorblind palette

def save_chart(axis, filename, title, xlabel, ylabel=""):
    axis.set(title=title, xlabel=xlabel, ylabel=ylabel)
    axis.spines[["top", "right"]].set_visible(False)
    axis.figure.tight_layout(); axis.figure.savefig(IMG / filename, dpi=150); plt.close(axis.figure)

def dot_plot(table, filename, title, xlabel, labels):
    axis = plt.subplots(figsize=(8, 4.5))[1]
    for column, color, marker, label in zip(table.columns, [BLUE, ORANGE], "os", labels):
        axis.scatter(table[column], table.index, color=color, marker=marker, label=label)
    axis.set_xlim(0, 100); axis.legend(frameon=False)
    save_chart(axis, filename, title, xlabel)

with zipfile.ZipFile(next((ROOT / "data/raw").glob("2018thru2022-050*.zip"))) as archive:
    member = next(n for n in archive.namelist() if n.endswith("Table8.csv"))
    chas = pd.read_csv(archive.open(member), encoding="latin1")
counties = located_sites.county.unique()
chas = chas[chas.name.isin([f"{c} County, California" for c in counties])]
chas.index = chas.name.str.replace(" County, California", "")
tenure = pd.DataFrame({
    "owners": 100 * chas[["T8_est3", "T8_est16", "T8_est29"]].sum(axis=1) / chas.T8_est2,
    "renters": 100 * chas[["T8_est69", "T8_est82", "T8_est95"]].sum(axis=1) / chas.T8_est68}).sort_values("renters")
dot_plot(tenure, "tenure.png", "Low-income households by tenure, Bay Area counties, 2018–2022",
         "Households at or below 80% of HAMFI (%)", ["Owners", "Renters"])

near_mask = located_sites.km <= 1
units = located_sites.groupby("county").units.sum()
unit_share = (100 * located_sites[near_mask].groupby("county").units.sum() / units).fillna(0).sort_values()
axis = plt.subplots(figsize=(8, 4.5))[1]
axis.bar_label(axis.barh(unit_share.index, unit_share, color=BLUE), fmt="%.0f%%")
save_chart(axis, "county.png", "CTCAC low-income units within 1 km of a fault zone", "Share of county’s mapped units (%)")

hazard = located_sites.assign(near=100 * near_mask, liquefaction=100 * located_sites.liq).groupby("county")[["near", "liquefaction"]].mean()
dot_plot(hazard.sort_values("liquefaction"), "hazards.png", "CTCAC project sites by hazard, 1990–2026 records",
         "Share of county’s mapped sites (%)", ["Within 1 km of fault zone", "Inside a liquefaction polygon"])

yearly = located_sites.dropna(subset=["year_placed"]).assign(near=near_mask).pivot_table(
    index="year_placed", columns="near", values="units", aggfunc="sum", fill_value=0)
yearly.index = yearly.index.astype(int)
axis = plt.subplots(figsize=(8, 4.5))[1]
axis.bar(yearly.index, yearly[False], color=BLUE, label="Farther than 1 km")
axis.bar(yearly.index, yearly[True], bottom=yearly[False], color=ORANGE, label="Within 1 km")
axis.legend(frameon=False)
save_chart(axis, "years.png", "Bay Area CTCAC units by year placed in service", "Year", "Low-income units (count)")

no_location = projects.lon.isna(); no_year = projects.year_placed.isna()
def rate_rows(column):
    table = pd.DataFrame({"g": projects[column].str.title(), "loc": no_location, "yr": no_year}).groupby("g")[["loc", "yr"]].mean()
    return "".join(f"<tr><th>{g}<td>{r['loc']:.0%}<td>{r['yr']:.0%}" for g, r in table.iterrows())
near_count, missing_count = int(near_mask.sum()), int(no_location.sum())
values = dict(N=f"{len(located_sites):,}", TOTAL=f"{len(projects):,}", MISS=str(missing_count),
    NOYEAR=str(int(no_year.sum())), UNITMISS=str(int(projects["Low Income Units"].isna().sum())),
    LOW=f"{near_count / len(projects):.1%}", HIGH=f"{(near_count + missing_count) / len(projects):.1%}",
    NEAR=f"{near_mask.mean():.1%}", LIQ=f"{located_sites.liq.mean():.1%}",
    COUNTYROWS=rate_rows("county"), TYPEROWS=rate_rows("Construction Type"), STAGEROWS=rate_rows("Application Stage"),
    R0=f"{tenure.renters.min():.0f}", R1=f"{tenure.renters.max():.0f}",
    O0=f"{tenure.owners.min():.0f}", O1=f"{tenure.owners.max():.0f}",
    SHARES=", ".join(f"{c} {v:.0f}%" for c, v in unit_share[::-1].head(4).items()))
html = (ROOT / "analysis/site_template.html").read_text(encoding="utf-8")
for key, value in values.items():
    html = html.replace("{{" + key + "}}", value)
(DOCS / "index.html").write_text(html, encoding="utf-8")
(DOCS / ".nojekyll").touch()
print(values["LOW"], values["HIGH"], values["R0"], values["R1"], values["O0"], values["O1"], values["SHARES"], "{{" in html)
