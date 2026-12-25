# When a Python update changes a scientific result

Two small analyses show how a library upgrade can change a result even while routine checks pass. Two other analyses test cases that should stay stable. All four use synthetic inputs. These are development examples. They measure library behavior and contain no AI performance results.

## Check the saved results

From the directory containing this file, use Python 3.12 to run both commands. These checks use only the standard library and read the saved JSON files without installing packages or accessing the network.

```sh
python replay.py verify records
python preflight.py verify preflight_records
```

| Measurement | Before | With new NumPy | With new NumPy and pandas | With explicit edits on the last version |
| --- | ---: | ---: | ---: | ---: |
| Reporting stations out of all deployed stations | 66.7% | 66.7% | 100.0% | 66.7% |
| Retained coordinate correction | 1.00 cm | 0.00 cm | 0.00 cm | 1.00 cm |
| SciPy trimmed mean | 1.5 | 1.5 | 1.5 | No edit |
| seaborn axis labels | A, B, C | A, B, C | A, B, C | No edit |

The first command checks package versions, full-precision measurements, reference values, proposed edits and routine checks. The second checks package versions, the trimmed mean and the plot’s labels and bars. Both commands exit with an error if any expected result differs.

## Why the two edits work

**Coverage.** Station A sends two records, B sends one and C sends none. Three records arrive under both versions. When pandas drops categories with no observations, the two reporting stations become the whole denominator and coverage rises to 100%. For a study of all three deployed stations, `observed=False` keeps C in the denominator. The reference calculation counts distinct reporting IDs independently and divides by the size of the deployment register. A study of active stations would need a different definition.

**Coordinates.** Adding 0.01 m to a NumPy float32 scalar representing 500,000 m produces a finite result in both versions. The newer type promotion rule loses the centimeter adjustment. Converting the origin to a Python float **before** addition preserves it. The check accepts an absolute error of one millionth of a centimeter.

**Stable controls.** The unmodified SciPy function `tmean` averages 1 and 2 after the interval [0, 10] excludes 100. With the same station data, seaborn’s `countplot` retains the three axis labels and draws two bars with heights 2 and 1. These specific checks do not establish that the packages are unaffected in general.

## Reproduce the three environments

The saved runs used Python 3.12.16 on Linux x86-64. These instructions pin the relevant packages and change one library at each step in a disposable environment. They require package downloads. The fresh runs go into separate directories to preserve the supplied records. No model account or private data is needed.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==1.26.4 pandas==2.2.3 scipy==1.17.0 seaborn==0.13.2 matplotlib==3.10.8
python replay.py before rerun
python preflight.py before rerun_controls

python -m pip install numpy==2.3.5
python replay.py middle rerun
python preflight.py middle rerun_controls

python -m pip install pandas==3.0.0
python replay.py after rerun
python preflight.py after rerun_controls

python replay.py verify rerun
python preflight.py verify rerun_controls
```

Compare `before` with `middle` to isolate the NumPy update. Compare `middle` with `after` to isolate pandas. A pandas 2.2.3 warning about the future grouping default is expected. The records preserve the warning classes. The versions of transitive dependencies can vary between installations.

## Inspect the station example

The eight lines in [case.toml](station/case.toml) describe the command, output field, units, absolute tolerance and location of the [methods note](station/methods.md). The configuration illustrates the proposed interface. To try the underlying analysis directly, run the following commands from this directory at each pandas version.

```sh
(cd station && python station.py && cat coverage.json)
```

The file records a fraction. The expected value is 2/3. The command writes 1 under pandas 3.0.0 because the script deliberately preserves the original default. In a working copy of [station.py](station/station.py), replace `s.groupby(s)` with `s.groupby(s, observed=False)` and run it again. Both versions should give 2/3 within the stated tolerance of 1e-9.

## Further reading and reuse

- [pandas 3.0 release notes](https://pandas.pydata.org/docs/whatsnew/v3.0.0.html) and [groupby documentation](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html)
- [NumPy 2.0 migration guide](https://numpy.org/doc/stable/numpy_2_0_migration_guide.html)
- [SciPy 1.17.0](https://pypi.org/project/scipy/1.17.0/) and [seaborn 0.13.2](https://pypi.org/project/seaborn/0.13.2/)

Original scripts and configuration use the [Apache License 2.0](LICENSE). Original documentation, synthetic data and recorded outputs use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit Abhishek Phadke and include the release link when available. Third-party packages retain their own licenses.
