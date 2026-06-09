import pandas as pd
from recipes.distance import haversine_distance

def aggregate_zone_metrics(df: pd.DataFrame, zone_col: str, value_col: str) -> pd.DataFrame:
    """
    Aggregates delivery counts and order amounts grouped by their assigned zone.
    
    Parameters:
    - df: Input DataFrame with assigned zones
    - zone_col: Column name containing zone assignments
    - value_col: Column name containing numerical order amounts
    
    Returns:
    - Aggregated metrics DataFrame
    """
    # Count of deliveries and sum/mean of order values
    grouped = df.groupby(zone_col).agg(
        total_deliveries=(value_col, "count"),
        total_revenue=(value_col, "sum"),
        average_order_value=(value_col, "mean")
    ).reset_index()
    
    # Calculate percentage shares
    total_orders = grouped["total_deliveries"].sum()
    total_rev = grouped["total_revenue"].sum()
    
    grouped["delivery_pct"] = (grouped["total_deliveries"] / total_orders) * 100 if total_orders > 0 else 0.0
    grouped["revenue_pct"] = (grouped["total_revenue"] / total_rev) * 100 if total_rev > 0 else 0.0
    
    # Sort by deliveries descending
    return grouped.sort_values(by="total_deliveries", ascending=False).reset_index(drop=True)

def associate_nearest_facility(
    points_df: pd.DataFrame, 
    lat_col: str, 
    lon_col: str, 
    facilities_df: pd.DataFrame, 
    fac_lat_col: str, 
    fac_lon_col: str, 
    fac_name_col: str
) -> pd.DataFrame:
    """
    For each point in points_df, finds the nearest facility from facilities_df 
    and calculates the distance in kilometers.
    
    Parameters:
    - points_df: DataFrame containing coordinate observations
    - lat_col, lon_col: Latitude/Longitude columns of points
    - facilities_df: DataFrame containing facility coordinate locations (e.g. stores)
    - fac_lat_col, fac_lon_col: Latitude/Longitude columns of facilities
    - fac_name_col: Facility name column
    
    Returns:
    - DataFrame with 'nearest_facility' and 'facility_distance_km' columns
    """
    df_result = points_df.copy()
    nearest_names = []
    nearest_distances = []
    
    fac_list = facilities_df[[fac_name_col, fac_lat_col, fac_lon_col]].to_dict(orient="records")
    
    for _, row in points_df.iterrows():
        p_lat = float(row[lat_col])
        p_lon = float(row[lon_col])
        
        min_dist = float("inf")
        nearest_fac = None
        
        for fac in fac_list:
            f_lat = float(fac[fac_lat_col])
            f_lon = float(fac[fac_lon_col])
            
            d = haversine_distance(p_lat, p_lon, f_lat, f_lon)
            if d < min_dist:
                min_dist = d
                nearest_fac = fac[fac_name_col]
                
        nearest_names.append(nearest_fac)
        nearest_distances.append(round(min_dist, 3))
        
    df_result["nearest_facility"] = nearest_names
    df_result["facility_distance_km"] = nearest_distances
    return df_result
