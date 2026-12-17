"""Battery capacity needed to keep an office's grid import below a limit, by PV orientation.

Compares a 100 kWp horizontal array with tilted arrays split between east and west.
All capacities are nameplate kWh.
"""
import pathlib

import numpy as np
import pandas as pd

DATA = pathlib.Path(__file__).resolve().parent / "data" / "pvgis_sg_2005_2020.csv.gz"
PV_KWP = 100.0
DC_LIMIT_KW = 100.0 / 1.3        # inverter DC input limit
ETA_INV = 0.96                   # AC cap = 0.96 * 100 / 1.3 = 73.846 kW
USABLE = 0.8 * np.sqrt(0.9)      # usable depth times one-way discharge efficiency
SEED, N_BOOT = 20261210, 10_000


class Case:
    """Hourly inputs in Singapore time (UTC+8), weekdays of 2005-2020."""

    def __init__(self, path=DATA):
        d = pd.read_csv(path)
        t = pd.to_datetime(d["time_utc"], format="%Y%m%d:%H%M") + pd.Timedelta(hours=8)
        self.time = pd.DatetimeIndex(t)
        self.hour = (self.time.hour + self.time.minute / 60).to_numpy()
        self.weekday = (self.time.dayofweek < 5) & (self.time.year <= 2020)
        self.t2m, self.ghi = d["t2m_c"].to_numpy(), d["ghi_w_m2"].to_numpy()
        self.p = {c[2:-2]: d[c].to_numpy() / 1000 for c in d if c.startswith("p_")}  # kW per kWp

    def horizontal(self):
        return PV_KWP * self.p["h"]

    def split(self, tilt, west_share):
        return PV_KWP * ((1 - west_share) * self.p[f"e{tilt}"] + west_share * self.p[f"w{tilt}"])

    def load(self, peak_hour):
        """Synthetic office load in kW: base, occupancy, cooling and solar-gain terms."""
        return (20 + 30 * np.exp(-((self.hour - peak_hour) ** 2) / 18)
                + 2 * np.maximum(self.t2m - 24, 0) + 3 * self.ghi / 1000)

    def capacity(self, pv_dc, peak_hour, limit_kw=45.0):
        """Daily and annual battery capacity needed to hold grid import at limit_kw."""
        pv_ac = ETA_INV * np.minimum(pv_dc, DC_LIMIT_KW)
        gap = np.maximum(self.load(peak_hour) - pv_ac - limit_kw, 0)
        gap = pd.Series(gap, index=self.time)[self.weekday]
        daily = gap.groupby(gap.index.normalize()).sum() / USABLE
        annual = daily.groupby(daily.index.year).max()
        return dict(median=annual.median(), max=daily.max(), days=int((daily > 1e-9).sum()),
                    n_days=len(daily), gap_max_kw=gap.max(), gap_total_kwh=gap.sum(),
                    annual=annual)


def paired_bootstrap(a, b, n=N_BOOT, seed=SEED):
    """95 % interval of the relative difference (%) of medians, resampling years in pairs.

    Returns (low, high, zero_denominators). The interval is withheld (NaN) when any
    resample has a zero median in the denominator.
    """
    a, b = np.asarray(a), np.asarray(b)
    rng = np.random.default_rng(seed)
    out, zero = [], 0
    for _ in range(n):
        i = rng.integers(0, len(a), len(a))
        mb = np.median(b[i])
        if mb == 0:
            zero += 1
        else:
            out.append((np.median(a[i]) / mb - 1) * 100)
    if zero:
        return np.nan, np.nan, zero
    low, high = np.percentile(out, [2.5, 97.5])
    return low, high, 0
