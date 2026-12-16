# Seismic Hazard and Affordable Housing in the San Francisco Bay Area

**Team:** Erin Pan, Katie Chang, Aalini Jain, Anastasiia Shkatulova

**Course:** CP101 — Introduction to Urban Data Analytics

This repository studies whether lower-income communities and affordable housing in the nine-county San Francisco Bay Area face greater exposure to mapped seismic hazards. The analysis combines affordable-housing project records, census tract data, Alquist-Priolo fault zones, liquefaction zones, and historical earthquake data.

**Published project:** https://katiezchang.github.io/CP101/

## Research question

Do Bay Area census tracts with lower household incomes and affordable-housing projects have greater exposure to mapped seismic hazards?

The project uses fault proximity, liquefaction polygons, historical earthquake locations, household income, housing tenure, and CTCAC affordable-housing records to examine the question at both regional and local scales.

## Key findings

The published analysis reports the following main findings:

- New CTCAC affordable-housing projects placed in service from 1990–2025 are underrepresented near fault zones compared with all Bay Area housing: 6.28% of new low-income units are within 1 km of a fault zone, versus a 10.57% baseline for all housing.
- The corresponding representation ratio is 0.59, meaning new affordable units are exposed at about 59% of the all-housing baseline within 1 km.
- The measured trend is weak: the odds of a new project being within 1 km of a fault zone increase by an estimated 1.34 times per decade, but the 95% confidence interval includes no change.
- Lower-income census tracts do not show higher fault-zone exposure in this dataset. About 8.7% of lower-income tracts touch a fault zone, compared with 15.5% of higher-income tracts.
- Liquefaction is a separate risk. Many geocoded affordable-housing sites fall within mapped liquefaction polygons, so fault distance alone does not capture all hazard exposure.

These findings describe associations in the available data, not individual-level risk or causal effects.

## Repository layout

```text
CP101/
├── analysis/
│   ├── data_cleaning.ipynb       # Data acquisition and cleaning workflow
│   ├── build_site.py             # Builds charts, maps, and docs/index.html
│   ├── site_template.html        # HTML template for the project website
│   └── hero.png                  # Website hero image
├── data/
│   ├── raw/                      # Source downloads and intermediate source files
│   └── processed/                # Cleaned tabular and geospatial datasets
├── docs/
│   ├── index.html                # Published project report
│   ├── img/                      # Generated PNG charts
│   └── maps/                     # Generated interactive HTML maps
├── notebooks/
│   └── main.ipynb                # Main end-to-end spatial analysis
├── visualizations/               # Additional figures and analysis outputs
├── requirements.txt
├── LICENSE
└── README.md
```

## Data sources

| Data | Source | Use in project |
|---|---|---|
| CTCAC affordable-housing projects | California Tax Credit Allocation Committee | Project locations, income units, construction type, and placed-in-service years |
| Alquist-Priolo earthquake fault zones | California/Bay Area open geospatial data | Distance and overlap with mapped fault zones |
| Liquefaction, landslide, and unevaluated hazard polygons | California geological hazard data | Additional seismic-ground-hazard exposure measures |
| ACS 2022 5-year census tract data | U.S. Census Bureau | Housing, income, and tract geography |
| HUD CHAS 2018–2022 | U.S. Department of Housing and Urban Development | Household income and tenure by county |
| Historic earthquake catalog | U.S. Geological Survey | Epicenter distance and hotspot analysis |
| Zillow ZHVI | Zillow Research | Contextual analysis of home-value change near earthquake activity |

Cleaned files used for the website and many analyses are in `data/processed/`. Raw source files and source-specific downloads are in `data/raw/`.

## Setup

Python 3 is required. A virtual environment is recommended.

### macOS or Linux

```bash
git clone https://github.com/katiezchang/CP101.git
cd CP101
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### Windows PowerShell

```powershell
git clone https://github.com/katiezchang/CP101.git
cd CP101
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The main Python dependencies include pandas, NumPy, GeoPandas, Shapely, Folium, Matplotlib, Seaborn, Plotly, Statsmodels, and PySAL.

## Reproducing the analysis

Start with `notebooks/main.ipynb` for the complete workflow: cleaning, geocoding, spatial joins, ratio calculations, trend modeling, maps, and charts. `analysis/data_cleaning.ipynb` contains the separate data-cleaning notebook.

Run notebooks from the repository root so that relative project paths resolve correctly. Census API access may require a free API key:

```bash
export CENSUS_KEY="your_api_key"
```

In Windows PowerShell:

```powershell
$env:CENSUS_KEY="your_api_key"
```

Do not commit API keys or credentials.

## Rebuilding the project website

The website generator uses the cleaned datasets already in `data/processed/`. It does not rerun every upstream data-cleaning or geocoding step.

From the repository root:

```bash
python analysis/build_site.py
```

On Windows, the same command is:

```powershell
python analysis\build_site.py
```

The generator updates `docs/index.html`, `docs/img/`, and `docs/maps/`. Open `docs/index.html` directly or serve the repository with a local web server.

## Methods

- Projects are geocoded and projected to California Albers (EPSG:3310) for distance calculations.
- Fault exposure is measured by Euclidean distance to merged Alquist-Priolo polygons, with 0.5 km, 1 km, and 2 km sensitivity thresholds.
- Liquefaction exposure is measured by whether a project point intersects a liquefaction polygon.
- New affordable-housing exposure is compared with an all-housing baseline through an exposure ratio. A ratio of 1 represents the same share as the baseline.
- Census tracts are grouped into income terciles for descriptive equity comparisons.
- A logistic regression examines whether the odds of new-project fault proximity change across construction decades.
- Earthquake hotspot tests and the STL time-series analysis are included in the main notebook.

## Limitations

- Missing or failed project geocodes and missing placed-in-service years prevent complete coverage.
- A 1 km rule is a screening threshold, not a measure of structural risk or expected damage.
- Tract-level results do not describe individual residents or buildings and are affected by the modifiable areal unit problem.
- Missing hazard coverage may represent unevaluated land rather than confirmed hazard-free land.
- Project siting reflects land availability, zoning, funding, construction activity, and many factors not modeled here.
- The results should not be used as a substitute for site-specific geotechnical or seismic review.

## License

This repository is available under the MIT License. See [LICENSE](LICENSE).
