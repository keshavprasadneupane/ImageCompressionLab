from dataclasses import dataclass
from itertools import combinations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from PIL import Image


@dataclass
class Node:
	idx: int      # flat index of the block's top-left pixel in the full image
	width: int
	height: int
	level: int
	children: list['Node'] | None = None


def return_pixels_from_idx(pixels: np.ndarray, idx: int, width: int, height: int) -> np.ndarray:
	"""Return the height x width block that starts at idx."""
	y, x = divmod(idx, pixels.shape[1])  # IMAGE width, not block width
	return pixels[y:y + height, x:x + width]


def block_stats(block: np.ndarray) -> tuple[float, float, float]:
	"""Mean, variance and entropy of a block."""
	hist, _ = np.histogram(block, bins=256, range=(0, 256))
	p = hist[hist > 0] / block.size
	entropy = -np.sum(p * np.log2(p))
	return float(block.mean()), float(block.var()), float(entropy)


def similarity_measure(
	mean1: float,
	mean2: float,
	variance1: float,
	variance2: float,
	entropy1: float,
	entropy2: float,
) -> float:
	"""A difference score: 0 means identical statistics."""
	w1, w2, w3 = 0.2, 0.6, 0.2

	mean_diff = abs(mean1 - mean2) / 255.0
	variance_diff = abs(variance1 - variance2) / (255.0 ** 2)
	entropy_diff = abs(entropy1 - entropy2) / 8.0

	return w1 * mean_diff + w2 * variance_diff + w3 * entropy_diff


def recursively_divide_image(
	pixels: np.ndarray,
	initial_idx: int,
	width: int,
	height: int,
	current_level: int,
	max_level: int,
	threshold: float = 0.05,
	min_size: int = 4,
) -> Node:
	node = Node(initial_idx, width, height, current_level)

	left_w, top_h = width // 2, height // 2
	# Stop: depth limit, or a child would be too small
	if current_level >= max_level or min(left_w, top_h) < min_size:
		return node

	right_w, bottom_h = width - left_w, height - top_h
	stride = pixels.shape[1]
	bottom_idx = initial_idx + top_h * stride
	children = [  # (idx, width, height)
		(initial_idx, left_w, top_h),              # top-left
		(initial_idx + left_w, right_w, top_h),    # top-right
		(bottom_idx, left_w, bottom_h),            # bottom-left
		(bottom_idx + left_w, right_w, bottom_h),  # bottom-right
	]

	stats = [block_stats(return_pixels_from_idx(pixels, i, w, h)) for i, w, h in children]

	max_diff = max(
		similarity_measure(a[0], b[0], a[1], b[1], a[2], b[2])
		for a, b in combinations(stats, 2)
	)

	if max_diff > threshold:
		node.children = [
			recursively_divide_image(
				pixels, i, w, h, current_level + 1, max_level, threshold, min_size
			)
			for i, w, h in children
		]

	return node


def get_leaves(node: Node) -> list[Node]:
	if node.children is None:
		return [node]
	return [leaf for child in node.children for leaf in get_leaves(child)]


def show_sections(pixels: np.ndarray, root: Node) -> None:
	"""Draw every leaf block over the image, coloured by depth."""
	leaves = get_leaves(root)
	colors = plt.cm.tab10.colors

	fig, ax = plt.subplots(figsize=(8, 8))
	ax.imshow(pixels, cmap="gray", vmin=0, vmax=255)

	for leaf in leaves:
		y, x = divmod(leaf.idx, pixels.shape[1])
		ax.add_patch(Rectangle(
			(x - 0.5, y - 0.5), leaf.width, leaf.height,
			fill=False,
			edgecolor=colors[leaf.level % len(colors)],
			linewidth=1,
		))

	ax.set_title(f"{len(leaves)} sections")
	ax.axis("off")


def show_each_section(pixels: np.ndarray, root: Node, cols: int = 8, limit: int = 64) -> None:
	"""Show the first `limit` leaf blocks one by one."""
	all_leaves = get_leaves(root)
	leaves = all_leaves[:limit]
	rows = -(-len(leaves) // cols)  # ceiling division

	fig, axes = plt.subplots(rows, cols, figsize=(cols * 1.5, rows * 1.3), squeeze=False)
	for ax in axes.flat:
		ax.axis("off")

	for i, (ax, leaf) in enumerate(zip(axes.flat, leaves)):
		ax.imshow(return_pixels_from_idx(pixels, leaf.idx, leaf.width, leaf.height),
				  cmap="gray", vmin=0, vmax=255)
		ax.set_title(f"#{i} L{leaf.level} {leaf.width}x{leaf.height}", fontsize=8)

	fig.suptitle(f"{len(leaves)} of {len(all_leaves)} sections")
	fig.tight_layout()


def load_image(path: str, max_side: int = 512) -> np.ndarray:
	"""Grayscale, keeps the rectangle shape, shrinks only if larger than max_side."""
	img = Image.open(path).convert("L")
	img.thumbnail((max_side, max_side))
	return np.array(img)


# Settings: change these and re-run
IMAGE_PATH = "data/raw/kodim01.png"
THRESHOLD = 0.025    # lower = more sections
MAX_LEVEL = 4

pixels = load_image(IMAGE_PATH)
height, width = pixels.shape
root = recursively_divide_image(
	pixels, 0, width, height, 0, MAX_LEVEL, threshold=THRESHOLD
)
show_sections(pixels, root)
show_each_section(pixels, root)
plt.show()








# Result
# From preliminary tests across 4–5 images, quadtree segmentation driven 
# by the similarity measure proved ineffective. 
# it mostly collapsed into either a uniform grid or no split at all,
# with little adaptive detail:
# * **Threshold around `1e-3` (~1/1000):** Over-segments into a near-uniform grid.
# * **Threshold around `1e-2` (~1/100):** Under-segments, keeping the entire image as a single block.