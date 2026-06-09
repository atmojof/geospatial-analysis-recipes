import pandas as pd
from shapely.geometry import Point, Polygon

def ray_casting_pip(x: float, y: float, polygon_vertices: list) -> bool:
    """
    Determines if a point (x, y) lies inside a polygon using the Ray-Casting algorithm.
    Here, x represents Longitude (horizontal axis) and y represents Latitude (vertical axis).
    
    Parameters:
    - x: Longitude of the point
    - y: Latitude of the point
    - polygon_vertices: List of (lon, lat) tuples representing polygon boundary vertices
    
    Returns:
    - True if inside, False otherwise (bool)
    """
    num_vertices = len(polygon_vertices)
    if num_vertices < 3:
        return False
        
    inside = False
    p1 = polygon_vertices[0]
    
    for i in range(1, num_vertices + 1):
        p2 = polygon_vertices[i % num_vertices]
        
        # Check if point is within the y-bounds of the current polygon edge
        if min(p1[1], p2[1]) < y <= max(p1[1], p2[1]):
            # Check if point is to the left of the maximum x of the edge
            if x <= max(p1[0], p2[0]):
                # Calculate x-coordinate of intersection of horizontal ray with the edge
                if p1[1] != p2[1]: # avoid division by zero
                    x_intersection = (y - p1[1]) * (p2[0] - p1[0]) / (p2[1] - p1[1]) + p1[0]
                    if p1[0] == p2[0] or x <= x_intersection:
                        inside = not inside
        p1 = p2
        
    return inside

def shapely_pip(x: float, y: float, polygon_vertices: list) -> bool:
    """
    Determines if a point (x, y) lies inside a polygon using the Shapely library.
    Used for vector verification.
    """
    point = Point(x, y)
    poly = Polygon(polygon_vertices)
    return poly.contains(point)

def assign_points_to_zones(df: pd.DataFrame, lat_col: str, lon_col: str, zones_dict: dict) -> pd.DataFrame:
    """
    Maps each row in df containing coordinates to its corresponding service zone 
    defined in zones_dict.
    
    Parameters:
    - df: Input DataFrame
    - lat_col, lon_col: Latitude and Longitude column names
    - zones_dict: Dict mapping zone name (str) to list of (lon, lat) vertices (list of tuples)
    
    Returns:
    - DataFrame with an added 'zone' column
    """
    df_assigned = df.copy()
    assigned_zones = []
    
    for _, row in df.iterrows():
        y = float(row[lat_col])  # Lat
        x = float(row[lon_col])  # Lon
        
        matched_zone = "Out of Zone"
        for zone_name, vertices in zones_dict.items():
            if ray_casting_pip(x, y, vertices):
                matched_zone = zone_name
                break
        assigned_zones.append(matched_zone)
        
    df_assigned["assigned_zone"] = assigned_zones
    return df_assigned
