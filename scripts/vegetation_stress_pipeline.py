import os
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.mask import mask
import matplotlib.pyplot as plt


# =========================
# 1. PATHS
# =========================

project_dir = r"C:\Users\Archit Ranjan\OneDrive\Desktop\projects\QGIS_Practice\sentinel2-vegetation-stress-mapping"

outputs_dir = os.path.join(project_dir, "outputs")
maps_dir = os.path.join(project_dir, "maps")

os.makedirs(outputs_dir, exist_ok=True)
os.makedirs(maps_dir, exist_ok=True)

red_path = r"C:\Users\Archit Ranjan\OneDrive\Desktop\projects\vegetation-stress-detection\data\raw\sentinel_scene\B04.jp2"
nir_path = r"C:\Users\Archit Ranjan\OneDrive\Desktop\projects\vegetation-stress-detection\data\raw\sentinel_scene\B08.jp2"

boundary_path = r"C:\Users\Archit Ranjan\OneDrive\Desktop\projects\QGIS_Practice\day4_outputs.gpkg"
boundary_layer = "Punjab_boundary_UTM43N_from_python"

ndvi_output_path = os.path.join(outputs_dir, "ndvi_output.tif")
clipped_ndvi_path = os.path.join(outputs_dir, "ndvi_punjab_clipped.tif")
stress_raster_path = os.path.join(outputs_dir, "ndvi_stress_classes.tif")

ndvi_png_path = os.path.join(maps_dir, "ndvi_punjab_preview.png")
stress_png_path = os.path.join(maps_dir, "ndvi_stress_classes_preview.png")
summary_csv_path = os.path.join(outputs_dir, "stress_summary.csv")


print("Project folders ready.")
print("Outputs folder:", outputs_dir)
print("Maps folder:", maps_dir)

# =========================
# 2. NDVI CALCULATION
# =========================

def calculate_ndvi(red_path, nir_path, ndvi_output_path):
    """
    Calculate NDVI from Sentinel-2 Red and NIR bands.

    NDVI = (NIR - Red) / (NIR + Red)
    """

    with rasterio.open(red_path) as red_src:
        red = red_src.read(1).astype("float32")
        profile = red_src.profile
        red_crs = red_src.crs

    with rasterio.open(nir_path) as nir_src:
        nir = nir_src.read(1).astype("float32")
        nir_crs = nir_src.crs

    print("Red band shape:", red.shape)
    print("NIR band shape:", nir.shape)
    print("Red CRS:", red_crs)
    print("NIR CRS:", nir_crs)

    if red.shape != nir.shape:
        raise ValueError("Red and NIR bands have different shapes.")

    if red_crs != nir_crs:
        raise ValueError("Red and NIR bands have different CRS.")

    denominator = nir + red

    ndvi = np.where(
        denominator == 0,
        np.nan,
        (nir - red) / denominator
    )

    print("NDVI min:", np.nanmin(ndvi))
    print("NDVI max:", np.nanmax(ndvi))
    print("NDVI mean:", np.nanmean(ndvi))

    profile.update(
        driver="GTiff",
        dtype=rasterio.float32,
        count=1,
        nodata=np.nan
    )

    with rasterio.open(ndvi_output_path, "w", **profile) as dst:
        dst.write(ndvi.astype("float32"), 1)

    print("Saved NDVI raster:", ndvi_output_path)

    return ndvi_output_path

# =========================
# 3. CLIP NDVI TO STUDY AREA
# =========================

def clip_raster_to_boundary(input_raster_path, boundary_path, boundary_layer, clipped_output_path):
    """
    Clip a raster using a vector boundary.

    This is equivalent to QGIS:
    Raster → Extraction → Clip Raster by Mask Layer
    """

    boundary = gpd.read_file(boundary_path, layer=boundary_layer)

    with rasterio.open(input_raster_path) as src:
        print("Raster CRS:", src.crs)
        print("Boundary CRS:", boundary.crs)

        if src.crs != boundary.crs:
            print("CRS mismatch found. Reprojecting boundary to raster CRS...")
            boundary = boundary.to_crs(src.crs)

        shapes = [geom for geom in boundary.geometry]

        clipped_raster, clipped_transform = mask(
            src,
            shapes,
            crop=True
        )

        clipped_profile = src.profile.copy()
        clipped_profile.update(
            height=clipped_raster.shape[1],
            width=clipped_raster.shape[2],
            transform=clipped_transform
        )

    with rasterio.open(clipped_output_path, "w", **clipped_profile) as dst:
        dst.write(clipped_raster)

    print("Saved clipped NDVI raster:", clipped_output_path)

    return clipped_output_path

# =========================
# 4. CLASSIFY VEGETATION STRESS
# =========================

def classify_ndvi_stress(clipped_ndvi_path, stress_raster_path):
    """
    Classify clipped NDVI raster into vegetation condition classes.

    Class 1: NDVI < 0.2
    Class 2: 0.2 <= NDVI < 0.4
    Class 3: 0.4 <= NDVI < 0.6
    Class 4: NDVI >= 0.6
    """

    with rasterio.open(clipped_ndvi_path) as src:
        ndvi = src.read(1)
        profile = src.profile.copy()

    stress_classes = np.zeros_like(ndvi, dtype="uint8")

    stress_classes[ndvi < 0.2] = 1
    stress_classes[(ndvi >= 0.2) & (ndvi < 0.4)] = 2
    stress_classes[(ndvi >= 0.4) & (ndvi < 0.6)] = 3
    stress_classes[ndvi >= 0.6] = 4

    profile.update(
        dtype=rasterio.uint8,
        count=1,
        nodata=0
    )

    with rasterio.open(stress_raster_path, "w", **profile) as dst:
        dst.write(stress_classes, 1)

    print("Saved NDVI stress class raster:", stress_raster_path)

    return stress_raster_path

# =========================
# 5. VISUALIZATION
# =========================

def create_ndvi_preview(clipped_ndvi_path, ndvi_png_path):
    """
    Create a PNG preview of the clipped NDVI raster.
    The GeoTIFF remains the real geospatial output; PNG is only for quick viewing.
    """

    with rasterio.open(clipped_ndvi_path) as src:
        ndvi = src.read(1)

    # Downsample only for preview to avoid memory issues
    preview = ndvi[::10, ::10]

    plt.figure(figsize=(8, 8))
    plt.imshow(preview, cmap="RdYlGn", vmin=-1, vmax=1)
    plt.colorbar(label="NDVI")
    plt.title("NDVI Map - Punjab Study Area")
    plt.axis("off")
    plt.savefig(ndvi_png_path, dpi=150, bbox_inches="tight")
    plt.close()

    print("Saved NDVI preview:", ndvi_png_path)


def create_stress_preview(stress_raster_path, stress_png_path):
    """
    Create a PNG preview of the NDVI stress class raster.
    """

    with rasterio.open(stress_raster_path) as src:
        stress = src.read(1)

    # Downsample only for preview to avoid memory issues
    preview = stress[::10, ::10]

    plt.figure(figsize=(8, 8))
    plt.imshow(preview, cmap="RdYlGn", vmin=1, vmax=4)
    plt.colorbar(label="Stress Class")
    plt.title("NDVI-Based Vegetation Stress Classes - Punjab Study Area")
    plt.axis("off")
    plt.savefig(stress_png_path, dpi=150, bbox_inches="tight")
    plt.close()

    print("Saved stress class preview:", stress_png_path)

# =========================
# 6. SUMMARY CSV
# =========================

def create_stress_summary(stress_raster_path, summary_csv_path):
    """
    Create a CSV summary of vegetation stress classes.

    The summary includes:
    - class value
    - class label
    - pixel count
    - estimated area in square kilometers
    - percentage of valid area
    """

    class_labels = {
        0: "NoData",
        1: "Very low NDVI / non-vegetation",
        2: "Possible vegetation stress",
        3: "Moderate vegetation",
        4: "Healthy vegetation"
    }

    with rasterio.open(stress_raster_path) as src:
        stress = src.read(1)
        transform = src.transform

        pixel_width = transform.a
        pixel_height = abs(transform.e)
        pixel_area_sq_m = pixel_width * pixel_height
        pixel_area_sq_km = pixel_area_sq_m / 1_000_000

    unique, counts = np.unique(stress, return_counts=True)

    valid_pixel_count = counts[unique != 0].sum()

    rows = []

    for class_value, pixel_count in zip(unique, counts):
        class_value = int(class_value)
        pixel_count = int(pixel_count)

        area_sq_km = pixel_count * pixel_area_sq_km

        if class_value == 0:
            percentage = 0
        else:
            percentage = (pixel_count / valid_pixel_count) * 100

        rows.append({
            "class_value": class_value,
            "class_label": class_labels.get(class_value, "Unknown"),
            "pixel_count": pixel_count,
            "area_sq_km": round(area_sq_km, 4),
            "percentage_of_valid_area": round(percentage, 2)
        })

    summary_df = pd.DataFrame(rows)

    summary_df.to_csv(summary_csv_path, index=False)

    print("Saved stress summary CSV:", summary_csv_path)
    print(summary_df)

    return summary_csv_path
# =========================
# MAIN PIPELINE
# =========================

if __name__ == "__main__":
    print("Starting vegetation stress mapping pipeline...")

    calculate_ndvi(
        red_path=red_path,
        nir_path=nir_path,
        ndvi_output_path=ndvi_output_path
    )

    clip_raster_to_boundary(
        input_raster_path=ndvi_output_path,
        boundary_path=boundary_path,
        boundary_layer=boundary_layer,
        clipped_output_path=clipped_ndvi_path
    )

    classify_ndvi_stress(
        clipped_ndvi_path=clipped_ndvi_path,
        stress_raster_path=stress_raster_path
    )

    create_ndvi_preview(
        clipped_ndvi_path=clipped_ndvi_path,
        ndvi_png_path=ndvi_png_path
    )

    create_stress_preview(
        stress_raster_path=stress_raster_path,
        stress_png_path=stress_png_path
    )
    create_stress_summary(
        stress_raster_path=stress_raster_path,
        summary_csv_path=summary_csv_path
    )

    print("Pipeline completed successfully.")