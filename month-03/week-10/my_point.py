import pandas as pd
import geopandas as gpd

health_facilities = pd.read_csv("data/raw/health_facilities.csv")
print(health_facilities.head())
print("value count, type before:", health_facilities.value_counts().dtype)
print("type before:", health_facilities.dtypes)

health_facilities = gpd.GeoDataFrame(
    health_facilities, geometry=gpd.points_from_xy(health_facilities["longitude"], health_facilities["latitude"]), crs= "EPSG:4326")
print(health_facilities.head())
print(health_facilities.crs)
print("value count:", health_facilities.value_counts())
print("type After:", health_facilities.dtypes)