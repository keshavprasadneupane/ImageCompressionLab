from PIL import Image

from utility.graph import DisplayNode, show_block_at_idx, show_each_section
from utility.image_utility import get_size, tile_image

IMG_NUM = 14
IMG_PATH = f"data/raw/kodim{IMG_NUM:02d}.png"

SECTION_SIZE: tuple[int, int] = (48, 48)  # (width, height)

img = Image.open(IMG_PATH).convert("RGB")

tiles, tiled_size, padded_arr = tile_image(img, SECTION_SIZE, add_padding=True)
nodes = DisplayNode.create_display_nodes(tiles, tiled_size, SECTION_SIZE)

print(f"Image size (W, H): {get_size(img)}")
print(
	f"Created {len(nodes)} display nodes for {len(tiles)} tiles "
	f"(tiled_size (W, H)={tiled_size})"
)

show_each_section(padded_arr, nodes[-64:], cols=12, limit=64)
example = DisplayNode.get_node(
	nodes, row=0, col=0, image_size=tiled_size, section_size=SECTION_SIZE
)
show_block_at_idx(padded_arr, example.pixel_idx, example.size, show_full_context=True)