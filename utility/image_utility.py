"""Image helpers.

Convention: every size passed to or returned by these functions is
``(width, height)``. NumPy's ``(height, width, channels)`` layout is handled
internally.
"""

import numpy as np
from PIL import Image


def get_size(image: Image.Image | np.ndarray) -> tuple[int, int]:
	"""Return the ``(width, height)`` of a PIL Image or NumPy array."""
	if isinstance(image, Image.Image):
		return image.size  # PIL is already (width, height)

	height, width = image.shape[:2]  # NumPy is (height, width, ...)
	return width, height


def tile_image(
	image: Image.Image | np.ndarray,
	tile_size: tuple[int, int],
	add_padding: bool = False,
) -> tuple[list[np.ndarray], tuple[int, int], np.ndarray]:
	"""
	Splits an image into smaller tiles of specified size.

	Args:
		image: Source image as a PIL Image or NumPy array.
		tile_size: Tile dimensions as ``(width, height)``.
		add_padding: If True, pads the right and bottom edges with zeros so both
			dimensions are divisible by ``tile_size``.

	Returns:
		A ``(tiles, tiled_size, padded_arr)`` tuple where ``tiles`` is a list of
		NumPy arrays in row-major order, ``tiled_size`` is ``(width, height)`` of
		the (optionally padded) array, and ``padded_arr`` is that array.
	"""
	tile_width, tile_height = tile_size
	img_arr = np.array(image)
	img_width, img_height = get_size(img_arr)

	if add_padding:
		pad_width = -img_width % tile_width
		pad_height = -img_height % tile_height

		# np.pad follows the array's axis order: rows (height) first.
		pad_widths = [(0, pad_height), (0, pad_width)]
		pad_widths += [(0, 0)] * (img_arr.ndim - 2)
		img_arr = np.pad(img_arr, pad_widths, mode="constant")

	tiled_width, tiled_height = get_size(img_arr)

	# Arrays are indexed [row (y), column (x)].
	tiles = [
		img_arr[y : y + tile_height, x : x + tile_width]
		for y in range(0, tiled_height, tile_height)
		for x in range(0, tiled_width, tile_width)
	]
	return tiles, (tiled_width, tiled_height), img_arr


def find_max_decomposition_levels(
	size: tuple[int, int],
	section_size: tuple[int, int],
	print_info: bool = False,
) -> int:
	"""
	Calculates the maximum number of decomposition levels for an image
	based on its dimensions and section size.

	Each decomposition level divides the current width and height by
	the corresponding section dimensions. Decomposition continues only
	while both dimensions are evenly divisible and large enough.

	Args:
		size: Image dimensions as ``(width, height)``.
		section_size: Section dimensions as ``(width, height)``.
		print_info: Whether to print the dimensions at each level.

	Returns:
		Maximum number of valid decomposition levels.

	Raises:
		ValueError: If a section dimension is not positive, or the section is (1, 1).
	"""
	width, height = size
	sec_width, sec_height = section_size

	# A (1, 1) section never shrinks the image, so the loop would not end.
	if sec_width < 1 or sec_height < 1 or (sec_width, sec_height) == (1, 1):
		raise ValueError(f"Invalid section_size (width, height): {section_size}")

	levels = 0
	while (
		width >= sec_width
		and height >= sec_height
		and width % sec_width == 0
		and height % sec_height == 0
	):
		width //= sec_width
		height //= sec_height
		levels += 1

		if print_info:
			print(f"Level {levels}: (width, height)=({width}, {height})")

	return levels


### Tiling entropy calculation Example
# tile_size = (16, 16)  # (width, height)
#
# tiles, tiled_size, padded_arr = tile_image(img, tile_size, add_padding=True)
# print(f"Number of tiles: {len(tiles)}")
# results = []
#
# for tile_idx, tile in enumerate(tiles):
# 	pixel_var = np.var(tile)
# 	channel_var = np.var(tile, axis=(0, 1))
#
# 	results.append({
# 		"tile_idx": tile_idx,
# 		"variance": pixel_var,
# 		"std_dev": np.sqrt(pixel_var),
# 		"R_var": channel_var[0],
# 		"G_var": channel_var[1],
# 		"B_var": channel_var[2],
# 		"entropy": shannon_entropy(tile),
# 	})
#
# # Create table
# df = pd.DataFrame(results)
# display(df)