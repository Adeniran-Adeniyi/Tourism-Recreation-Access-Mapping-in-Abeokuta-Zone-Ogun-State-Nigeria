import pandas as pd
import geopandas as gpd

elevation = pd.read_csv("data/processed/CSV.csv")
abeokuta_ward = gpd.read_file("05-data-used/processed/Abeokuta_ward.gpkg", layer="ward")

abeokuta_select = abeokuta_ward[['NAME_2', 'area_km']]
print("before:", abeokuta_select.shape)
abeokuta_new = abeokuta_select.merge(elevation, left_on="NAME_2", right_on="NAME_2", how="left")
print("after:", abeokuta_new.shape)




