"""Reproduce the result tables. Run: python3 main.py  (writes results/*.csv)"""
import pathlib

import pandas as pd

from model import Case, paired_bootstrap

OUT = pathlib.Path(__file__).resolve().parent / "results"


def peak_time_table(case):
    """Horizontal (H) against 10 degrees, 25:75 east-west (EW), occupancy peak 12:00-18:00."""
    rows = []
    for tau in range(12, 19):
        h, ew = case.capacity(case.horizontal(), tau), case.capacity(case.split(10, 0.75), tau)
        low, high, zero = paired_bootstrap(ew["annual"], h["annual"])
        rows.append(dict(peak=f"{tau}:00", h_median=h["median"], ew_median=ew["median"],
                         diff_pct=(ew["median"] / h["median"] - 1) * 100, low_pct=low, high_pct=high,
                         zero_denominators=zero, h_max=h["max"], ew_max=ew["max"],
                         h_days=h["days"], ew_days=ew["days"]))
    return pd.DataFrame(rows)


def same_tilt_table(case):
    """Separate the 10 degree tilt (equal east-west against H) from the added west share."""
    rows = []
    for tau in range(12, 19):
        h = case.capacity(case.horizontal(), tau)
        m = {w: case.capacity(case.split(10, w), tau) for w in (0, 0.5, 0.75, 1)}
        low, high, zero = paired_bootstrap(m[0.75]["annual"], m[0.5]["annual"])
        rows.append(dict(peak=f"{tau}:00", h=h["median"], **{f"west_{w}": m[w]["median"] for w in m},
                         equal_split_effect_pct=(m[0.5]["median"] / h["median"] - 1) * 100,
                         west_share_effect_pct=(m[0.75]["median"] / m[0.5]["median"] - 1) * 100,
                         low_pct=low, high_pct=high, zero_denominators=zero,
                         days_equal=m[0.5]["days"], days_west75=m[0.75]["days"]))
    return pd.DataFrame(rows)


def tilt_grid(case):
    """Tilt by west share at a 14:00 occupancy peak, import limits of 40 and 45 kW."""
    rows = []
    for limit in (40, 45):
        arrays = [(0, None, case.horizontal())]
        arrays += [(t, w, case.split(t, w)) for t in (5, 10, 15) for w in (0, 0.25, 0.5, 0.75, 1)]
        for tilt, west, pv in arrays:
            c = case.capacity(pv, 14, limit)
            c.pop("annual"), c.pop("n_days")
            rows.append(dict(limit_kw=limit, tilt_deg=tilt, west_share=west, **c))
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(exist_ok=True)
    case = Case()
    for name, fn in (("peak_time", peak_time_table), ("same_tilt", same_tilt_table),
                     ("tilt_grid", tilt_grid)):
        table = fn(case)
        table.to_csv(OUT / f"{name}.csv", index=False, float_format="%.6f")
        print(f"\n{name}\n{table.round(3).to_string(index=False)}")


if __name__ == "__main__":
    main()
