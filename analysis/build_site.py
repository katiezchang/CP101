"""Build the GitHub Pages site into docs/. Run from anywhere: python analysis/build_site.py"""
import json
from pathlib import Path
import folium, geopandas as gpd, pandas as pd
from branca.element import Element

ROOT = Path(__file__).resolve().parents[1]
DATA, DOCS = ROOT / "data/processed", ROOT / "docs"
(DOCS / "maps").mkdir(parents=True, exist_ok=True)

d = pd.read_csv(DATA / "ctcac_bayarea_cleaned.csv").merge(
    pd.read_csv(DATA / "ctcac_geocoded.csv"), on="row_id", how="left")
d.loc[~d.year_placed.between(1980, 2026), "year_placed"] = None  # drops the 2500 typo
s = d.dropna(subset=["lon", "lat"]).copy()
pts = gpd.GeoSeries(gpd.points_from_xy(s.lon, s.lat), crs=4326, index=s.index).to_crs(3310)
faults = gpd.read_file(DATA / "ap_fault_zones_clean.gpkg").to_crs(3310)
liq = gpd.read_file(DATA / "hazards/liq.gpkg").to_crs(3310)
s["km"] = pts.distance(faults.union_all()) / 1000
s["liq"] = pts.intersects(liq.union_all())
s["units"] = s["Low Income Units"].fillna(0)

def geo(g, tol):
    g = g[["geometry"]].copy()
    g["geometry"] = g.simplify(tol)
    return json.loads(g.to_crs(4326).to_json())

sites = [[round(r.lat, 5), round(r.lon, 5), str(r["Project Name"]).replace("<", ""), int(r.units),
          None if pd.isna(r.year_placed) else int(r.year_placed), round(r.km, 3)]
         for _, r in s.iterrows()]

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
<div>Orange: highlighted site. Teal: other site. Red-orange areas: fault zones.</div></div>""".replace(
        "LO", str(lo)).replace("STEP", str(step)).replace("HI", str(hi)).replace("LABEL", mode)
    js = """window.addEventListener('load',function(){
var S=DATA, mode='MODE', el=id=>document.getElementById(id), rng=el('rng'), timer;
var dots=S.map(r=>L.circleMarker([r[0],r[1]],{weight:0}).bindTooltip(
 r[2]+'<br>'+r[3]+' low-income units<br>'+(r[4]||'Year missing')+'<br>'+r[5].toFixed(2)+' km from a fault zone'));
function draw(){var v=+rng.value,n=0,k=0,u=0;
 S.forEach((r,i)=>{var p=dots[i];
  if(mode=='year' && !(r[4]&&r[4]<=v)){p.remove();return}
  var hot=r[5]<=(mode=='year'?1:v); n++; if(hot){k++;u+=r[3]}
  p.addTo(MAP).setStyle({fillColor:hot?'#ff6a3d':'#6fa8a9',fillOpacity:hot?.95:.45});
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

make("timeline.html", "year", 1990, int(s.year_placed.max()), 1)
make("distance.html", "dist", 0, 5, .25)

def pct(mask): return f"{mask.mean():.1%}"
county = s.groupby("county").agg(sites=("km", "size"), near=("km", lambda x: (x <= 1).mean()),
                                 liq=("liq", "mean"))
county["missing"] = d.assign(m=d.lon.isna()).groupby("county").m.mean()
rows = "".join(f"<tr><th>{c}<td>{r.sites:.0f}<td>{r.near:.0%}<td>{format(r.liq, ".0%") if r.liq else "No data"}<td>{r.missing:.0%}"
               for c, r in county.sort_values("near", ascending=False).iterrows())
values = dict(TOTAL=f"{len(d):,}", N=f"{len(s):,}", MISS=f"{d.lon.isna().sum()}",
              NOYEAR=f"{d.year_placed.isna().sum()}", NEAR=pct(s.km <= 1), LIQ=pct(s.liq),
              HALF=pct(s.km <= .5), TWO=pct(s.km <= 2), ROWS=rows)
html = (ROOT / "analysis/site_template.html").read_text(encoding="utf-8")
for key, val in values.items():
    html = html.replace("{{" + key + "}}", val)
(DOCS / "index.html").write_text(html, encoding="utf-8")
(DOCS / ".nojekyll").touch()
print({k: v for k, v in values.items() if k != "ROWS"})
print(county)
