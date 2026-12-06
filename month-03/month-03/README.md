# **week 14:** Geospatial python and Automation


## The question
> Where are the tourism and recreation sites in the Abeokuta zone, and which
> hotel is best placed for a visitor arriving at the Wole Soyinka Train Station
> (Laderin) who wants to reach at least five of them?

## What the pipeline does
It runs five stages: load, prepare, analyse, check and export.
1. **Load** the tourist sites, hotels and road layers from GeoPackages.
2. **Prepare** them in EPSG:32631, build a road graph with networkx and
   snap every point to its nearest road node.
3. **Analyse** with an origin-destination (OD) cost matrix of road distances
   from every hotel to every site. For each hotel it takes the 5 closest
   sites, then ranks hotels by the total road distance to them.
4. **Check** that points sit close to a road and that the station connects
   to the network.
5. **Export** the ranking, the trip table, the routes and a map.

Indicators produced: station-to-hotel distance (km), distance to each of the
5 closest sites (km), total distance to the 5 sites, and total trip distance.

## How to run it
1. Put the input files in place (see [data notes](02-data-notes.md) for sources).
2. From the repository root: `uv run month-03/week-14/my_pipeline.py`

## Inputs
| File | Source | Notes |
|---|---|---|
| 05-data-used/processed/tourism_sites.gpkg (layer `tourism`) | [source] | [12] sites; name field `site` |
| 05-data-used/processed/hotel.gpkg (layer `hotelwe`) | [source] | [49] hotels; name field `Name`; repeated names are numbered |
| 05-data-used/processed/abeokuta_road.gpkg | [source] | [588] line features; no one-way or speed data |

## Outputs
| File | What it holds |
|---|---|
| hotel_ranking.csv | Every qualifying hotel with station distance, distance to its 5 closest sites, farthest site and total trip |
| best_hotel_trip.csv | The best hotel's trip leg by leg, with a total row |
| hotel_site_matrix_km.csv | Road distance in km from every hotel to every site |
| routes.gpkg | Route lines: station to hotel, hotel to its sites |
| best_hotel_trip_map.png | Map of the best trip |
| pipeline.log | Counts, checks and warnings from the run |
---
## Findings

**Best placed hotel: Continental Suites Ltd.** All five sites are within 2.10 km of it by road.

### Trip from the Wole Soyinka Train Station

| Leg | From | To | Distance (km) |
|---|---|---|---|
| Station to hotel | Wole Soyinka Train Station, Laderin | Continental Suites Ltd | 6.82 |
| Hotel to site 1 | Continental Suites Ltd | Madam Tinubu Shrine | 0.73 |
| Hotel to site 2 | Continental Suites Ltd | The Kuti Heritage Museum | 0.82 |
| Hotel to site 3 | Continental Suites Ltd | Itoko Adire Market | 1.33 |
| Hotel to site 4 | Continental Suites Ltd | MacGregor Heritage Museum | 1.87 |
| Hotel to site 5 | Continental Suites Ltd | Olumo Rock tourist center | 2.10 |
| **Total trip** | | | **13.67** |

### Hotel ranking (closeness to five sites)

| Rank | Hotel | Station to hotel (km) | Distance to 5 sites (km) | Farthest site (km) | Total trip (km) |
|---|---|---|---|---|---|
| 1 | Continental Suites Ltd | 6.82 | 6.85 | 2.10 | 13.67 |
| 2 | ABIIS Hotel & Suites | 6.41 | 7.12 | 2.22 | 13.53 |
| 3 | DeBoss Arena | 5.61 | 7.26 | 2.13 | 12.87 |
| 4 | Providence Hotel & Suites | 3.82 | 7.33 | 2.75 | 11.15 |
| 5 | Green Luxury Resort | 3.69 | 7.52 | 3.05 | 11.21 |

[N] of 49 hotels had at least five reachable sites.

### The result depends on the ranking rule

| Ranking rule | Best hotel | Station to hotel (km) | Distance to 5 sites (km) | Total trip (km) |
|---|---|---|---|---|
| Closest to five sites | Continental Suites Ltd | 6.82 | 6.85 | 13.67 |
| Shortest total trip | Providence Hotel & Suites | 3.82 | 7.33 | 11.15 |
| Nearest the station | Heritage Courtyard Abeokuta | 0.00 | 23.93 | 23.93 |
---
## Weekly work
-[week -10](month-03\week-10) Geopandas

-[week -11](month-03\week-11) CRS and spatial

-[week -12](month-03\week-12) raster

-[week -13](month-03\week-13) batch processing

-[week -14](month-03\week-14) Pipeline 
