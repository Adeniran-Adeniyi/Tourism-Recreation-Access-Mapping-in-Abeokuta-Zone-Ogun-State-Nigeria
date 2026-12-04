import geopandas as gpd

tourism_sites = gpd.read_file("05-data-used/processed/tourism_sites.gpkg", layer="tourism").to_crs(epsg=32631)
abeokuta_ward = gpd.read_file("05-data-used/processed/Abeokuta_ward.gpkg", layer="ward").to_crs(epsg=32631)

centres = abeokuta_ward[["NAME_2", "geometry"]].copy()
centres["geometry"] = abeokuta_ward.centroid
nearest = gpd.sjoin_nearest(centres, tourism_sites[["site", "geometry"]], how="left", distance_col="distance_m")

nearest["distance_km"] = (nearest["distance_m"] / 2000).round(2)
print(nearest[["NAME_2", "site", "distance_km"]])