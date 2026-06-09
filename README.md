# 🗺️ Geospatial Analysis Recipes

[![Python Version](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Shapely](https://img.shields.io/badge/Shapely-2.0+-green?style=for-the-badge&logo=python&logoColor=white)](https://shapely.readthedocs.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

A structured collection of modular Python recipes for essential geospatial calculations: **spherical geodesic distances**, **Point-in-Polygon (PIP) boundary checks**, and **spatial aggregates**.

This repository is designed with **pure Python and NumPy** algorithms (such as custom Ray-Casting and Haversine equations) to ensure 100% execution compatibility on Windows without relying on GDAL or other heavy system-level C binary dependencies. Spatial containment is cross-validated against the industry-standard `shapely` library to guarantee accuracy.

---

## 📂 Repository Structure

```directory
geospatial-analysis-recipes/
│
├── data/                       # Directory containing seeded mock tables (JSON, CSV)
│
├── recipes/
│   ├── __init__.py             # Package initializer
│   ├── distance.py             # Haversine distance & pairwise distance matrices
│   ├── point_in_polygon.py     # Ray-Casting PIP checks & zone mapping
│   └── aggregation.py          # Proximity facility association & zone statistics
│
├── scripts/
│   └── run_recipes.py          # Executable orchestration pipeline
│
├── requirements.txt            # Python dependencies (numpy, pandas, shapely)
├── LICENSE                     # MIT License
└── README.md                   # Master project description
```

---

## 📐 Mathematical & Algorithmic Foundations

### 1. Great-Circle Distance (Haversine Formula)
To compute the shortest distance over the Earth's curved surface between two coordinate pairs $(\phi_1, \lambda_1)$ and $(\phi_2, \lambda_2)$ in radians, we apply the Haversine trigonometric formula:

$$a = \sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta \lambda}{2}\right)$$
$$c = 2 \arcsin(\sqrt{a})$$
$$d = r \cdot c$$

Where:
* $\phi$: Latitude (in radians)
* $\lambda$: Longitude (in radians)
* $r$: Earth radius ($6371.0\text{ km}$ mean radius)
* $d$: Geodesic distance (in kilometers)

### 2. Point-in-Polygon (Ray-Casting Algorithm)
The custom PIP checker implements the **Ray-Casting (Jordan Curve) algorithm**.
1. Project a horizontal semi-infinite ray starting at the query point $(x, y)$ pointing to the positive $x$-direction ($x$ representing Longitude, $y$ representing Latitude).
2. Count how many times this ray intersects the boundary edges of the geographical polygon.
3. If the number of boundary intersections is **odd**, the point lies **inside** the polygon; if **even**, the point is **outside**.

---

## 🚀 Running the Pipeline

### 1. Set Up Environment & Install Dependencies
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Run the Scripts
To seed mock delivery zones (polygons) and locations, run spatial calculations, and generate the final analysis report:
```bash
python scripts/run_recipes.py
```
This script will:
* Calculate pairwise geodesic distances between store outlets.
* Assign 100 customer delivery coordinates to service zone boundaries using Ray-Casting.
* Cross-validate assignments with `shapely` (asserting `100.0%` matching correctness).
* Associate each customer coordinate with its nearest store and compute direct routing distance.
* Compile and export the Markdown dashboard: **`geospatial_analysis_report.md`**.
