# 🗺️ Geospatial Analysis & Routing Assessment Report

## 📈 Performance & Boundary Summary

| Metric | Value | Status / Description |
| :--- | :---: | :--- |
| **PIP Checker Accuracy** | `100.00%` | Match rate vs Shapely vector checker |
| **Zone Coverage Validation** | `🟢 PASS` | Alignment of custom Ray-Casting algorithm |
| **Total Inspected Deliveries** | `100` | Delivery coordinates analyzed |
| **Total Processed Revenue** | `$10,040.43` | Cumulative order size in service scope |


## 🛣️ Pairwise Store Proximity Matrix (km)

Shows the great-circle geodesic distances between store facility locations using the **Haversine formula**:

| Store Facility | Store Jurong (West) | Store Orchard (Central) | Store Changi (East) |
| :--- | :---: | :---: | :---: |
| **Store Jurong (West)** | `0.00` | `10.77 km` | `22.47 km` |
| **Store Orchard (Central)** | `10.77 km` | `0.00` | `11.97 km` |
| **Store Changi (East)** | `22.47 km` | `11.97 km` | `0.00` |


## 📊 Delivery Performance & Revenue per Zone

| Service Zone | Delivery Count | Delivery % | Total Revenue | Revenue % | Average Ticket |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **West Zone** | `41` | `41.00%` | `$4,255.02` | `42.38%` | `$103.78` |
| **East Zone** | `31` | `31.00%` | `$2,820.36` | `28.09%` | `$90.98` |
| **Central Zone** | `28` | `28.00%` | `$2,965.05` | `29.53%` | `$105.89` |


## 👁️ Sample Routing & Proximity Assignments

Sample of first 10 delivery locations with their assigned service zone and calculated nearest store facility:

| Delivery ID | Latitude | Longitude | Assigned Zone | Nearest Facility | Nearest Distance | Order Amount |
| :---: | :---: | :---: | :---: | :--- | :---: | :---: |
| `DLV-000` | `1.3325` | `103.7179` | **West Zone** | Store Jurong (West) | `3.02 km` | `$120.94` |
| `DLV-001` | `1.3670` | `103.8691` | **Central Zone** | Store Orchard (Central) | `5.21 km` | `$28.88` |
| `DLV-002` | `1.3539` | `103.7886` | **West Zone** | Store Jurong (West) | `5.27 km` | `$41.67` |
| `DLV-003` | `1.3459` | `103.8371` | **Central Zone** | Store Orchard (Central) | `1.55 km` | `$163.26` |
| `DLV-004` | `1.3194` | `103.9369` | **East Zone** | Store Changi (East) | `3.61 km` | `$115.06` |
| `DLV-005` | `1.3194` | `103.7723` | **West Zone** | Store Jurong (West) | `4.42 km` | `$16.52` |
| `DLV-006` | `1.3135` | `103.8126` | **Central Zone** | Store Orchard (Central) | `3.50 km` | `$31.74` |
| `DLV-007` | `1.3620` | `103.8989` | **East Zone** | Store Changi (East) | `5.16 km` | `$124.48` |
| `DLV-008` | `1.3461` | `103.7672` | **West Zone** | Store Jurong (West) | `2.80 km` | `$15.84` |
| `DLV-009` | `1.3525` | `103.7292` | **West Zone** | Store Jurong (West) | `1.64 km` | `$41.53` |


> [!TIP]
> **Point-in-Polygon Ray Casting:** The algorithm checks containment by projecting an infinite horizontal ray to the right of the point. Every time this ray crosses a polygon edge, the crossing count increments. An odd number of crossings indicates the point is **inside** the polygon bounds, whilst an even number proves it is **outside**.