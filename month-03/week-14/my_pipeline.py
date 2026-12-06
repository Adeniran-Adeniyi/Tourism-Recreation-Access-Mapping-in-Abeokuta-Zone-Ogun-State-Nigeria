"""Access pipeline: tourist sites, how to reach them, and nearby hotels.

Run from the root of your repository:
    uv run month-03/week-16/pipeline.py
"""
import logging
import time
from pathlib import Path
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import networkx as nx

import network_tools as nt

# ---------- settings: the only part you edit for your own project ----------
SITES = Path("05-data-used/processed/tourism_sites.gpkg")
SITES_LAYER = "tourism"
HOTELS = Path("05-data-used/processed/hotel.gpkg")
HOTELS_LAYER = "hotelwe"
ROADS = Path("05-data-used/processed/abeokuta_road.gpkg")
ROADS_LAYER = None             # None = first layer in the file
SITE_NAME_COL = "site"        
HOTEL_NAME_COL = "Name"       
WORKING_CRS = "EPSG:32631"
ORIGIN_NAME = "Wole Soyinka Train Station, Laderin"
ORIGIN_LONLAT = (3.3985284711646244, 7.129413880068674)   
K_HOTELS = 1                   
NEARBY_KM = 5                  
MAX_SNAP_M = 1500   
K_SITES = 5                    # a hotel must reach at least this many sites
ROUND_TRIP_SITES = False       # True = count each hotel-to-site leg twice            
OUT_DIR = Path("month-03/week-14/my_outputs")
# ---------------------------------------------------------------------------

OUT_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(OUT_DIR / "pipeline.log", mode="w"),
              logging.StreamHandler()],
)
log = logging.getLogger("pipeline")


def load():
    """Read the three layers and report how many features each has."""
    sites = nt.load_points(SITES, SITE_NAME_COL, SITES_LAYER)
    hotels = nt.load_points(HOTELS, HOTEL_NAME_COL, HOTELS_LAYER)
    roads = nt.load_roads(ROADS, ROADS_LAYER)
    log.info("Loaded %d tourist sites, %d hotels, %d road features",
             len(sites), len(hotels), len(roads))
    return sites, hotels, roads


def prepare(sites, hotels, roads):
    """Project everything, build the road graph and snap points to it."""
    sites = nt.prepare(sites, WORKING_CRS)
    hotels = nt.prepare(hotels, WORKING_CRS)
    roads = nt.prepare(roads, WORKING_CRS)
    graph, dropped = nt.build_graph(roads)
    log.info("Road graph: %d nodes, %d edges", graph.number_of_nodes(),
             graph.number_of_edges())
    if dropped:
        log.warning("%d road nodes are disconnected from the main network "
                    "and were ignored", dropped)
    origin = gpd.GeoDataFrame(
        {"name": [ORIGIN_NAME]},
        geometry=gpd.points_from_xy([ORIGIN_LONLAT[0]], [ORIGIN_LONLAT[1]]),
        crs="EPSG:4326").to_crs(WORKING_CRS)
    sites = nt.snap_to_nodes(sites, graph)
    hotels = nt.snap_to_nodes(hotels, graph)
    origin = nt.snap_to_nodes(origin, graph)
    return sites, hotels, roads, graph, origin


def analyse(sites, hotels, graph, origin):
    """Find the best hotel: closest to K_SITES sites, and reachable from the station."""
    from_origin = nx.single_source_dijkstra_path_length(
        graph, origin["node"].iloc[0], weight="length")
    matrix = nt.od_matrix(graph, hotels, sites, HOTEL_NAME_COL, SITE_NAME_COL)
    pairs = nt.nearest_k(matrix, K_SITES, "hotel", "site")
    ranking = nt.rank_hotels(pairs, K_SITES, hotels, from_origin,
                             HOTEL_NAME_COL, ROUND_TRIP_SITES)
    if ranking.empty:
        raise ValueError(f"No hotel is reachable from {ORIGIN_NAME} and "
                         f"within road reach of {K_SITES} tourist sites")
    best = ranking.iloc[0]
    best_pairs = pairs[pairs["hotel"] == best["hotel"]]

    # the trip as a list of legs
    legs = [{"leg": "Station to hotel", "from": ORIGIN_NAME,
             "to": best["hotel"], "km": best["station_to_hotel_km"]}]
    for _, r in best_pairs.iterrows():
        legs.append({"leg": f"Hotel to site {r['rank']}", "from": best["hotel"],
                     "to": r["site"], "km": r["network_km"]})
    itinerary = pd.DataFrame(legs)          # <-- the missing line

    total = pd.DataFrame([{
        "leg": "TOTAL TRIP" + (" (site legs counted twice)" if ROUND_TRIP_SITES else ""),
        "from": "",
        "to": "",
        "km": best["total_trip_km"],
    }])
    itinerary = pd.concat([itinerary, total], ignore_index=True)

    # route lines for the best hotel only
    st = best_pairs.iloc[[0]][["hotel"]].assign(origin=ORIGIN_NAME)
    o_route = nt.route_table(graph, st, origin.assign(name=ORIGIN_NAME), hotels,
                             "name", HOTEL_NAME_COL, "origin", "hotel")
    h_routes = nt.route_table(graph, best_pairs, hotels, sites,
                              HOTEL_NAME_COL, SITE_NAME_COL, "hotel", "site")

    log.info("BEST HOTEL: %s", best["hotel"])
    log.info("  Station to hotel: %.2f km", best["station_to_hotel_km"])
    log.info("  Hotel to its %d closest sites: %.2f km%s", K_SITES, best["sites_km"],
             " (return trips)" if ROUND_TRIP_SITES else " (one way)")
    log.info("  TOTAL TRIP: %.2f km", best["total_trip_km"])
    log.info("Analysis complete: %d hotels ranked", len(ranking))
    return matrix, pairs, ranking, itinerary, o_route, h_routes, best


def check(sites, hotels, origin, ranking):
    """Test results against things that must be true, and warn if not."""
    for name, layer, col in [("Sites", sites, SITE_NAME_COL),
                             ("Hotels", hotels, HOTEL_NAME_COL)]:
        far = layer[layer["snap_m"] > MAX_SNAP_M]
        if len(far):
            log.warning("%s more than %d m from a road: %s",
                        name, MAX_SNAP_M, far[col].tolist())
        else:
            log.info("Check passed: all %s within %d m of a road",
                     name.lower(), MAX_SNAP_M)

    gap = origin["snap_m"].iloc[0]
    if gap > MAX_SNAP_M:
        log.warning("%s is %.0f m from the nearest road; its access road may "
                    "be missing from the road layer", ORIGIN_NAME, gap)
    else:
        log.info("Check passed: origin is %.0f m from a road", gap)

    left_out = len(hotels) - len(ranking)
    if left_out:
        log.warning("%d hotels were left out of the ranking (fewer than %d "
                    "reachable sites, or not reachable from the station)",
                    left_out, K_SITES)


def export(sites, hotels, roads, ranking, itinerary, matrix, o_route, h_routes, best):
    """Write the tables, the route layers and a map of the best trip."""
    ranking.to_csv(OUT_DIR / "hotel_ranking.csv", index=False)
    itinerary.to_csv(OUT_DIR / "best_hotel_trip.csv", index=False)
    matrix.to_csv(OUT_DIR / "hotel_site_matrix_km.csv")
    o_route = o_route.dropna(subset="geometry")
    h_routes = h_routes.dropna(subset="geometry")
    o_route.to_file(OUT_DIR / "routes.gpkg", layer="station_to_hotel")
    h_routes.to_file(OUT_DIR / "routes.gpkg", layer="hotel_to_sites")

    best_hotel = hotels[hotels[HOTEL_NAME_COL] == best["hotel"]]
    best_sites = sites[sites[SITE_NAME_COL].isin(h_routes["site"])]
    fig, ax = plt.subplots(figsize=(9, 9))
    roads.plot(ax=ax, color="#CCCCCC", linewidth=0.5)
    hotels.plot(ax=ax, color="#999999", markersize=20, label="Other hotels")
    sites.plot(ax=ax, color="#999999", markersize=20, marker="^", label="Other sites")
    o_route.plot(ax=ax, color="#0B1F33", linewidth=2.5,
                 label=f"Station to hotel ({best['station_to_hotel_km']} km)")
    h_routes.plot(ax=ax, color="#037E8E", linewidth=2, label="Hotel to its sites")
    best_sites.plot(ax=ax, color="#E8590C", markersize=60, marker="^",
                    label=f"{K_SITES} closest sites")
    best_hotel.plot(ax=ax, color="#D00000", markersize=160, marker="*",
                    label=f"Best hotel: {best['hotel']}")
    for _, r in best_sites.iterrows():
        ax.annotate(r[SITE_NAME_COL], (r.geometry.x, r.geometry.y),
                    fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax.legend(loc="lower left", fontsize=7)
    ax.set_title(f"Trip from {ORIGIN_NAME}: total {best['total_trip_km']} km")
    ax.set_axis_off()
    fig.savefig(OUT_DIR / "best_hotel_trip_map.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    log.info("Wrote outputs to %s", OUT_DIR)


def main():
    """Run the five stages in order: this is the table of contents."""
    start = time.perf_counter()
    sites, hotels, roads = load()
    sites, hotels, roads, graph, origin = prepare(sites, hotels, roads)
    matrix, pairs, ranking, itinerary, o_route, h_routes, best = analyse(
        sites, hotels, graph, origin)
    check(sites, hotels, origin, ranking)
    export(sites, hotels, roads, ranking, itinerary, matrix, o_route, h_routes, best)
    log.info("Pipeline finished in %.1f seconds", time.perf_counter() - start)
if __name__ == "__main__":
    main()