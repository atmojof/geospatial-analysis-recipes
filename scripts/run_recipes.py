import os
import sys
import numpy as np
import pandas as pd
import json

# Add parent directory to path to allow importing recipes package
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from recipes.distance import haversine_distance, calculate_distance_matrix
from recipes.point_in_polygon import assign_points_to_zones, shapely_pip
from recipes.aggregation import aggregate_zone_metrics, associate_nearest_facility

def generate_mock_geospatial_data():
    """
    Generates mock geospatial tables for delivery locations, store polygons,
    and store facilities in Singapore coordinate bounds.
    """
    # 1. Service Zones boundaries (Polygons)
    # Specified as list of (lon, lat) tuples
    store_zones = {
        "West Zone": [
            (103.70, 1.30), (103.80, 1.30), (103.80, 1.38), (103.70, 1.38)
        ],
        "Central Zone": [
            (103.80, 1.30), (103.88, 1.30), (103.88, 1.38), (103.80, 1.38)
        ],
        "East Zone": [
            (103.88, 1.30), (103.98, 1.30), (103.98, 1.38), (103.88, 1.38)
        ]
    }
    
    # 2. Store facilities (Points)
    stores_data = [
        {"store_id": "STR-WEST", "store_name": "Store Jurong (West)", "latitude": 1.345, "longitude": 103.742},
        {"store_id": "STR-CENT", "store_name": "Store Orchard (Central)", "latitude": 1.332, "longitude": 103.838},
        {"store_id": "STR-EAST", "store_name": "Store Changi (East)", "latitude": 1.351, "longitude": 103.944}
    ]
    stores_df = pd.DataFrame(stores_data)
    
    # 3. Delivery points (100 customer points)
    np.random.seed(42)
    n_deliveries = 100
    
    # Generate random points covering Singapore lat/lon bounds
    lats = np.random.uniform(1.31, 1.37, size=n_deliveries)
    lons = np.random.uniform(103.71, 103.96, size=n_deliveries)
    amounts = np.random.uniform(15.0, 180.0, size=n_deliveries).round(2)
    
    deliveries_df = pd.DataFrame({
        "delivery_id": [f"DLV-{i:03d}" for i in range(n_deliveries)],
        "latitude": lats,
        "longitude": lons,
        "order_amount": amounts
    })
    
    return store_zones, stores_df, deliveries_df

def compile_analysis_report(
    stores_dist_matrix_df, 
    zone_metrics_df, 
    nearest_deliveries_df, 
    validation_passed, 
    match_pct,
    output_path
):
    """
    Writes a comprehensive markdown analytical report of the geospatial calculations.
    """
    lines = []
    lines.append("# 🗺️ Geospatial Analysis & Routing Assessment Report\n")
    
    # Dashboard summary
    lines.append("## 📈 Performance & Boundary Summary\n")
    lines.append("| Metric | Value | Status / Description |")
    lines.append("| :--- | :---: | :--- |")
    lines.append(f"| **PIP Checker Accuracy** | `{match_pct:.2f}%` | Match rate vs Shapely vector checker |")
    lines.append(f"| **Zone Coverage Validation** | `{'🟢 PASS' if validation_passed else '🔴 WARNING'}` | Alignment of custom Ray-Casting algorithm |")
    
    total_deliveries = int(zone_metrics_df["total_deliveries"].sum())
    total_rev = float(zone_metrics_df["total_revenue"].sum())
    lines.append(f"| **Total Inspected Deliveries** | `{total_deliveries}` | Delivery coordinates analyzed |")
    lines.append(f"| **Total Processed Revenue** | `${total_rev:,.2f}` | Cumulative order size in service scope |")
    lines.append("\n")
    
    # Pairwise store distance matrix
    lines.append("## 🛣️ Pairwise Store Proximity Matrix (km)\n")
    lines.append("Shows the great-circle geodesic distances between store facility locations using the **Haversine formula**:\n")
    
    # Format markdown table from pandas dataframe
    lines.append("| Store Facility | " + " | ".join(stores_dist_matrix_df.columns) + " |")
    lines.append("| :--- | " + " | ".join([":---:" for _ in stores_dist_matrix_df.columns]) + " |")
    for idx, row in stores_dist_matrix_df.iterrows():
        dist_vals = [f"`{val:.2f} km`" if val > 0 else "`0.00`" for val in row]
        lines.append(f"| **{idx}** | " + " | ".join(dist_vals) + " |")
    lines.append("\n")
    
    # Zone aggregations
    lines.append("## 📊 Delivery Performance & Revenue per Zone\n")
    lines.append("| Service Zone | Delivery Count | Delivery % | Total Revenue | Revenue % | Average Ticket |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: |")
    for _, row in zone_metrics_df.iterrows():
        lines.append(
            f"| **{row['assigned_zone']}** | `{int(row['total_deliveries'])}` | `{row['delivery_pct']:.2f}%` | "
            f"`${row['total_revenue']:,.2f}` | `{row['revenue_pct']:.2f}%` | `${row['average_order_value']:.2f}` |"
        )
    lines.append("\n")
    
    # Nearest facility sample
    lines.append("## 👁️ Sample Routing & Proximity Assignments\n")
    lines.append("Sample of first 10 delivery locations with their assigned service zone and calculated nearest store facility:\n")
    lines.append("| Delivery ID | Latitude | Longitude | Assigned Zone | Nearest Facility | Nearest Distance | Order Amount |")
    lines.append("| :---: | :---: | :---: | :---: | :--- | :---: | :---: |")
    for _, row in nearest_deliveries_df.head(10).iterrows():
        lines.append(
            f"| `{row['delivery_id']}` | `{row['latitude']:.4f}` | `{row['longitude']:.4f}` | "
            f"**{row['assigned_zone']}** | {row['nearest_facility']} | `{row['facility_distance_km']:.2f} km` | `${row['order_amount']:.2f}` |"
        )
    lines.append("\n")
    
    # Rationale and Math Tip
    lines.append("> [!TIP]\n"
                 "> **Point-in-Polygon Ray Casting:** The algorithm checks containment by projecting an infinite horizontal ray "
                 "to the right of the point. Every time this ray crosses a polygon edge, the crossing count increments. "
                 "An odd number of crossings indicates the point is **inside** the polygon bounds, whilst an even number "
                 "proves it is **outside**.")
                 
    # Write report file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))
    print(f"Geospatial analytical report successfully written to: {output_path}")

def run():
    print("=== STARTING GEOSPATIAL ANALYSIS PIPELINE ===")
    
    # 1. Generate data
    store_zones, stores_df, deliveries_df = generate_mock_geospatial_data()
    print(f"Generated {deliveries_df.shape[0]} delivery points and {stores_df.shape[0]} store facilities.")
    
    # Create data/ directories if not exist to dump raw data (ignored by git)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    data_dir = os.path.join(project_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    
    # Save raw csv for audit
    deliveries_df.to_csv(os.path.join(data_dir, "delivery_points.csv"), index=False)
    stores_df.to_csv(os.path.join(data_dir, "stores.csv"), index=False)
    with open(os.path.join(data_dir, "store_zones.json"), "w") as f:
        json.dump(store_zones, f, indent=4)
    
    # 2. Run distance calculations: pairwise store distance matrix
    print("Calculating pairwise distance matrix between stores...")
    stores_dist_matrix = calculate_distance_matrix(stores_df, "latitude", "longitude", "store_name")
    
    # 3. Run PIP checks: assign delivery points to zones
    print("Executing Point-in-Polygon (PIP) checks using Ray-Casting algorithm...")
    assigned_df = assign_points_to_zones(deliveries_df, "latitude", "longitude", store_zones)
    
    # 4. Cross-validate PIP using Shapely PIP to verify Ray-Casting correctness
    print("Cross-validating custom PIP algorithm vs Shapely geometry container...")
    validation_results = []
    for _, row in assigned_df.iterrows():
        y = float(row["latitude"])
        x = float(row["longitude"])
        custom_zone = row["assigned_zone"]
        
        # Verify with Shapely
        shapely_zone = "Out of Zone"
        for zone_name, vertices in store_zones.items():
            if shapely_pip(x, y, vertices):
                shapely_zone = zone_name
                break
        validation_results.append(custom_zone == shapely_zone)
        
    match_pct = (sum(validation_results) / len(validation_results)) * 100
    validation_passed = match_pct == 100.0
    print(f"Validation finished: Custom Ray-Casting matched Shapely PIP by {match_pct:.2f}%")
    
    # 5. Aggregate zone-based performance metrics
    print("Aggregating metrics per zone...")
    zone_metrics = aggregate_zone_metrics(assigned_df, "assigned_zone", "order_amount")
    
    # 6. Find nearest facility for routing optimization
    print("Associating nearest store facility for delivery points...")
    nearest_df = associate_nearest_facility(
        assigned_df, "latitude", "longitude",
        stores_df, "latitude", "longitude", "store_name"
    )
    
    # 7. Compile and export Markdown analysis report
    report_filepath = os.path.join(project_dir, "geospatial_analysis_report.md")
    compile_analysis_report(
        stores_dist_matrix,
        zone_metrics,
        nearest_df,
        validation_passed,
        match_pct,
        report_filepath
    )
    
    print("=== GEOSPATIAL ANALYSIS PIPELINE COMPLETED SUCCESSFULLY ===")

if __name__ == "__main__":
    run()
