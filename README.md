# Sentinel-2 Vegetation Stress Mapping

A Python and QGIS-based remote sensing workflow for mapping vegetation stress using Sentinel-2 multispectral imagery. The project calculates NDVI from Red and Near-Infrared bands, clips the result to a Punjab study area, classifies vegetation condition zones, computes class-wise statistics, and exports geospatial rasters, preview maps, and a final QGIS layout.

## Project Overview

This project demonstrates an end-to-end geospatial analysis pipeline for vegetation condition mapping using Sentinel-2 imagery.

The workflow includes:

* Reading Sentinel-2 Red and Near-Infrared bands
* Calculating NDVI using Python
* Clipping the NDVI raster to a Punjab study area boundary
* Classifying NDVI values into vegetation condition classes
* Generating GeoTIFF outputs for GIS use
* Creating PNG preview maps for quick validation
* Computing class-wise pixel count, area, and percentage statistics
* Preparing a final QGIS map layout for presentation

## Motivation

Vegetation stress mapping is an important remote sensing application in agriculture, environmental monitoring, and land surface analysis. NDVI is a widely used vegetation index that uses Red and Near-Infrared reflectance to estimate vegetation condition.

Although this project uses Sentinel-2 multispectral data, the same geospatial workflow can be extended to hyperspectral imagery by replacing simple two-band indices with richer spectral features or machine learning-based classification models.

## Data Used

The project uses Sentinel-2 bands:

* **B04**: Red band
* **B08**: Near-Infrared band

A Punjab boundary layer is used as the study area mask.

> Note: The Sentinel-2 scene used in this project covers only part of Punjab, so the final analysis represents the available scene coverage, not the entire state.

## Methodology

### 1. NDVI Calculation

NDVI is calculated using:

```text
NDVI = (NIR - Red) / (NIR + Red)
```

The output is saved as a GeoTIFF:

```text
outputs/ndvi_output.tif
```

### 2. Clipping to Study Area

The NDVI raster is clipped using the Punjab boundary layer to generate:

```text
outputs/ndvi_punjab_clipped.tif
```

### 3. Vegetation Stress Classification

The clipped NDVI raster is classified into vegetation condition classes:

| Class | NDVI Range       | Description                    |
| ----- | ---------------- | ------------------------------ |
| 0     | NoData           | Background / no valid data     |
| 1     | NDVI < 0.2       | Very low NDVI / non-vegetation |
| 2     | 0.2 ≤ NDVI < 0.4 | Possible vegetation stress     |
| 3     | 0.4 ≤ NDVI < 0.6 | Moderate vegetation            |
| 4     | NDVI ≥ 0.6       | Healthy vegetation             |

The classified raster is saved as:

```text
outputs/ndvi_stress_classes.tif
```

### 4. Summary Statistics

The pipeline calculates class-wise:

* Pixel count
* Estimated area in square kilometers
* Percentage of valid study area

The summary is saved as:

```text
outputs/stress_summary.csv
```

## Outputs

### GeoTIFF Outputs

```text
outputs/ndvi_output.tif
outputs/ndvi_punjab_clipped.tif
outputs/ndvi_stress_classes.tif
```

### Summary Output

```text
outputs/stress_summary.csv
```

### Map Outputs

```text
maps/ndvi_punjab_preview.png
maps/ndvi_stress_classes_preview.png
maps/final_qgis_stress_map.png
```

## Final Map

The final map was styled and exported using QGIS.

![Final QGIS Stress Map](maps/final_qgis_stress_map.png)

## Project Structure

```text
sentinel2-vegetation-stress-mapping
│
├── scripts/
│   └── vegetation_stress_pipeline.py
│
├── outputs/
│   ├── ndvi_output.tif
│   ├── ndvi_punjab_clipped.tif
│   ├── ndvi_stress_classes.tif
│   └── stress_summary.csv
│
├── maps/
│   ├── ndvi_punjab_preview.png
│   ├── ndvi_stress_classes_preview.png
│   └── final_qgis_stress_map.png
│
├── sentinel2_vegetation_stress_mapping.qgz
├── README.md
├── requirements.txt
└── .gitignore
```

## Tools and Libraries

* Python
* Rasterio
* GeoPandas
* NumPy
* Pandas
* Matplotlib
* QGIS

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the pipeline:

```bash
python scripts/vegetation_stress_pipeline.py
```

The processed outputs will be saved in the `outputs/` and `maps/` folders.

## Key Learnings

This project demonstrates:

* Raster processing using Rasterio and NumPy
* Vector boundary handling using GeoPandas
* NDVI-based vegetation condition mapping
* Raster clipping using vector masks
* Class-wise geospatial summary generation
* QGIS-based validation, styling, and map layout export

## Limitations

* NDVI alone cannot fully distinguish crop stress from bare soil, built-up areas, water, or non-crop land.
* The Sentinel-2 scene used here covers only part of Punjab.
* A more advanced workflow could include crop masks, temporal analysis, NDMI/SAVI/EVI indices, or machine learning classification.

## Future Improvements

* Add NDMI, SAVI, and EVI indices
* Use a crop mask to separate vegetation from non-vegetation
* Process multiple Sentinel-2 scenes automatically
* Generate district-wise vegetation stress summaries
* Extend the workflow to hyperspectral imagery or ML-based spectral classification

## Project Summary

This project builds a reproducible Python and QGIS workflow for Sentinel-2 vegetation stress mapping. It combines satellite image processing, GIS boundary clipping, rule-based vegetation classification, summary statistics, and final map visualization.
