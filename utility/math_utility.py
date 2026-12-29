import numpy as np
from PIL import Image


def shannon_entropy(image: Image.Image | np.ndarray) -> float:
	if isinstance(image, Image.Image):
		gray_arr = np.asarray(image.convert("L"), dtype=np.uint8)
	elif isinstance(image, np.ndarray):
		if image.ndim == 3 and image.shape[2] in (3, 4):
			mode = "RGBA" if image.shape[2] == 4 else "RGB"
			gray_arr = np.asarray(Image.fromarray(image, mode=mode).convert("L"), dtype=np.uint8)
		elif image.ndim == 2:
			gray_arr = image.astype(np.uint8)
		else:
			raise ValueError("Unsupported image array shape.")
	else:
		raise TypeError("Input must be a PIL Image or a NumPy array.")

	histogram = np.bincount(gray_arr.ravel(), minlength=256)
	total = histogram.sum()
	if total == 0:
		return 0.0

	probabilities = histogram / total
	probabilities = probabilities[probabilities > 0]

	return float(-np.sum(probabilities * np.log2(probabilities)))


def random_sample_indices(total: int, sample_size: int, seed: int = 42) -> np.ndarray:
	"""Return a random sample of indices from the range [0, total)."""
	rng = np.random.default_rng(seed)
	return rng.choice(total, size=sample_size, replace=False)
