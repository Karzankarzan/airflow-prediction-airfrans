"""
Step 1.2: build the simulation index (one row per simulation).
Reads only the folder names and manifest.json, not the heavy mesh files.
"""
import os
import json

import config

# 1. List the simulation folders (everything except manifest.json)
names = sorted(n for n in os.listdir(config.DATASET_DIR) if n != "manifest.json")
print("Number of simulations:", len(names))
print("First name:", names[0])

# 2. Look inside manifest.json (the official splits)
with open(os.path.join(config.DATASET_DIR, "manifest.json")) as f:
    manifest = json.load(f)

for key, value in manifest.items():
    print(key, "->", len(value), "simulations")

 # 3. Cut each name into its parameters
import pandas as pd
pd.set_option("display.max_columns", None)   # show all columns when printing


def parse_name(name):
    """Turn one simulation name into a dictionary of its parameters."""
    parts = name.split("_")                     # cut the name at each "_"
    numbers = [float(p) for p in parts[2:]]     # skip "airFoil2D" and "SST", turn text into numbers
    U, aoa = numbers[0], numbers[1]             # first two numbers: inlet speed and angle of attack
    shape = numbers[2:]                         # the rest: the NACA shape numbers

    row = {"name": name, "U": U, "AoA": aoa, "thickness": shape[-1]}   # last shape number = thickness
    if len(shape) == 3:                         # 3 shape numbers: M, P, XX
        row["naca_series"] = "4-digit"
        row["M"], row["P"] = shape[0], shape[1]
    elif len(shape) == 4:                       # 4 shape numbers: L, P, Q, XX
        row["naca_series"] = "5-digit"
        row["L"], row["P"], row["Q"] = shape[0], shape[1], shape[2]
    else:
        row["naca_series"] = "unknown"          # should never happen; we check below
    return row


rows = [parse_name(n) for n in names]           # apply the function to all 1,000 names
index = pd.DataFrame(rows)                      # turn the list of rows into a table

print(index.head())                             # show the first 5 rows
print(index["naca_series"].value_counts())      # how many 4-digit and 5-digit airfoils?   

# 4. Add an ID and the official split (from manifest.json)
index.insert(0, "sim_id", range(len(index)))   # number the simulations 0, 1, 2, ... 999

train_set = set(manifest["full_train"])
test_set = set(manifest["full_test"])


def official_split(name):
    """Return 'train' or 'test' according to the official AirfRANS split."""
    if name in train_set:
        return "train"
    if name in test_set:
        return "test"
    return "missing"


index["full_split"] = index["name"].map(official_split)
print(index["full_split"].value_counts())

# 5. Reynolds number (computed from U), useful for describing the simulations
index["Re"] = index["U"] * config.CHORD / config.NU

# 6. Checks: does every simulation match the paper's description?
print(index[["U", "Re", "AoA", "thickness"]].describe().round(2))

assert (index["full_split"] != "missing").all(), "Some simulations are in neither full_train nor full_test"
assert not (train_set & test_set), "A simulation is in both full_train and full_test"
assert index["AoA"].between(-5, 15).all(), "AoA outside -5 to 15 degrees"
assert index["Re"].between(1.9e6, 6.1e6).all(), "Reynolds number outside about 2 to 6 million"
assert index["thickness"].between(5, 20).all(), "Thickness outside 5 to 20 percent"
q = index.loc[index["naca_series"] == "5-digit", "Q"]
assert q.isin([0, 1]).all(), "Q is not always 0 or 1"
print("All checks passed")

# 7. Save the index (small file, shared with the team through GitHub)
os.makedirs(config.METADATA_DIR, exist_ok=True)
out_path = os.path.join(config.METADATA_DIR, "sim_index.csv")
index.to_csv(out_path, index=False)
print("Saved", len(index), "rows to", out_path)
