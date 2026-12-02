"""
Clip every Landsat TIFF in a folder to my study area.

Run from the root of the repository:
    uv run month-03/week-13/my_batch.py
"""

# inputs
import logging
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask
from shapely.geometry import box


# settings
INPUT_FOLDER = Path("data/raw/my_landsat")
OUTPUT_FOLDER = Path("data/processed/processed_image")
STUDY_AREA = Path("05-data-used/processed/ABK_boundary.gpkg")
SUMMARY_FILE = Path("month-03/week-13/my_batch_summary.csv")
LOG_FILE = Path("month-03/week-13/my_batch_run.log")
OVERWRITE = True
DEFAULT_NODATA = -9999.0


# logging
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(),
    ],
)

logging.getLogger("rasterio").setLevel(logging.WARNING)
logging.getLogger("pyogrio").setLevel(logging.WARNING)


# choose a nodata value
def get_nodata(src):
    """Use the raster's nodata; otherwise pick a safe default for its dtype."""
    if src.nodata is not None:
        return src.nodata

    dtype = np.dtype(src.dtypes[0])

    if np.issubdtype(dtype, np.floating):
        return DEFAULT_NODATA

    if np.issubdtype(dtype, np.unsignedinteger):
        return 0

    return int(np.iinfo(dtype).min)


# clip one raster
def clip_raster(path_raster, study_area):
    """Return (clipped, profile), or (None, None) if there is no overlap."""

    with rasterio.open(path_raster) as src:

        if src.crs is None:
            raise ValueError("Raster has no CRS defined")

        # reproject study area to this raster's crs
        study_area = study_area.to_crs(src.crs)

        # skip rasters that do not cover the study area
        raster_box = box(*src.bounds)

        if not study_area.geometry.intersects(raster_box).any():
            return None, None

        nodata = get_nodata(src)

        # clip raster
        clipped, clipped_transform = mask(
            src,
            study_area.geometry,
            crop=True,
            nodata=nodata
        )

        # update metadata
        profile = src.profile.copy()

        profile.update(
            height=clipped.shape[1],
            width=clipped.shape[2],
            transform=clipped_transform,
            nodata=nodata,
            compress="lzw"
        )

    return clipped, profile


# process one raster
def process_one(path_raster, study_area):

    out_path = OUTPUT_FOLDER / f"{path_raster.stem}_clip.tif"

    if out_path.exists() and not OVERWRITE:

        logging.info(
            "Skipping %s, output already exists",
            path_raster.name
        )

        return {"file": path_raster.name, "status": "skipped"}

    clipped, profile = clip_raster(path_raster, study_area)

    if clipped is None:

        logging.warning(
            "No overlap with study area: %s",
            path_raster.name
        )

        return {"file": path_raster.name, "status": "no_overlap"}

    # save clipped raster (overwrites any existing file)
    with rasterio.open(out_path, "w", **profile) as dst:
        dst.write(clipped)

    logging.info("Clipped %s", path_raster.name)

    return {"file": path_raster.name, "status": "done"}


# main function
def main():

    start = time.perf_counter()

    # check input paths
    if not INPUT_FOLDER.exists():
        raise FileNotFoundError(
            f"Input folder not found: {INPUT_FOLDER}"
        )

    if not STUDY_AREA.exists():
        raise FileNotFoundError(
            f"Study area not found: {STUDY_AREA}"
        )

    # create output folders
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)

    # read study area
    study_area = gpd.read_file(STUDY_AREA)

    if study_area.empty:
        raise ValueError("Study area contains no features")

    if study_area.crs is None:
        raise ValueError("Study area has no CRS defined")

    # find rasters, sorted; the bracket patterns match .tif/.TIF/.tiff/.TIFF
    raster_files = sorted(
        list(INPUT_FOLDER.glob("*.[tT][iI][fF]"))
        + list(INPUT_FOLDER.glob("*.[tT][iI][fF][fF]"))
    )

    if not raster_files:
        logging.warning("No TIFF files found in %s", INPUT_FOLDER)
        return

    logging.info("Found %d raster files", len(raster_files))

    results = []

    # loop through every raster
    for path_raster in raster_files:

        try:
            results.append(
                process_one(path_raster, study_area)
            )

        except Exception as error:

            logging.error(
                "Failed on %s: %s",
                path_raster.name,
                error
            )

            results.append({
                "file": path_raster.name,
                "status": "failed"
            })

    # create summary
    summary = pd.DataFrame(results)

    summary.to_csv(SUMMARY_FILE, index=False)

    # calculate processing time
    elapsed = time.perf_counter() - start

    logging.info(
        "Finished %d files in %.1f seconds",
        len(results),
        elapsed
    )

    print(summary)


if __name__ == "__main__":
    main()