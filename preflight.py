"""Check two unmodified scientific Python releases on synthetic inputs."""
import argparse
import json
import os
from pathlib import Path
import platform
import sys

PINS = {
    "before": ("1.26.4", "2.2.3"),
    "middle": ("2.3.5", "2.2.3"),
    "after": ("2.3.5", "3.0.0"),
}


def run():
    os.environ["MPLBACKEND"] = "Agg"
    import matplotlib
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    import scipy
    from scipy.stats import tmean
    import seaborn as sns

    data = np.array([1, 2, 100], dtype="float32")
    result = float(tmean(data, limits=(0, 10)))
    frame = pd.DataFrame({"station": pd.Categorical(["A", "A", "B"],
                                                    categories=["A", "B", "C"])})
    ax = sns.countplot(data=frame, x="station")
    labels = [x.get_text() for x in ax.get_xticklabels()]
    heights = [float(bar.get_height()) for bar in ax.patches]
    plt.close(ax.figure)
    return {
        "platform": [platform.system(), platform.machine(), platform.python_version()],
        "numpy": np.__version__, "pandas": pd.__version__, "scipy": scipy.__version__,
        "seaborn": sns.__version__, "matplotlib": matplotlib.__version__,
        "trimmed_mean": result, "station_labels": labels, "bar_heights": heights,
    }


def check(row, name):
    expected = {
        "numpy": PINS[name][0], "pandas": PINS[name][1], "scipy": "1.17.0",
        "seaborn": "0.13.2", "matplotlib": "3.10.8", "trimmed_mean": 1.5,
        "station_labels": ["A", "B", "C"], "bar_heights": [2.0, 1.0],
    }
    for key, val in expected.items():
        if row[key] != val:
            sys.exit(f"{name}: expected {key}={val}, received {row[key]}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=[*PINS, "verify"])
    p.add_argument("folder", type=Path)
    args = p.parse_args()
    if args.stage == "verify":
        for name in PINS:
            rec = json.loads((args.folder / (name + ".json")).read_text(encoding="utf-8"))
            check(rec, name)
            print(name, rec["platform"], rec["trimmed_mean"], rec["station_labels"], rec["bar_heights"])
    else:
        rec = run()
        check(rec, args.stage)
        args.folder.mkdir(exist_ok=True, parents=True)
        (args.folder / (args.stage + ".json")).write_text(
            json.dumps(rec, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print(args.stage, "checks passed")
