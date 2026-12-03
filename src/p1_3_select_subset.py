"""
Step 1.3: select a stratified subset of 100 training simulations.
Every combination of speed range, angle range and NACA series is represented,
and the fixed seed makes the choice identical for everyone.
"""
import os

import pandas as pd
from sklearn.model_selection import train_test_split

import config

# 1. Load the simulation index and keep only the official training simulations
index = pd.read_csv(os.path.join(config.METADATA_DIR, "sim_index.csv"))
train = index[index["full_split"] == "train"].copy()
print("Training simulations:", len(train))

# 2. Cut speed and angle into 3 equal ranges each (edges from the paper's ranges)
#    U from Re 2 to 6 million: U = Re * NU / CHORD, so 31.2 to 93.6 m/s
train["U_bin"] = pd.cut(train["U"], bins=[31.2, 52.0, 72.8, 93.6],
                        labels=["low", "mid", "high"], include_lowest=True)
train["AoA_bin"] = pd.cut(train["AoA"], bins=[-5, 5 / 3, 25 / 3, 15],
                          labels=["low", "mid", "high"], include_lowest=True)

# 3. One group label per simulation, e.g. "high_low_5-digit"
train["stratum"] = (train["U_bin"].astype(str) + "_" + train["AoA_bin"].astype(str)
                    + "_" + train["naca_series"])
print("Number of groups:", train["stratum"].nunique())

# 4. Pick 100 simulations, keeping the share of every group
subset, _ = train_test_split(train, train_size=100, stratify=train["stratum"],
                             random_state=config.SEED)

# 5. Compare: share of each group in all training simulations vs in the subset
comparison = pd.DataFrame({
    "train_%": (train["stratum"].value_counts(normalize=True) * 100).round(1),
    "subset_%": (subset["stratum"].value_counts(normalize=True) * 100).round(1),
})
print(comparison.sort_index())

# 6. Save the list of the 100 selected simulations
subset = subset.sort_values("sim_id")
out_path = os.path.join(config.METADATA_DIR, "subset_100.csv")
subset[["sim_id", "name", "U", "AoA", "naca_series", "stratum"]].to_csv(out_path, index=False)
print("Saved", len(subset), "simulations to", out_path)
