"""Original analysis with the version-dependent default."""
import json
from pathlib import Path
import pandas as pd

s = pd.Series(pd.Categorical(["A", "A", "B"], categories=list("ABC")))
fraction = float(s.groupby(s).size().gt(0).mean())
Path("coverage.json").write_text(json.dumps({"fraction": fraction}) + "\n", encoding="utf-8")
