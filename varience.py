
from PIL import Image
import numpy as np


img_num = 1
img_path = f"data/raw/kodim{img_num:02d}.png"

img = Image.open(img_path).convert("RGB")
greyscale_img = img.convert("L")
pixels = np.asarray(img, dtype=np.float64)

channel_variance = np.var(pixels, axis=(0, 1))
channel_std = np.std(pixels, axis=(0, 1))

grayscale = np.asarray(greyscale_img, dtype=np.float64)

intensity_variance = np.var(grayscale)
intensity_std = np.std(grayscale)


# calculate Shannon entropy
# for a image of 256 greyscale levels, 
# say the the image is totally random, so p = 1/256,
# then the entropy is -256 * (1/256) * log2(1/256) = 8 bits/pixel
histogram = np.bincount(grayscale.astype(np.uint8).ravel(), minlength=256)
probabilities = histogram / histogram.sum()
probabilities = probabilities[probabilities > 0]
entropy = -np.sum(probabilities * np.log2(probabilities))




print(f"\nImage: kodim{img_num:02d}.png")
print(f"Resolution: {img.width} x {img.height}")

print("\n--- RGB Statistics ---")
print(f"Channel variance: {channel_variance}")
print(f"Channel std dev:  {channel_std}")

print("\n--- Grayscale Statistics ---")
print(f"Intensity variance: {intensity_variance:.4f}")
print(f"Intensity std dev:  {intensity_std:.4f}")
print(f"Shannon entropy:    {entropy:.4f} bits/pixel")
