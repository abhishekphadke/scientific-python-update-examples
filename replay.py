"""Two small dependency-update cases for the Catalyst proposal, Python 3.12.

Run once in each environment to save JSON, then use the verify command.
See README.md for exact commands. No network, AI model, or private data needed
once the dependencies are installed. This script does not edit project files.
"""
import argparse
import json
import math
from pathlib import Path
import platform
import sys
import warnings

PINS = {
    "before": ("1.26.4", "2.2.3"),
    "middle": ("2.3.5", "2.2.3"),
    "after": ("2.3.5", "3.0.0"),
}

def station_report(pd):
    # Three deployed stations, but only two returned records.
    observed_ids = ["A", "A", "B"]
    stations = ["A", "B", "C"]
    df = pd.DataFrame({"station": pd.Categorical(observed_ids, categories=stations)})
    counts = df.groupby("station").size()
    explicit_counts = df.groupby("station", observed=False).size()

    def report(series):
        return {
            "counts": {str(k): int(v) for k, v in series.items()},
            "coverage": float(series.gt(0).mean()),
            "record_count_check": int(series.sum()) == len(observed_ids)
        }
    return {
        "default": report(counts),
        "candidate": report(explicit_counts),
        "reference": len(set(observed_ids) & set(stations)) / len(stations)
    }

def coordinate_report(np):
    # A one-centimeter correction to a large, exactly representable origin.
    origin = np.float32(500000.0)
    delta = 0.01
    raw = origin + delta
    explicit = float(origin) + delta

    def report(result):
        return {
            "result_type": type(result).__name__,
            "coordinate_m": float(result),
            "retained_cm": (float(result) - float(origin)) * 100,
            "finite_check": bool(math.isfinite(result))
        }
    return {"default": report(raw), "candidate": report(explicit), "reference_cm": 1.0}

def record(role, folder):
    import numpy as np
    import pandas as pd
    versions = (np.__version__, pd.__version__)
    if versions != PINS[role]:
        raise SystemExit(f"{role} requires NumPy and pandas {PINS[role]}, found {versions}")
    with warnings.catch_warnings(record=True) as notes:
        warnings.simplefilter("always")
        result = {
            "python": platform.python_version(), "numpy": versions[0], "pandas": versions[1],
            "stations": station_report(pd), "coordinate": coordinate_report(np),
        }
    result["warning_types"] = sorted(set(note.category.__name__ for note in notes))
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / (role + ".json")
    path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Wrote {path}")

def require(condition, label):
    if not condition:
        raise SystemExit("Mismatch in " + label)

def verify(folder):
    records = {}
    for role, pins in PINS.items():
        r = json.loads((folder / (role + ".json")).read_text(encoding="utf-8"))
        records[role] = r
        require((r["numpy"], r["pandas"]) == pins, role + " versions")
        stations, coord = r["stations"], r["coordinate"]
        require(math.isclose(stations["reference"], 2 / 3), role + " station reference")
        require(math.isclose(coord["reference_cm"], 1.0), role + " coordinate reference")
        for variant in ("default", "candidate"):
            a, b = stations[variant], coord[variant]
            require(a["record_count_check"] and b["finite_check"], role + " basic checks")
            observed_only = role == "after" and variant == "default"
            lost_detail = role != "before" and variant == "default"
            expected = {"A": 2, "B": 1} if observed_only else {"A": 2, "B": 1, "C": 0}
            require(a["counts"] == expected, role + " groups " + variant)
            require(math.isclose(a["coverage"], 1.0 if observed_only else 2 / 3),
                    role + " coverage " + variant)
            require(math.isclose(b["retained_cm"], 0.0 if lost_detail else 1.0, abs_tol=1e-6),
                    role + " offset " + variant)
    require(len({r["python"] for r in records.values()}) == 1, "Python versions differ")
    print("Validated three environments and both candidate changes.")
    print("Case               Before     Update     With edit")
    for label, old, new, key, metric, fmt in (
        ("Station coverage", "middle", "after", "stations", "coverage", ".1%"),
        ("Correction (cm)", "before", "middle", "coordinate", "retained_cm", ".2f"),
    ):
        vals = [records[old][key]["default"][metric], records[new][key]["default"][metric],
                records[new][key]["candidate"][metric]]
        print(f"{label:18} " + " ".join(format(v,fmt).rjust(9) for v in vals))
    print("Each basic check passed. These are constructed examples, not a test of the proposed agent.")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=[*PINS, "verify"])
    p.add_argument("folder", type=Path)
    args = p.parse_args()
    if args.command == "verify":
        verify(args.folder)
    else:
        record(args.command, args.folder)
