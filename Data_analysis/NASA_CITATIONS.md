# NASA Data Sources & Citation Sheet

Project: **YELLOWJACKET** (NASA Space Apps Challenge)  
Role: Teammate 3 – Data Analyst 1 (NASA Data Pipeline Lead)

## Primary Datasets Used (Pre-loaded Demo Backup)

| Variable | Parameter Code | Exact Source Name | Underlying Model / Instrument | Official NASA Link |
| :--- | :--- | :--- | :--- | :--- |
| Earth Skin Temperature (Land Surface Temp) | `TS` | NASA POWER – Agroclimatology Monthly API | **MERRA-2** (GMAO Reanalysis) | https://power.larc.nasa.gov/ |
| Precipitation / Rainfall (Corrected) | `PRECTOTCORR` | NASA POWER – Agroclimatology Monthly API | **MERRA-2** & **GPM** (IMERG) | https://gpm.nasa.gov/ |
| Surface Soil Wetness (Moisture) | `GWETTOP` | NASA POWER – Agroclimatology Monthly API | **MERRA-2** (Land Surface Model) | https://gmao.gsfc.nasa.gov/reanalysis/MERRA-2/ |

## Reference Satellite Instruments & Portals

* **MERRA-2 (Modern-Era Retrospective analysis for Research and Applications, Version 2):** Global atmospheric reanalysis dataset for temperature, rainfall, and soil moisture.  
  Official Portal: https://gmao.gsfc.nasa.gov/reanalysis/MERRA-2/
* **GPM (Global Precipitation Measurement):** Satellite-based global rain and snow observations.  
  Official Portal: https://gpm.nasa.gov/
* **GLDAS (Global Land Data Assimilation System):** Land surface states and fluxes (soil moisture, temperature, runoff).  
  Official Portal: https://ldas.gsfc.nasa.gov/gldas
* **MODIS (Moderate Resolution Imaging Spectroradiometer):** Land surface temperature and vegetation indices (optional spatial layer reference).  
  Official Portal: https://modis.gsfc.nasa.gov/
* **NASA Earthdata:** Central repository for raw satellite data discovery and download.  
  Official Portal: https://earthdata.nasa.gov/

## Pre-loaded Backup Regions (`demo_datasets/`)

1. **Jaisalmer (Arid / Drought-Prone):** Lat `26.9157`, Lon `70.9083`
2. **Cherrapunji (Extreme Rainfall):** Lat `25.2702`, Lon `91.7323`
3. **Delhi (Semi-Arid / Urban):** Lat `28.6139`, Lon `77.2090`
4. **Kochi (Tropical Coastal):** Lat `9.9312`, Lon `76.2673`

*Time Range:* 2004–2024 (Monthly, 252 records per region, 1,008 records total)  
*Data Cleaning:* NASA missing markers (`-999`) converted to `NaN`, annual summary rows (`YYYY13`) removed, and missing values handled via linear interpolation with forward/backward fill.