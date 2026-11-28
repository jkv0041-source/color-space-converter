import numpy as np
import pytest
from converter import SPACES, rgb_to_xyz, rgb_to_yiq, rgb_to_ycbcr
from main import process_csv

@pytest.mark.parametrize("name", SPACES)
def test_round_trip(name):
    rgb = np.random.default_rng(0).random((500, 3))
    forward, inverse = SPACES[name][:2]
    np.testing.assert_allclose(inverse(forward(rgb)), rgb, atol=1e-5)

def test_white_and_black():
    np.testing.assert_allclose(rgb_to_xyz([1, 1, 1]), [0.95047, 1, 1.08883], atol=1e-4)
    np.testing.assert_allclose(rgb_to_xyz([0, 0, 0]), 0, atol=1e-12)
    np.testing.assert_allclose(rgb_to_yiq([1, 1, 1]), [1, 0, 0], atol=1e-5)
    np.testing.assert_allclose(rgb_to_ycbcr([1, 1, 1]), [1, .5, .5], atol=1e-5)

def test_red():
    np.testing.assert_allclose(rgb_to_xyz([1, 0, 0]), [0.4124564, 0.2126729, 0.0193339])
    np.testing.assert_allclose(rgb_to_ycbcr([1, 0, 0]), [0.299, 0.331264, 1.0], atol=1e-5)

@pytest.mark.parametrize("bad", ["300,0,0", "-1,0,0", "a,0,0", "1,2"])
def test_bad_csv_rejected(tmp_path, bad):
    source = tmp_path / "in.csv"
    source.write_text("r,g,b\n" + bad + "\n")
    with pytest.raises(ValueError):
        process_csv(source, tmp_path / "out.csv")
