"""
Optimal EV Charging Station Placement in Ghaziabad (p-median model)

Summer Training-I, 2026 - Mathematical Modelling and Data Analytics for Innovation
Jaypee Institute of Information Technology, Noida

Models station siting as a p-median mixed-integer linear program (MILP):
choose p candidate sites so that the total demand-weighted distance from
demand zones to their assigned station is minimised.

Requires: pip install -r requirements.txt   (PuLP 2.x / 3.x)
Run:      python ev_charging_placement.py
"""

import math

import pulp

# -------------------------
# 1. Demand nodes (synthetic data)
# -------------------------
demand_nodes = {
    "Raj_Nagar":     {"x": 0.0,  "y": 0.0,  "demand": 1.5},
    "Kaushambi":     {"x": 7.0,  "y": 1.0,  "demand": 2.0},
    "Vasundhara":    {"x": 4.0,  "y": 3.5,  "demand": 1.8},
    "Indirapuram":   {"x": 5.5,  "y": 4.5,  "demand": 2.2},
    "NH24_Corridor": {"x": 2.0,  "y": -2.0, "demand": 1.2},
    "Shahid_Nagar":  {"x": -1.0, "y": 1.5,  "demand": 1.0},
    "Mohan_Nagar":   {"x": -2.0, "y": -1.0, "demand": 1.6},
    "Old_Ghaziabad": {"x": -3.0, "y": 2.0,  "demand": 1.3},
}

# -------------------------
# 2. Candidate station sites
# -------------------------
candidate_sites = {
    "Metro_Raj_Nagar":  {"x": 0.5,  "y": 0.5},
    "Kaushambi_Mall":   {"x": 7.5,  "y": 1.5},
    "Vasundhara_Chowk": {"x": 4.5,  "y": 3.0},
    "Indirapuram_Mall": {"x": 5.0,  "y": 5.0},
    "NH24_Service":     {"x": 2.5,  "y": -1.5},
    "Mohan_Nagar_Bus":  {"x": -2.5, "y": -0.5},
    "Old_Gzb_Parking":  {"x": -2.5, "y": 2.5},
    "City_Center":      {"x": 1.5,  "y": 1.5},
    "Railway_Station":  {"x": -1.5, "y": 0.5},
    "Industrial_Area":  {"x": 3.0,  "y": 2.0},
}


# -------------------------
# 3. Distance matrix (Euclidean)
# -------------------------
def euclidean(a, b):
    return math.hypot(a["x"] - b["x"], a["y"] - b["y"])


dist = {
    (i, j): euclidean(info_i, info_j)
    for i, info_i in demand_nodes.items()
    for j, info_j in candidate_sites.items()
}


# -------------------------
# 4. p-median MILP
# -------------------------
def solve_p_median(p):
    """Solve the p-median problem for p stations.

    Returns (status, total_weighted_distance, opened_sites, assignments).
    """
    model = pulp.LpProblem("EV_Charging_Station_Placement", pulp.LpMinimize)

    # x[j] = 1 if a station is opened at site j
    x = pulp.LpVariable.dicts("open", candidate_sites.keys(), 0, 1, cat="Binary")
    # y[(i, j)] = 1 if demand node i is assigned to station j
    y = pulp.LpVariable.dicts(
        "assign",
        ((i, j) for i in demand_nodes for j in candidate_sites),
        0, 1, cat="Binary",
    )

    # Objective: minimise total weighted distance
    model += pulp.lpSum(
        demand_nodes[i]["demand"] * dist[(i, j)] * y[(i, j)]
        for i in demand_nodes
        for j in candidate_sites
    )

    # Each demand node is assigned to exactly one station
    for i in demand_nodes:
        model += pulp.lpSum(y[(i, j)] for j in candidate_sites) == 1

    # Assignment only to open stations
    for i in demand_nodes:
        for j in candidate_sites:
            model += y[(i, j)] <= x[j]

    # Open exactly p stations
    model += pulp.lpSum(x[j] for j in candidate_sites) == p

    model.solve(pulp.PULP_CBC_CMD(msg=False))

    opened = [j for j in candidate_sites if x[j].value() > 0.5]
    assignments = {
        i: j
        for i in demand_nodes
        for j in candidate_sites
        if y[(i, j)].value() > 0.5
    }
    return pulp.LpStatus[model.status], pulp.value(model.objective), opened, assignments


def station_loads(opened, assignments):
    """Total demand served by each opened station."""
    loads = {j: 0.0 for j in opened}
    for i, j in assignments.items():
        loads[j] += demand_nodes[i]["demand"]
    return loads


# -------------------------
# 5. Results and scenario analysis
# -------------------------
if __name__ == "__main__":
    P = 5  # number of stations for the detailed run

    status, total, opened, assignments = solve_p_median(P)
    print("Status:", status)
    print(f"Total weighted distance: {total:.3f}")

    print("\nOpened stations:")
    for j in opened:
        print(f"  - {j}")

    print("\nAssignments:")
    for i, j in assignments.items():
        print(f"  Demand node {i} served by station {j}")

    # Scenario analysis: effect of the number of stations p
    total_demand = sum(n["demand"] for n in demand_nodes.values())
    print("\nScenario analysis (effect of number of stations):")
    print(f"{'p':>3} | {'Total distance':>14} | {'Avg dist / demand':>17} | {'Max station load':>16}")
    for p in (3, 4, 5):
        _, z, opened_p, assign_p = solve_p_median(p)
        loads = station_loads(opened_p, assign_p)
        print(f"{p:>3} | {z:>14.3f} | {z / total_demand:>17.3f} | {max(loads.values()):>16.2f}")
