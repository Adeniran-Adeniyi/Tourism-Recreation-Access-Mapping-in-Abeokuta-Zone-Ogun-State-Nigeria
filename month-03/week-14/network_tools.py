"""Reusable functions: network access analysis from your own road layer."""
import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from shapely.ops import linemerge


def load_points(path, name_col, layer=None):
    """Read a point layer from a shapefile or GeoPackage.
    Exact duplicates (same name, same location) are dropped; other repeated
    names get a numbered suffix so every name is unique.
    Polygon layers (e.g. building footprints) are converted to inner points."""
    data = gpd.read_file(path, layer=layer)
    if data.empty:
        raise ValueError(f"{path} ({layer}) has no features")
    if data.crs is None:
        raise ValueError(f"{path} ({layer}) has no CRS; set one in QGIS first")
    if name_col not in data.columns:
        raise ValueError(f"{path} has no column '{name_col}'. "
                         f"Columns are: {list(data.columns)}")
    data = data[data.geometry.notna() & ~data.geometry.is_empty].copy()
    if not (data.geometry.geom_type == "Point").all():
        data["geometry"] = data.representative_point()
    data[name_col] = data[name_col].astype(str).str.strip()

    # 1. same name AND same location = the same feature entered twice
    same = data.assign(_k=data.geometry.to_wkb()).duplicated(subset=[name_col, "_k"])
    if same.any():
        print(f"WARNING: {path}: dropped {same.sum()} exact duplicates: "
              f"{data.loc[same, name_col].tolist()}")
        data = data[~same]

    # 2. same name, different location = different places; number them
    many = data.groupby(name_col)[name_col].transform("size") > 1
    if many.any():
        print(f"WARNING: {path}: renamed repeated names: "
              f"{sorted(data.loc[many, name_col].unique())}")
        n = data.groupby(name_col).cumcount() + 1
        data.loc[many, name_col] = data.loc[many, name_col] + " (" + n[many].astype(str) + ")"
    return data.reset_index(drop=True)


def load_roads(path, layer=None):
    """Read the road layer, keeping line features only."""
    roads = gpd.read_file(path, layer=layer)
    if roads.empty:
        raise ValueError(f"{path} ({layer}) has no features")
    if roads.crs is None:
        raise ValueError(f"{path} ({layer}) has no CRS; set one in QGIS first")
    roads = roads[roads.geometry.geom_type.isin(["LineString", "MultiLineString"])]
    return roads.reset_index(drop=True)


def prepare(layer, crs):
    """Reproject a layer."""
    return layer.to_crs(crs).reset_index(drop=True)


def build_graph(roads):
    """Build an undirected road graph. Lines are noded where they cross, so
    roads that intersect are connected. Only the largest connected network
    is kept; returns (graph, number_of_nodes_dropped)."""
    merged = roads.geometry.union_all()
    parts = list(merged.geoms) if hasattr(merged, "geoms") else [merged]
    g = nx.Graph()
    for seg in parts:
        if seg.geom_type != "LineString" or seg.length == 0:
            continue
        a = tuple(np.round(seg.coords[0][:2], 1))
        b = tuple(np.round(seg.coords[-1][:2], 1))
        if a != b:
            g.add_edge(a, b, length=seg.length, geometry=seg)
    biggest = max(nx.connected_components(g), key=len)
    dropped = g.number_of_nodes() - len(biggest)
    return g.subgraph(biggest).copy(), dropped


def rank_hotels(pairs, k, hotels, from_origin, name_col, round_trip=False):
    """Rank hotels by total road km to their k closest sites (lowest = best).
    Adds the distance from the origin and the total trip distance."""
    stats = pairs.groupby("hotel").agg(
        n_sites=("site", "size"),
        sites_km=("network_km", "sum"),
        farthest_site_km=("network_km", "max"),
    )
    stats = stats[stats["n_sites"] >= k].copy()      # must reach at least k sites
    station = pd.Series({h: from_origin.get(n, np.nan) / 1000
                         for h, n in zip(hotels[name_col], hotels["node"])})
    stats["station_to_hotel_km"] = station.reindex(stats.index).round(2)
    stats = stats.dropna(subset=["station_to_hotel_km"])  # hotel must be reachable
    if round_trip:
        stats["sites_km"] = stats["sites_km"] * 2
    stats["sites_km"] = stats["sites_km"].round(2)
    stats["total_trip_km"] = (stats["station_to_hotel_km"] + stats["sites_km"]).round(2)
    stats = stats.sort_values(["sites_km", "station_to_hotel_km"])
    stats["rank"] = range(1, len(stats) + 1)
    return stats.reset_index()


def snap_to_nodes(points, graph):
    """Add the nearest road node and the snap distance (m) to each point."""
    nodes = list(graph.nodes)
    tree = cKDTree(np.array(nodes))
    dist, idx = tree.query(np.c_[points.geometry.x, points.geometry.y])
    points = points.copy()
    points["node"] = [nodes[i] for i in idx]
    points["snap_m"] = np.round(dist, 1)
    return points


def od_matrix(graph, origins, destinations, o_col, d_col):
    """Road distance in km from every origin to every destination (NaN = no route)."""
    cache, rows = {}, []
    for node in origins["node"]:
        if node not in cache:
            cache[node] = nx.single_source_dijkstra_path_length(
                graph, node, weight="length")
        rows.append([cache[node].get(n, np.nan) for n in destinations["node"]])
    return pd.DataFrame(np.array(rows) / 1000,
                        index=origins[o_col].values,
                        columns=destinations[d_col].values).round(2)


def nearest_k(matrix, k, o_label, d_label):
    """Long table of each origin's k closest destinations, ranked."""
    rec = []
    for origin, row in matrix.iterrows():
        for rank, (dest, km) in enumerate(row.dropna().nsmallest(k).items(), 1):
            rec.append({o_label: origin, "rank": rank, d_label: dest, "network_km": km})
    return pd.DataFrame(rec)



def path_line(graph, n1, n2):
    """Shortest-path line along the real road geometry between two nodes."""
    if n1 == n2:
        return None
    path = nx.shortest_path(graph, n1, n2, weight="length")
    segs = [graph.edges[u, v]["geometry"] for u, v in zip(path[:-1], path[1:])]
    return linemerge(segs) if len(segs) > 1 else segs[0]


def route_table(graph, pairs, from_layer, to_layer, from_col, to_col, from_label, to_label):
    """One shortest-path line per row of pairs."""
    f = from_layer.set_index(from_col)["node"]
    t = to_layer.set_index(to_col)["node"]
    lines = [path_line(graph, f[a], t[b]) for a, b in zip(pairs[from_label], pairs[to_label])]
    return gpd.GeoDataFrame(pairs.copy(), geometry=lines, crs=from_layer.crs)