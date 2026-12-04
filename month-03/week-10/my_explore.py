import geopandas as gpd

tourism_sites = gpd.read_file("05-data-used/processed/tourism_sites.gpkg", layer="tourism")
Abk_boundary = gpd.read_file("05-data-used/processed/ABK_boundary.gpkg", layer="abokut")
hotel = gpd.read_file("05-data-used/processed/hotel.gpkg", layer="hotelwe")


print("Tourism and recreation site head:", tourism_sites.head())
print("Abeokuta boundary head:", Abk_boundary.head())
print("Hotel head:", hotel.head())

print('Rows and Columns:', tourism_sites.shape)
print('Rows and Columns:', Abk_boundary.shape)
print('Rows and Columns:', hotel.shape)

print("Tourism geomery type & count:",tourism_sites.geom_type.value_counts())
print("Abeokuta boundary geomery type & count:",Abk_boundary.geom_type.value_counts())
print("Hotel geomery type & count:",hotel.geom_type.value_counts())

print("Tourism and recreation crs:", tourism_sites.crs)
print("Abeokuta boundary crs:", Abk_boundary.crs)
print("hotel crs:", hotel.crs)

print('Toursim and recreation bounds:', tourism_sites.total_bounds)
print('Abeokuta boundary bounds:', Abk_boundary.total_bounds)
print('Hotel bounds:', hotel.total_bounds)