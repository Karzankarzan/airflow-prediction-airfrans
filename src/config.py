"""
Project settings: paths, column names, inputs and targets.
Every script imports from this file, so all three of us use the same definitions.
"""

# Paths
DATASET_DIR = "data/Dataset"   # raw AirfRANS data (not on GitHub)
METADATA_DIR = "metadata"      # small shared tables (on GitHub)

# Columns of each simulation array returned by airfrans (N rows x 12 columns).
# The order still has to be verified when we open the first simulation.
COLUMNS = [
    "x", "y",                   # position of the mesh point (m)
    "inlet_u_x", "inlet_u_y",   # inlet velocity (m/s), the same for all points of one simulation
    "dist_to_airfoil",          # distance from the point to the airfoil surface (m)
    "normal_x", "normal_y",     # surface normal, non-zero only on the airfoil
    "u_x", "u_y",               # velocity at the point (m/s)
    "p",                        # reduced pressure (m2/s2)
    "nut",                      # turbulent viscosity (m2/s)
    "on_airfoil",               # True if the point lies on the airfoil surface
]

# What the model may use: everything known BEFORE running a CFD simulation
INPUTS = ["x", "y", "inlet_u_x", "inlet_u_y", "dist_to_airfoil",
          "normal_x", "normal_y", "on_airfoil"]

# What the model must predict: the RESULTS of the CFD simulation
TARGETS = ["u_x", "u_y", "p", "nut"]

# Safety check: a column can never be both an input and a target (that would be leakage)
assert not set(INPUTS) & set(TARGETS), "A column is both an input and a target"

# Physical constants (AirfRANS paper: air at 25 C, sea level)
NU = 1.56e-5   # kinematic viscosity of air (m2/s)
CHORD = 1.0    # airfoil chord length (m)

# Random seed: every run and every teammate gets the same "random" choices
SEED = 42
