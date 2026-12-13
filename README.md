# Optimal EV Charging Station Placement in Ghaziabad

A Python optimisation model that decides **where to open EV charging stations** so that the total demand-weighted travel distance for users is as small as possible. Built as a p-median mixed-integer linear program (MILP) using PuLP.

*Summer Training-I, 2026 | Jaypee Institute of Information Technology, Noida*


*Group project with Krishna Yadav.*

## Problem

Given 8 demand zones in Ghaziabad (Raj Nagar, Kaushambi, Vasundhara, Indirapuram, etc.) and 10 candidate station sites (metro stations, malls, bus stands, junctions), choose exactly `p` sites to open and assign each zone to one open station, minimising the total weighted distance.

## Model

- **Decision variables:** `x_j = 1` if a station opens at site `j`; `y_ij = 1` if zone `i` is served by site `j`.
- **Objective:** minimise the sum over all `i, j` of `w_i * d_ij * y_ij`, where `w_i` is the demand weight and `d_ij` the Euclidean distance.
- **Constraints:**
  - each zone is assigned to exactly one station
  - zones can only be assigned to open stations (`y_ij <= x_j`)
  - exactly `p` stations are opened

Solved with the CBC solver bundled with PuLP.

## Data

Demand weights and coordinates are **synthetic**. They approximate the relative layout of Ghaziabad zones but are not real municipal data.

## Run it

```bash
pip install -r requirements.txt
python ev_charging_placement.py
```

## Results (p = 5)

```
Status: Optimal
Total weighted distance: 13.868

Opened stations:
  - Kaushambi_Mall
  - Vasundhara_Chowk
  - Indirapuram_Mall
  - NH24_Service
  - Railway_Station
```

### Effect of the number of stations

| Stations (p) | Total weighted distance | Avg distance per unit demand | Max station load |
|---|---|---|---|
| 3 | 20.154 | 1.599 | 6.60 |
| 4 | 15.841 | 1.257 | 5.40 |
| 5 | 13.868 | 1.101 | 5.40 |

Going from 3 to 5 stations cuts total user travel distance by about 31% and lowers the load on the busiest station.

## Limitations and future work

- Static, single-period demand and straight-line distances (no road network).
- No grid or capacity constraints.
- Future extensions: real road distances from OpenStreetMap, charging-session data for demand forecasting, capacity limits, multi-objective optimisation.

## Files

- `ev_charging_placement.py`: the model and scenario analysis
- `requirements.txt`: dependencies
- `Project_Report.pdf`: full project report
