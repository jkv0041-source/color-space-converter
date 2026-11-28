"""Color space conversions using linear algebra. Arrays have shape (..., 3)."""
import numpy as np

# Linear sRGB -> CIE XYZ (D65 white)
RGB_TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375],
                       [0.2126729, 0.7151522, 0.0721750],
                       [0.0193339, 0.1191920, 0.9503041]])
# The next two apply to gamma-encoded RGB
RGB_TO_YIQ = np.array([[0.299, 0.587, 0.114],
                       [0.595716, -0.274453, -0.321263],
                       [0.211456, -0.522591, 0.311135]])
# Full-range BT.601 (JPEG), values in 0..1
RGB_TO_YCBCR = np.array([[0.299, 0.587, 0.114],
                         [-0.168736, -0.331264, 0.5],
                         [0.5, -0.418688, -0.081312]])
YCBCR_OFFSET = np.array([0.0, 0.5, 0.5])

def apply_matrix(matrix, colors):
    """new_color = matrix @ color, applied to every color (row vectors)."""
    return np.asarray(colors, dtype=float) @ matrix.T

def rgb_to_yiq(rgb):
    return apply_matrix(RGB_TO_YIQ, rgb)

def yiq_to_rgb(yiq):
    return apply_matrix(np.linalg.inv(RGB_TO_YIQ), yiq)

def rgb_to_ycbcr(rgb):
    return apply_matrix(RGB_TO_YCBCR, rgb) + YCBCR_OFFSET

def ycbcr_to_rgb(ycc):
    return apply_matrix(np.linalg.inv(RGB_TO_YCBCR), np.asarray(ycc) - YCBCR_OFFSET)

def rgb_to_xyz(rgb):
    rgb = np.asarray(rgb, dtype=float)
    # Undo sRGB gamma first: this step is NOT linear
    linear = np.where(rgb <= 0.04045, rgb / 12.92,
                      ((np.maximum(rgb, 0) + 0.055) / 1.055) ** 2.4)
    return apply_matrix(RGB_TO_XYZ, linear)

def xyz_to_rgb(xyz):
    linear = apply_matrix(np.linalg.inv(RGB_TO_XYZ), xyz)
    return np.where(linear <= 0.0031308, linear * 12.92,
                    1.055 * np.maximum(linear, 0) ** (1 / 2.4) - 0.055)

# name: (forward, inverse, channel names, display minimums, display maximums)
SPACES = {
    "yiq": (rgb_to_yiq, yiq_to_rgb, ("Y", "I", "Q"),
            (0, -0.5957, -0.5226), (1, 0.5957, 0.5226)),
    "ycbcr": (rgb_to_ycbcr, ycbcr_to_rgb, ("Y", "Cb", "Cr"), (0, 0, 0), (1, 1, 1)),
    "xyz": (rgb_to_xyz, xyz_to_rgb, ("X", "Y", "Z"), (0, 0, 0), (0.95047, 1, 1.08883)),
}
