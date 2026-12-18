"""Scoring logic for the Aerospace Material Selector.

Every criterion is turned into a 0-1 "goodness" value for each of the 300
test records (1 = best in the whole dataset). A material's score is the
weighted average of those values across all of its records, shown as 0-100.
"""

import pandas as pd

# Text ratings in the dataset -> numbers, so they can actually be scored.
# (The original version coerced these to NaN, so Durability was ignored.)
ORDINAL_MAPS = {
    "Durability": {"Low": 0.0, "Medium": 0.5, "High": 1.0},
    "Weight Efficiency": {"Poor": 0.0, "Good": 0.5, "Excellent": 1.0},
    "Vibration Damping": {"Low": 0.0, "Moderate": 0.5, "High": 1.0},
}

# key -> (dataset column, +1 higher is better / -1 lower is better,
#         short label, plain-English description)
CRITERIA = {
    "strength": ("Tensile Strength (MPa)", 1, "Strength",
                 "How much pulling force it can take before it breaks"),
    "light": ("ρ (kg/m³)", -1, "Lightness",
              "How little it weighs for its size (lower density is better)"),
    "durability": ("Durability", 1, "Durability",
                   "How well it holds up over repeated use"),
    "efficiency": ("Weight Efficiency", 1, "Weight efficiency",
                   "How much performance you get per kilogram"),
    "damping": ("Vibration Damping", 1, "Vibration damping",
                "How well it soaks up shaking instead of passing it on"),
    "life": ("Operational Life (years)", 1, "Service life",
             "How many years it stays in service"),
    "heat": ("Temperature (°C)", 1, "Temperature rating",
             "Recorded operating temperature (higher = milder conditions)"),
}

# Starting priorities per component (same emphasis as the original app,
# on a 0-10 scale). Users can change any of them in the interface.
COMPONENT_PRESETS = {
    "Wing": {"strength": 4, "light": 3, "durability": 3},
    "Fuselage": {"strength": 3, "light": 3, "durability": 4},
    "Landing Gear": {"strength": 5, "durability": 3, "light": 2},
    "Engine Component": {"strength": 3, "durability": 3, "heat": 4},
}

COMPONENT_PLAIN = {
    "Wing": "The wings carry the whole plane's weight in the air, so they need to be strong but light.",
    "Fuselage": "The body of the plane is pressurised and flexed on every flight, so it must last a long time.",
    "Landing Gear": "Takes the full impact of touching down, so raw strength matters most.",
    "Engine Component": "Sits next to extreme conditions, so temperature behaviour matters most.",
}


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy where every criterion column is numeric."""
    out = df.copy()
    for col, mapping in ORDINAL_MAPS.items():
        if col in out.columns:
            out[col] = out[col].map(mapping).astype(float)
    return out


def goodness_table(df: pd.DataFrame) -> pd.DataFrame:
    """0-1 goodness for every record and criterion (1 = best in dataset)."""
    num = prepare(df)
    out = pd.DataFrame(index=num.index)
    for key, (col, direction, _, _) in CRITERIA.items():
        s = pd.to_numeric(num[col], errors="coerce")
        lo, hi = s.min(), s.max()
        norm = (s - lo) / (hi - lo) if hi != lo else pd.Series(0.5, index=s.index)
        out[key] = norm if direction == 1 else 1 - norm
    out["Material Type"] = df["Material Type"].values
    return out


def score_materials(df: pd.DataFrame, weights: dict):
    """Score each material for the given criterion weights.

    Returns (scores, contributions, profile):
      scores        - Series, 0-100, sorted best first
      contributions - DataFrame, points each criterion adds to each score
      profile       - DataFrame, mean 0-100 goodness per criterion (all criteria)
    """
    g = goodness_table(df)
    profile = g.groupby("Material Type").mean() * 100

    active = {k: w for k, w in weights.items() if w > 0 and k in CRITERIA}
    if not active:
        raise ValueError("Pick at least one priority above zero.")
    total = sum(active.values())

    contributions = pd.DataFrame(
        {k: profile[k] * (w / total) for k, w in active.items()}
    )
    scores = contributions.sum(axis=1).sort_values(ascending=False)
    return scores, contributions.loc[scores.index], profile


def component_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Score of every material for every component using default priorities."""
    rows = {}
    for comp, preset in COMPONENT_PRESETS.items():
        scores, _, _ = score_materials(df, preset)
        rows[comp] = scores
    return pd.DataFrame(rows).T  # rows = components, columns = materials
