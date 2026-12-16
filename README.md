# Bay Area seismic hazards and affordable housing (CP101, Group 2)

Do lower-income tracts and affordable housing face more mapped seismic hazard? Website: https://katiezchang.github.io/CP101/

## Run
1. `pip install -r requirements.txt`
2. `python analysis/build_site.py` rebuilds the charts, maps and page in `docs/`.
3. For the full analysis, set a free Census key (https://api.census.gov/data/key_signup.html) as `CENSUS_KEY` and run `notebooks/Final_Report.ipynb` with Restart & Run All (needs internet).

## Folders
`data/raw/` inputs, `data/processed/` cleaned files, `notebooks/` analysis, `analysis/` site code, `visualizations/` notebook outputs, `docs/` website.

## Data sources
CTCAC projects (treasurer.ca.gov/ctcac/projects), Alquist-Priolo zones (data.bayareametro.gov), liquefaction zones (California Geological Survey), HUD CHAS (huduser.gov), ACS (api.census.gov), USGS earthquakes (earthquake.usgs.gov).
