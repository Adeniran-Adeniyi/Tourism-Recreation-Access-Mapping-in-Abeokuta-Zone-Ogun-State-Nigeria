import pandas as pd
r = pd.read_csv("month-03/week-14/my_outputs/hotel_ranking.csv")
cols = ["hotel", "station_to_hotel_km", "sites_km", "farthest_site_km", "total_trip_km"]

print("By closeness to 5 sites (pipeline now):")
print(r.sort_values("sites_km")[cols].head(6).to_string(index=False))
print("\nBy station distance:")
print(r.sort_values("station_to_hotel_km")[cols].head(6).to_string(index=False))
print("\nBy total trip:")
print(r.sort_values("total_trip_km")[cols].head(6).to_string(index=False))