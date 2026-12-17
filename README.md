# East-west PV orientation and battery capacity for peak shaving

Battery capacity needed to keep the grid import of a Singapore office below a limit, with horizontal and east-west split PV arrays, 2005-2020 hourly data.

新加坡办公负荷削峰所需的电池容量：比较水平方阵与东西分向方阵，使用 2005—2020 年逐时数据。

## Run

```sh
pip install -r requirements.txt
python3 main.py                # about 5 seconds
python3 tests/test_model.py
```

## Check

This is a clean implementation written on 17 December 2026 from the method in the paper, because the original scripts were not at hand when this repository was made. Its tables match supplementary Tables S1 and S2 (40 and 45 kW limits) and the same-tilt control of the paper, including the bootstrap intervals. The alternative transposition model of Table S6 and the 50 kW grid are not included.

## Contents

- `main.py` writes the tables in `results/`
- `model.py` load, PV and capacity model
- `fetch_pvgis.py` downloads the weather data again
- `data/` PVGIS series used

## Data

PVGIS 5.2, PVGIS-ERA5 (c) European Union, reused with attribution. The office load is synthetic.

Archive of the paper: https://doi.org/10.5281/zenodo.25193955

## Licence and AI use

Code: MIT (`LICENSE`). Third-party data keep their source terms. AI tools helped write this code; see `AI_ASSISTANCE.md`.

Author: Gang Wang (WG Solar Pte Ltd, Singapore), ORCID [0009-0005-6614-9558](https://orcid.org/0009-0005-6614-9558)
