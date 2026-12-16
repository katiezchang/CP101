# Bay Area seismic hazards and affordable housing (CP101, Group 2)
# Erin Pan, Katie Chang, Aalini Jain, Anastasiia Shkatulova

**Research question:** Do lower-income census tracts and affordable housing face greater exposure to mapped seismic hazards in the San Francisco Bay Area?

**Project website:** https://katiezchang.github.io/CP101/

## Project Overview

This project examines the relationship between affordable housing, household income, and mapped seismic hazards across the nine counties of the San Francisco Bay Area. We combine affordable housing project records, demographic and housing data, and geological hazard maps to investigate patterns of exposure to earthquake-related hazards.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/katiezchang/CP101.git
cd CP101
```

### 2. Install dependencies

We recommend using a Python virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### 3. Run the analysis

The repository contains separate notebooks and scripts for data preparation, exploratory analysis, and website generation.

- **Data cleaning:** Open `analysis/data_cleaning.ipynb` and run the notebook from top to bottom to review the data preparation workflow.
- **Supplementary hazard exposure analysis:** Open `notebooks/CP101_Hazard_Exposure_Expansion.ipynb` and run its sections in order. This analysis includes spatial joins, hazard exposure indicators, and comparisons across housing income categories. It requires internet access for data that must be downloaded or geocoded.
- **Midterm analysis:** `notebooks/Midterm_Report.ipynb` contains the earlier project analysis.
- **Website generation:** Run the following command to rebuild the published charts, maps, and HTML page using the processed datasets:

```bash
python analysis/build_site.py
```

The generated website files are saved in `docs/`.

**Note:** The website-generation script uses the existing processed datasets. Running it does not independently rerun every upstream data-cleaning or supplementary notebook analysis. Some notebook workflows require internet access to retrieve external datasets or use geocoding services.

## Data Sources

The project combines publicly available datasets from the following sources:

| Dataset | Source | Purpose |
|---|---|---|
| Affordable housing projects | [California Tax Credit Allocation Committee (CTCAC)](https://www.treasurer.ca.gov/ctcac/projects/) | Affordable housing project locations, construction information, and low-income units |
| Alquist-Priolo fault zones | [Bay Area Metro Open Data](https://data.bayareametro.gov/) | Mapped active fault hazard zones |
| Liquefaction hazard zones | [California Geological Survey](https://www.conservation.ca.gov/cgs) | Areas with mapped liquefaction hazards |
| Household affordability | [HUD Comprehensive Housing Affordability Strategy (CHAS)](https://www.huduser.gov/portal/datasets/cp.html) | Housing affordability by household income and tenure |
| Demographic and income data | [U.S. Census Bureau — ACS](https://api.census.gov/) | Census tract-level household income and demographic characteristics |
| Earthquake records | [U.S. Geological Survey (USGS)](https://earthquake.usgs.gov/) | Historical earthquake locations and magnitudes |
| Housing values | [Zillow Research Data](https://www.zillow.com/research/data/) | Housing value trends over time |

Original downloaded datasets are organized in `data/raw/`, while cleaned and processed datasets used by the analysis are stored in `data/processed/`. Some supplementary notebook workflows retrieve or cache additional hazard and permit datasets when run.

### Accessing Census Data

Some Census API workflows require a free API key. Request one at the [Census API key signup page](https://api.census.gov/data/key_signup.html), then set it as an environment variable:

```bash
export CENSUS_KEY="your_api_key"
```

Do not commit your API key to the repository.

## Repository Structure

```text
CP101/
│
├── analysis/
│   ├── data_cleaning.ipynb
│   ├── build_site.py
│   ├── site_template.html
│   └── map_dynamic_prices_hotspots.html
│
├── data/
│   ├── raw/                 # Original downloaded datasets
│   └── processed/           # Cleaned datasets used in analysis
│
├── notebooks/
│   ├── Midterm_Report.ipynb
│   └── CP101_Hazard_Exposure_Expansion.ipynb
│
├── visualizations/          # Exported figures, maps, and analysis outputs
│
├── docs/                    # Published website and generated visualizations
│
├── requirements.txt         # Python dependencies
├── README.md
└── LICENSE
```

## Code Organization and Reusable Functions

Repeated analytical operations are organized into reusable functions or clearly separated notebook sections to make the workflow easier to follow and reproduce.

- `analysis/build_site.py` contains the website-generation workflow, including loading processed datasets, calculating distances between housing sites and fault zones, identifying liquefaction overlap, aggregating results, and generating visualizations.
- `analysis/data_cleaning.ipynb` documents the data preparation and cleaning workflow.
- `notebooks/CP101_Hazard_Exposure_Expansion.ipynb` organizes supplementary analysis into sections for data loading, geocoding, hazard-layer preparation, spatial joins, exposure calculations, and comparisons across housing categories.
- `notebooks/Midterm_Report.ipynb` contains the earlier exploratory and analytical workflow.

## Dependencies

All Python packages required by the project are listed in `requirements.txt`. Install them with:

```bash
pip install -r requirements.txt
```

The project uses packages including pandas, NumPy, GeoPandas, Shapely, Matplotlib, Seaborn, Plotly, Folium, Statsmodels, and PySAL for data manipulation, geospatial analysis, statistical modeling, and visualization.

## Reproducibility Notes

- Use the provided relative file paths when running notebooks and scripts.
- Run notebook sections in order because later sections may depend on variables and processed datasets created earlier.
- Some datasets are retrieved from external sources, so an internet connection may be required.
- Geocoding and Census API workflows may require a Census API key.
- Processed data and generated visualizations are stored in the repository to support inspection of the project outputs.
- The published website can be viewed without running the analysis at https://katiezchang.github.io/CP101/.
