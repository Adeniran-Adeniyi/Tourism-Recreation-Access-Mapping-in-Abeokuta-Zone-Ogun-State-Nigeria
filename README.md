# Tourism & Recreation Access Mapping in Abeokuta zone Ogun State nigeria

> This Project explores Tourist and Tecreation sites across Abeokuta zone Ogun state. Their accessibility through the road network and nearby hotels.


**GeoDev Lab Africa, Cohort One.**
> Prepared by : Adeniran Adeniyi Damilola

## The question
> Where are the Tourist and Recreation sites in Abeokuta zone, Ogun state, and how can we access them and which Hotels are nearby. 


## What's in here

```
<project-name>/
├── docs/
│   ├── 01-project-brief.md      Week 1
│   ├── 02-data-notes.md         Week 2
│   └── 03-data-preparation.md   Week 3
|   └── 04-month-1-summary.md    week 4
|   └── hello.py                 week 5
|   └── check.py                 week 6
|   └── analyse.py               week 7
|   └── inspect_data.py          week 8
|   └── summary.py               week 9
├── data/
│   ├── raw/                     downloads, not committed
│   └── processed/               outputs, not committed
├── scripts/
└── requirements.txt
```

## How to run it


## Progress

- [x] Week 1, project brief with a source link for every dataset
- [x] Week 2, data downloaded, opened and described
- [x] Week 3, reprojected, clipped and quality checked
- [x] Week 4, first spatial analysis, checked four ways
- [x] week 5, python setup and environment preparation
- [x] week 6, set up the project with uv and added pandas. check.py prints the pandas version.
- [x] week 7, analyse.py reads ward csv, convert each area and classifies each ward
- [x] week 8, created a function that inspect data, provide the highest, lowest value and count of the column
- [X] week 9, refractoring code from week 8 and created a function that readfile, cleanfile, summarise and all call all the functions together
- [x] week 10, Geopandas loaded, checked, joined and mapped
- [x] week 11, reprojection, spatial operation and fix geometry
- [x] week 12, inspect raster data, clipped raster, zonal statistics, NDVI and reproject raster
- [ ] week 13, Batch convert L.G.A fecility with logging
- [ ] week 14, pipeline for tourism and recreation accessiblility in Abeokuta

---

### month 1 summary 
> Completed Weeks 1–4, covering project planning, data acquisition and exploration, preprocessing and quality checks, and the first spatial analysis validated through four different approaches.

### month 2 summary 
> Completed Weeks 5–9, covering Python environment setup, project management with uv, data analysis with Pandas, reusable functions for data inspection and summarisation, and code refactoring for a cleaner, more organised workflow.

### month 3 summary
#### **week 10:** Geopandas loaded, checked, joined and mapped my layer see [expore tourism](month-3/week-10/explore_tourism_recreation.py) for the python file and [my map](month-3/week-10/tourism-recreation-distribution3.png) for the map
---
#### **week 11:** CRS, spatial operations, facility reach, reprojection to EPSG:32631 and fix geometry see [week-11](month-3/week-11)
---
#### **week 12:** inspect raster data, clipped raster, zonal statistics, NDVI and reproject raster
**independent challenge**
1. Raster Inspection on SRTM elevation data
>the following are the observations Data type (`Int16`), Coordinate Reference System (`EPSG:32631`), Pixel size (approximately 30.72 metres) and NoData value (`-32768`).
---
2. NDVI Calculation on landsat imagery
> the following are the results Minimum NDVI: `-0.571`, Maximum NDVI: `0.893`, Mean NDVI: `0.548`

---
3. Zonal Statistics resuilt perform on SRTM elevation data within Abeokuta zone, Ogun state

| LGA | Result |
| --- | --- |
| Abeokuta South | 83.2 |
| Abeokuta North | 108.1 |
| Ewekoro | 58.8 |
| Ifo | 51.3 |
| Obafemi-Owode | 84.8 |
| Odeda | 133.1 |
---
#### **week 13:** Batch convert L.G.A fecility with logging
> created a batch that Convert every facilities CSV in a Folder into a Geopakage of points with logging
**Idependent Challenge**
* i create a batch that choose a nodata value and  Clip every .TIFF in a folder to my study area
* 2 .tiff was found and finished 2 files in 4.5 seconds
---
#### **week 14:** pipeline for tourism and recreation accessiblility in Abeokuta

**reflection**
> At first, my plan was to map the tourist sites in Abeokuta zone, show how visitors can reach them and find the hotels close by. I then saw that "how visitors reach them" needs a starting point, so I used the Wole Soyinka Train Station at Laderin, since the airport is not in Abeokuta. With the road network and an OD cost matrix, I found Continental Suites Ltd as the best placed hotel. Five tourist sites are within 2.10 km of it, the hotel is 6.82 km from the station, and the total trip is 13.67 km. I learnt that the answer depends on how you rank: if I rank by total trip, Providence Hotel & Suites wins at 11.15 km, so the ranking rule is part of the result. I also learnt that a script can run without error and still give wrong distances, like when my coordinates were swapped and some hotel names were repeated, so I now check my inputs and read the log before trusting any output. Next time, I will fix the starting point in my plan from the beginning, remove duplicate hotels first, and use travel time instead of only distance.
---
> Adeniran Adeniyi Damilola · GeoDev Lab Africa
> Learn. Build. Collaborate. Transform.


See [project-brief.md](01-project-brief.md) for the full project brief.
