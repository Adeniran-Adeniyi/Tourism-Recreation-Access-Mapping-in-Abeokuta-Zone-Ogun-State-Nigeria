import pandas as pd
import geopandas as gpd


abeokuta_ward = gpd.read_file("05-data-used/processed/Abeokuta_ward.gpkg", layer="ward").to_crs(epsg=32631)
tourism_sites = gpd.read_file("05-data-used/processed/tourism_sites.gpkg", layer="tourism").to_crs(epsg=32631)


joined = gpd.sjoin(tourism_sites, abeokuta_ward[["NAME_2", "geometry"]], how="inner", predicate="within")

counts = joined.groupby("NAME_2_right").size().rename("tourism_count").reset_index()
print(counts)
print("count grouped by LGA:",counts.sum(), "of", len(tourism_sites))
#print("total count:", Abk_boundary["facility_count"].sum(), "of", len(tourism_sites))