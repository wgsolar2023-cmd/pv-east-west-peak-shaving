"""Download the PVGIS 5.2 hourly series and write data/pvgis_sg_2005_2020.csv.gz.

Site 1.35 N, 103.82 E; PVGIS-ERA5, 2005-2020; crystalline silicon, free-standing,
1 kWp, 0 % system loss. Raw JSON responses are cached in data/raw/ (not committed).
"""
import json
import pathlib
import urllib.parse
import urllib.request

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
URL = "https://re.jrc.ec.europa.eu/api/v5_2/seriescalc"
COMMON = dict(lat=1.35, lon=103.82, startyear=2005, endyear=2020, raddatabase="PVGIS-ERA5",
              pvcalculation=1, peakpower=1, loss=0, pvtechchoice="crystSi", mountingplace="free",
              trackingtype=0, usehorizon=1, outputformat="json", components=0)
# PVGIS azimuth: -90 = east, 90 = west
ARRAYS = {"h": (0, 0), "e5": (5, -90), "w5": (5, 90), "e10": (10, -90), "w10": (10, 90),
          "e15": (15, -90), "w15": (15, 90)}


def hourly(name, angle, aspect):
    raw = HERE / "data" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    path = raw / f"{name}.json"
    if not path.exists():
        query = urllib.parse.urlencode({**COMMON, "angle": angle, "aspect": aspect})
        with urllib.request.urlopen(f"{URL}?{query}", timeout=300) as r:
            path.write_bytes(r.read())
    return pd.DataFrame(json.loads(path.read_text())["outputs"]["hourly"])


def main():
    out = None
    for name, (angle, aspect) in ARRAYS.items():
        d = hourly(name, angle, aspect)
        if out is None:
            out = pd.DataFrame({"time_utc": d["time"], "t2m_c": d["T2m"], "ghi_w_m2": d["G(i)"]})
        assert (d["time"] == out["time_utc"]).all()
        out[f"p_{name}_w"] = d["P"]
    out.to_csv(HERE / "data" / "pvgis_sg_2005_2020.csv.gz", index=False,
               compression={"method": "gzip", "mtime": 0})
    print(f"{len(out)} hours written")


if __name__ == "__main__":
    main()
