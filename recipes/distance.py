import numpy as np
import pandas as pd

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Computes the great-circle distance between two points on the Earth's surface
    using the Haversine formula.
    
    Parameters:
    - lat1, lon1: Coordinates of first point (in decimal degrees)
    - lat2, lon2: Coordinates of second point (in decimal degrees)
    
    Returns:
    - Distance in kilometers (float)
    """
    # Earth radius in kilometers
    r = 6371.0
    
    # Convert latitude and longitude from degrees to radians
    lat1_rad, lon1_rad = np.radians(lat1), np.radians(lon1)
    lat2_rad, lon2_rad = np.radians(lat2), np.radians(lon2)
    
    # Differences
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    # Haversine formula
    a = np.sin(dlat / 2.0)**2 + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon / 2.0)**2
    c = 2.0 * np.arcsin(np.sqrt(a))
    
    return float(r * c)

def calculate_distance_matrix(df: pd.DataFrame, lat_col: str, lon_col: str, name_col: str) -> pd.DataFrame:
    """
    Calculates the pairwise distance matrix (in kilometers) between all locations in df.
    
    Parameters:
    - df: Input DataFrame
    - lat_col, lon_col: Latitude and Longitude column names
    - name_col: Location identifier column name (e.g. store name, delivery point ID)
    
    Returns:
    - Square DataFrame containing pairwise distances
    """
    names = df[name_col].tolist()
    lats = df[lat_col].tolist()
    lons = df[lon_col].tolist()
    n = len(names)
    
    matrix = np.zeros((n, n))
    
    for i in range(n):
        for j in range(i, n):
            if i == j:
                matrix[i, j] = 0.0
            else:
                d = haversine_distance(lats[i], lons[i], lats[j], lons[j])
                matrix[i, j] = d
                matrix[j, i] = d # symmetric matrix
                
    return pd.DataFrame(matrix, index=names, columns=names)
