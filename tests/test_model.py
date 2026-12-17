"""Check the model against the values published in the paper. Run: python3 tests/test_model.py"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from model import Case, paired_bootstrap  # noqa: E402

# peak hour: H median, EW median, H max, EW max, H days, EW days (supplementary Table S1)
PUBLISHED = {12: (1.460, 1.542, 18.455, 18.694, 22, 22), 14: (8.393, 8.471, 27.542, 27.645, 57, 58),
             16: (28.124, 27.647, 54.475, 54.622, 2680, 1514),
             18: (52.145, 47.784, 63.503, 63.574, 4174, 4174)}


def test_published_values():
    case = Case()
    for tau, want in PUBLISHED.items():
        h, ew = case.capacity(case.horizontal(), tau), case.capacity(case.split(10, 0.75), tau)
        got = (h["median"], ew["median"], h["max"], ew["max"], h["days"], ew["days"])
        assert h["n_days"] == 4174
        assert all(abs(g - w) < 6e-4 for g, w in zip(got, want)), (tau, got)


def test_bootstrap_interval():
    case = Case()
    h, ew = case.capacity(case.horizontal(), 14), case.capacity(case.split(10, 0.75), 14)
    low, high, zero = paired_bootstrap(ew["annual"], h["annual"])
    assert zero == 0 and abs(low - 0.598) < 6e-4 and abs(high - 4.464) < 6e-4


if __name__ == "__main__":
    test_published_values()
    test_bootstrap_interval()
    print("all tests passed")
