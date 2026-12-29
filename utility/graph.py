"""Display helpers. Every size is ``(width, height)``."""

from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from PIL import Image

from utility.image_utility import get_size


@dataclass
class DisplayNode:
	"""
	A node representing a section of the image to be displayed.

	Args:
		idx: Position in the node list (row-major: left->right, top->bottom).
		row: Tile row, starting at 0 from the top.
		col: Tile column, starting at 0 from the left.
		pixel_idx: Flat index of the block's top-left pixel in the full image.
		width: Width of the block in pixels.
		height: Height of the block in pixels.
	"""

	idx: int
	row: int
	col: int
	pixel_idx: int
	width: int
	height: int

	@property
	def size(self) -> tuple[int, int]:
		"""Block size as ``(width, height)``."""
		return self.width, self.height

	@staticmethod
	def create_display_nodes(
		tiles: list[np.ndarray],
		image_size: tuple[int, int],
		section_size: tuple[int, int],
	) -> list["DisplayNode"]:
		"""Build display nodes for each tile in row-major order.

		Args:
			tiles: Sequence of tile arrays in row-major order.
			image_size: Full source image dimensions as ``(width, height)``.
			section_size: Dimensions of each display block as ``(width, height)``.

		Returns:
			List of ``DisplayNode`` instances positioned in the full image.
		"""
		img_width, img_height = image_size
		sec_width, sec_height = section_size
		tile_cols = (img_width + sec_width - 1) // sec_width

		nodes: list[DisplayNode] = []
		for i, tile in enumerate(tiles):
			tile_row, tile_col = divmod(i, tile_cols)
			px_x = tile_col * sec_width
			px_y = tile_row * sec_height
			tile_width, tile_height = get_size(tile)

			# Clamp edge tiles to the remaining image bounds so slicing stays exact.
			nodes.append(
				DisplayNode(
					idx=i,
					row=tile_row,
					col=tile_col,
					pixel_idx=px_y * img_width + px_x,
					width=min(sec_width, img_width - px_x, tile_width),
					height=min(sec_height, img_height - px_y, tile_height),
				)
			)
		return nodes

	@staticmethod
	def get_node(
		nodes: list["DisplayNode"],
		row: int,
		col: int,
		image_size: tuple[int, int],
		section_size: tuple[int, int],
	) -> "DisplayNode":
		"""
		Return the node at (row, col), counted from the top-left, starting at 0.

		Args:
			nodes: List of DisplayNode objects.
			row: The row index of the node to retrieve.
			col: The column index of the node to retrieve.
			image_size: The size of the original image as (width, height).
			section_size: The size of each section as (width, height).

		Returns:
			The DisplayNode at the specified position.

		Raises:
			IndexError: If the specified position is outside the grid or nodes list.
		"""
		img_width, img_height = image_size
		sec_width, sec_height = section_size

		# Ceiling division to get the number of columns and rows.
		n_cols = (img_width + sec_width - 1) // sec_width
		n_rows = (img_height + sec_height - 1) // sec_height
		if not (0 <= row < n_rows and 0 <= col < n_cols):
			raise IndexError(f"(row={row}, col={col}) is outside the {n_rows}x{n_cols} grid")

		flat_idx = row * n_cols + col
		if flat_idx >= len(nodes):
			raise IndexError(f"Flat index {flat_idx} is out of range for {len(nodes)} nodes")
		return nodes[flat_idx]


def _show_block(
	pixels: np.ndarray,
	position: tuple[int, int],
	section_size: tuple[int, int],
	label: str,
	show_full_context: bool,
	**imshow_kwargs,
) -> np.ndarray:
	"""Display the ``(width, height)`` block whose top-left corner is ``(x, y)``."""
	x, y = position
	img_width, img_height = get_size(pixels)
	sec_width, sec_height = section_size
	if not (0 <= x < img_width and 0 <= y < img_height):
		raise IndexError(f"(x={x}, y={y}) is outside the {img_width}x{img_height} image")

	block = pixels[y : y + sec_height, x : x + sec_width]
	block_width, block_height = get_size(block)

	if show_full_context:
		fig, (ax_full, ax_crop) = plt.subplots(1, 2, figsize=(9, 4.5))
		ax_full.imshow(pixels, **imshow_kwargs)
		ax_full.add_patch(
			Rectangle(
				(x - 0.5, y - 0.5),
				block_width,
				block_height,
				fill=False,
				edgecolor="red",
				linewidth=1.5,
			)
		)
		ax_full.set_title(f"Full image ({label})")
		ax_full.axis("off")

		ax_crop.imshow(block, **imshow_kwargs)
		ax_crop.set_title(f"Section ({x}, {y}) {block_width}x{block_height}")
		ax_crop.axis("off")
	else:
		fig, ax = plt.subplots(figsize=(4.5, 4.5))
		ax.imshow(block, **imshow_kwargs)
		ax.set_title(f"{label} ({x}, {y}) {block_width}x{block_height}")
		ax.axis("off")

	fig.tight_layout()
	plt.show()
	return block


def show_block_at_idx(
	image_or_pixels: Image.Image | np.ndarray,
	pixel_idx: int,
	section_size: tuple[int, int],
	show_full_context: bool = False,
	**imshow_kwargs,
) -> np.ndarray:
	"""Display the ``(width, height)`` section whose top-left pixel is ``pixel_idx``."""
	pixels = np.asarray(image_or_pixels)
	img_width, _ = get_size(pixels)
	y, x = divmod(pixel_idx, img_width)

	return _show_block(
		pixels,
		(x, y),
		section_size,
		f"pixel_idx={pixel_idx}",
		show_full_context,
		**imshow_kwargs,
	)


def show_block_at(
	image_or_pixels: Image.Image | np.ndarray,
	row: int,
	col: int,
	section_size: tuple[int, int],
	show_full_context: bool = False,
	**imshow_kwargs,
) -> np.ndarray:
	"""Display the section at grid position ``(row, col)``, counted from 0."""
	sec_width, sec_height = section_size

	return _show_block(
		np.asarray(image_or_pixels),
		(col * sec_width, row * sec_height),
		section_size,
		f"row={row}, col={col}",
		show_full_context,
		**imshow_kwargs,
	)


def show_each_section(
	image_or_pixels: Image.Image | np.ndarray,
	sections: list[DisplayNode],
	cols: int = 8,
	limit: int | None = 64,
	**imshow_kwargs,
) -> None:
	"""
	Show the first `limit` section blocks in a grid (`None` shows all).

	Args:
		image_or_pixels: The image or pixel array to display.
		sections: List of DisplayNode objects to show.
		cols: Number of columns in the display grid.
		limit: Maximum number of sections to display (None for all).
		**imshow_kwargs: Additional arguments for plt.imshow().
	"""
	pixels = np.asarray(image_or_pixels)
	shown = sections[:limit] if limit is not None else sections
	print(f"Showing {len(shown)} of {len(sections)} sections")
	if not shown:
		return

	rows = -(-len(shown) // cols)  # ceiling division

	fig, axes = plt.subplots(rows, cols, figsize=(cols * 1.5, rows * 1.8), squeeze=False)
	for ax in axes.flat:
		ax.axis("off")

	img_width, _ = get_size(pixels)
	for ax, sec in zip(axes.flat, shown):
		y, x = divmod(sec.pixel_idx, img_width)
		block = pixels[y : y + sec.height, x : x + sec.width]
		ax.imshow(block, **imshow_kwargs)
		ax.set_title(
			f"#{sec.idx} ({sec.row}, {sec.col})\npx {sec.pixel_idx}\n{sec.width}x{sec.height}",
			fontsize=7,
		)

	fig.suptitle(f"{len(shown)} of {len(sections)} sections")
	fig.tight_layout()
	plt.show()