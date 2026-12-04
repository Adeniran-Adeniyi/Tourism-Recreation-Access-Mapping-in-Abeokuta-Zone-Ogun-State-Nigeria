import geopandas as gpd

Abk_boundary = gpd.read_file("05-data-used/processed/ABK_boundary.gpkg", layer="abokut")
print("crs before:", Abk_boundary.crs)

Abk_boundary["area_wrong"] = Abk_boundary.area
print(Abk_boundary["area_wrong"].head()) 

print("suggested UTM:", Abk_boundary.estimate_utm_crs())
abk_boundary_utm = Abk_boundary.to_crs(epsg=32631)
abk_boundary_utm["area_right"] = abk_boundary_utm.area / 100000

print(abk_boundary_utm[["area_wrong", "area_right"]])