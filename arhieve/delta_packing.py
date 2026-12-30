import json
import struct
from pathlib import Path
from dataclasses import dataclass

import numpy as np
from PIL import Image

from utility.image_utility import tile_image

IMG_NUM = 14
IMG_PATH = f"data/raw/kodim{IMG_NUM:02d}.png"
SECTION_SIZE: tuple[int, int] = (24, 24)  # (width, height)
OUT_DIR = Path("data/temp/section")
TILE_IDX = 0


def find_mean_absolute_error(point: np.ndarray, arr: np.ndarray) -> np.ndarray:
	"""Calculate mean absolute error independently for each color channel."""
	return np.mean(np.abs(arr.astype(np.int16) - point), axis=(0, 1))


@dataclass
class Delta:
	"""Structure of arrays: per-channel deltas from the tile's median color."""
	shape: tuple[int, int]  # (height, width)
	median: np.ndarray      # (3,) uint8, needed for reconstruction
	delta_r: np.ndarray     # (H*W,) int16
	delta_g: np.ndarray
	delta_b: np.ndarray

	@classmethod
	def from_tile(cls, tile: np.ndarray) -> "Delta":
		"""Encode an (H, W, 3) uint8 tile."""
		median = np.median(tile, axis=(0, 1)).astype(np.uint8)
		deltas = tile.astype(np.int16) - median
		r, g, b = deltas.reshape(-1, 3).T
		return cls(
			shape=tile.shape[:2],
			median=median,
			delta_r=r,
			delta_g=g,
			delta_b=b,
		)

	def to_tile(self) -> np.ndarray:
		"""Decode back to an (H, W, 3) uint8 tile."""
		deltas = np.stack([self.delta_r, self.delta_g, self.delta_b], axis=-1)
		pixels = deltas + self.median.astype(np.int16)
		return pixels.reshape(*self.shape, 3).astype(np.uint8)

	def save_format(self) -> dict:
		"""Return a dictionary representation suitable for saving to JSON."""
		return {
			"shape": list(self.shape),
			"md": self.median.tolist(),
			"dr": self.delta_r.tolist(),
			"dg": self.delta_g.tolist(),
			"db": self.delta_b.tolist(),
		}

	@classmethod
	def from_save_format(cls, data: dict) -> "Delta":
		"""Rebuild a Delta from a dictionary loaded from JSON."""
		return cls(
			shape=tuple(data["shape"]),
			median=np.array(data["md"], dtype=np.uint8),
			delta_r=np.array(data["dr"], dtype=np.int16),
			delta_g=np.array(data["dg"], dtype=np.int16),
			delta_b=np.array(data["db"], dtype=np.int16),
		)


def pack_delta(delta: Delta) -> bytes:
	"""Header (h, w, median), then per channel: min, bit width, packed values."""
	out = bytearray(struct.pack("<HH3B", *delta.shape, *delta.median.tolist()))
	for d in (delta.delta_r, delta.delta_g, delta.delta_b):
		low = int(d.min())
		values = (d - low).astype(np.uint8)  # now all >= 0
		width = int(values.max()).bit_length()
		bits = (values[:, None] >> np.arange(width - 1, -1, -1)) & 1
		out += struct.pack("<hB", low, width)
		out += np.packbits(bits.astype(np.uint8)).tobytes()
	return bytes(out)


def unpack_delta(data: bytes) -> Delta:
	"""Inverse of pack_delta."""
	h, w, *median = struct.unpack_from("<HH3B", data, 0)
	offset, n, channels = 7, h * w, []
	for _ in range(3):
		low, width = struct.unpack_from("<hB", data, offset)
		offset += 3
		size = (n * width + 7) // 8
		raw = np.frombuffer(data, np.uint8, count=size, offset=offset)
		bits = np.unpackbits(raw, count=n * width).reshape(n, width)
		values = bits @ (1 << np.arange(width - 1, -1, -1))
		channels.append((values + low).astype(np.int16))
		offset += size
	return Delta((h, w), np.array(median, dtype=np.uint8), *channels)

def main() -> None:
	img = Image.open(IMG_PATH).convert("RGB")
	tiles, _, _ = tile_image(img, SECTION_SIZE, add_padding=True)

	current_tile = np.array(tiles[TILE_IDX])
	delta = Delta.from_tile(current_tile)

	OUT_DIR.mkdir(parents=True, exist_ok=True)
	stem = f"kodim{IMG_NUM:02d}_tile{TILE_IDX:03d}"
	bmp_path = OUT_DIR / f"{stem}.bmp"
	png_path = OUT_DIR / f"{stem}.png"
	json_path = OUT_DIR / f"{stem}.json"
	bin_path = OUT_DIR / f"{stem}.bin"

	Image.fromarray(current_tile).save(bmp_path)
	Image.fromarray(current_tile).save(png_path, optimize=True)
	json_path.write_text(json.dumps(delta.save_format(), separators=(",", ":")))
	bin_path.write_bytes(pack_delta(delta))

	# verify the formats by reading them back from disk
	with Image.open(png_path) as png:
		from_png = np.array(png)
	from_json = Delta.from_save_format(json.loads(json_path.read_text())).to_tile()
	from_bin = unpack_delta(bin_path.read_bytes()).to_tile()
	assert np.array_equal(from_png, current_tile), "PNG reconstruction mismatch"
	assert np.array_equal(from_json, current_tile), "JSON reconstruction mismatch"
	assert np.array_equal(from_bin, current_tile), "binary reconstruction mismatch"

	bmp_size = bmp_path.stat().st_size
	for name, path in [
		("BMP", bmp_path),
		("PNG", png_path),
		("delta JSON", json_path),
		("delta BIN", bin_path),
	]:
		size = path.stat().st_size
		print(f"{name:<12}{size:>8} bytes  ({size / bmp_size:.2f}x BMP)")

	Image.fromarray(from_bin).show(title="Recovered Tile")

if __name__ == "__main__":
	main()


# for i, t in enumerate(tiles):
# 	mean =np.int32(np.mean(np.array(t), axis=(0, 1)))
# 	mae = find_mean_absolute_error(mean, np.array(t))
# 	print(f"({i}) Tile size (W, H): {get_size(t)}, median color: {mean}, MAE: {mae}")


# print(f"Image size (W, H): {get_size(img)}")
# print(
# 	f"Created {len(nodes)} display nodes for {len(tiles)} tiles "
# 	f"(tiled_size (W, H)={tiled_size})"
# )

# show_each_section(padded_arr, nodes[-64:], cols=12, limit=64)
# example = DisplayNode.get_node(
# 	nodes, row=0, col=0, image_size=tiled_size, section_size=SECTION_SIZE
# )
# show_block_at_idx(padded_arr, example.pixel_idx, example.size, show_full_context=True)