"""Convert every image and color list in input/ and write results to output/."""
import csv
from pathlib import Path
import numpy as np
from PIL import Image
from converter import SPACES

ROOT = Path(__file__).parent
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".bmp"}

def to_uint8(a):
    return np.round(np.clip(a, 0, 1) * 255).astype(np.uint8)

def process_image(path, out):
    out.mkdir(parents=True, exist_ok=True)
    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=float) / 255
    for name, (forward, inverse, channels, low, high) in SPACES.items():
        values = forward(rgb)
        # One grayscale picture per channel, scaled to 0..255 for viewing
        shown = to_uint8((values - low) / (np.array(high) - low))
        for i, channel in enumerate(channels):
            Image.fromarray(shown[..., i]).save(out / f"{name}_{i+1}_{channel}.png")
        # Convert back to RGB to prove the inverse works
        Image.fromarray(to_uint8(inverse(values))).save(out / f"{name}_back_to_rgb.png")

def process_csv(path, out_path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    results = []
    for line, row in enumerate(rows, start=2):
        try:
            rgb = [int(row[k]) for k in ("r", "g", "b")]
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"{path.name} line {line}: need whole numbers in columns r,g,b")
        if not all(0 <= v <= 255 for v in rgb):
            raise ValueError(f"{path.name} line {line}: values must be 0..255")
        result = {"name": row.get("name", ""), "r": rgb[0], "g": rgb[1], "b": rgb[2]}
        for space, (forward, _, channels, _, _) in SPACES.items():
            for channel, value in zip(channels, forward(np.array(rgb) / 255)):
                result[f"{space}_{channel}"] = f"{round(float(value), 4) + 0.0:.4f}"
        results.append(result)
    if not results:
        print(f"Skipped empty file: {path.name}")
        return
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

def main():
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    for path in sorted((ROOT / "input").iterdir()):
        suffix = path.suffix.lower()
        if suffix in IMAGE_TYPES:
            process_image(path, out / f"{path.stem}_{suffix[1:]}")
        elif suffix == ".csv":
            process_csv(path, out / f"{path.stem}_converted.csv")
        else:
            continue
        print(f"Converted: {path.name}")

if __name__ == "__main__":
    main()
