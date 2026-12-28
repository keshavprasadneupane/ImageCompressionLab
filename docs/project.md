# Quadtree Image Compression — Project Notes

## 1. Project Overview

The goal of this project is to experiment with a custom image compression algorithm using **Quadtree Decomposition and Delta Encoding**.

The idea is to divide an image into smaller regions based on how much visual information each region contains. Rather than treating every pixel independently, the algorithm recursively divides the image into four smaller blocks whenever a region contains too much variation.

Once a region is sufficiently uniform, it becomes a leaf node in the quadtree.

For the initial implementation, each leaf will store a representative RGB color. Instead of storing every color independently, we will experiment with storing the difference (delta) between consecutive leaf colors.

This is an experimental project for learning about image compression, spatial decomposition, and data encoding. It is not intended to outperform established formats such as WebP or AVIF.

---

## 2. Core Concepts

### 2.1 Quadtree Decomposition

A quadtree is a tree structure in which every internal node has exactly four children.

For image compression, the image is treated as the root node.

The algorithm works as follows:

1. Start with the entire image as one block.
2. Calculate the variation of pixel colors within that block.
3. If the variation is below a specified threshold, stop subdividing.
4. Otherwise, divide the block into four equally sized regions.
5. Repeat the same process recursively for each region.

This produces an adaptive tree structure.

- Uniform regions produce larger leaf blocks.
- Detailed regions produce smaller leaf blocks.
- Highly detailed regions may eventually reach the minimum allowed block size.

The advantage is that different parts of an image receive different levels of detail.

### 2.2 Variance and Subdivision

Variance determines how much pixel values differ within a block.

For RGB images, calculate the variance of each color channel and take their average:

`Variance = (Var(R) + Var(G) + Var(B)) / 3`

Use this value to decide whether a block should be subdivided.

- Low variance: The block contains relatively uniform colors.
- High variance: The block contains more color variation.

A configurable threshold controls the subdivision.

A higher threshold generally produces fewer subdivisions and greater visual loss.

A lower threshold generally produces more subdivisions and greater visual detail.

### 2.3 Leaf Representation

When a block satisfies the subdivision condition, it becomes a leaf node.

For the initial implementation, represent the entire leaf block using its average RGB color.

For example:

Original block:

- Pixel 1: (100, 120, 140)
- Pixel 2: (102, 122, 142)
- Pixel 3: (104, 124, 144)
- Pixel 4: (102, 120, 140)

Representative color:

`(102, 121, 141)`

During reconstruction, every pixel in that leaf block receives the representative color.

This introduces some visual loss, but greatly simplifies the initial compression algorithm.

---

## 3. Delta Encoding

Once the quadtree is constructed, the next step is storing its leaf colors efficiently.

Instead of storing every leaf's complete RGB value independently, use delta encoding.

Delta encoding stores the difference between a value and a reference value.

### Example

Suppose three consecutive leaf blocks have these representative colors:

| Leaf | RGB Color |
|---|---|
| A | (100, 120, 140) |
| B | (105, 125, 145) |
| C | (110, 130, 150) |

Instead of storing all three colors:

| Leaf | Stored Delta |
|---|---|
| A | (100, 120, 140) |
| B | (+5, +5, +5) |
| C | (+5, +5, +5) |

The first leaf stores its actual color because there is no previous reference.

Every subsequent leaf stores its difference from the previous leaf.

### Important: Reference Ordering

Delta encoding requires a consistent ordering of leaf nodes.

Use a depth-first traversal in a fixed quadrant order:

1. Top-left
2. Top-right
3. Bottom-left
4. Bottom-right

The encoder and decoder must follow exactly the same ordering.

The decoder reconstructs each color by adding the stored delta to the previous reconstructed color.

**Note:** Delta encoding alone does not guarantee smaller files. Its benefit depends on how similar consecutive leaf colors are and whether the deltas can be represented efficiently.

---

## 4. Proposed Compression Pipeline

The initial algorithm will have the following stages:

1. **Image Loading:** Read an image and convert it into an RGB pixel matrix.
2. **Quadtree Construction:** Recursively subdivide the image based on color variance.
3. **Leaf Generation:** Represent each leaf using its average RGB color.
4. **Tree Traversal:** Visit leaf nodes in a consistent depth-first order.
5. **Delta Calculation:** Calculate the difference between consecutive leaf colors.
6. **Serialization:** Store the tree structure and leaf delta values in a custom binary format.

### Algorithm Overview

```text
INPUT IMAGE
    |
    v
CREATE ROOT NODE
    |
    v
CALCULATE COLOR VARIANCE
    |
    +---- Variance <= Threshold
    |          |
    |          v
    |      CREATE LEAF
    |      STORE AVERAGE RGB
    |
    +---- Variance > Threshold
               |
               v
         DIVIDE INTO 4
               |
               v
        RECURSIVELY PROCESS
          EACH QUADRANT
               |
               v
         COMPLETE QUADTREE
               |
               v
        TRAVERSE LEAF NODES
               |
               v
          DELTA ENCODING
               |
               v
         SERIALIZE TO FILE
```

---

## 5. Proposed File Format

The project will eventually have its own image format, provisionally named `.qtc` (Quadtree Compression).

A simplified structure:

```text
QTC FILE
|
+-- HEADER
|   +-- Image Width
|   +-- Image Height
|   +-- Color Depth
|   +-- Compression Threshold
|
+-- QUADTREE STRUCTURE
|   +-- Internal Node
|   +-- Internal Node
|   +-- Leaf Node
|   +-- Leaf Node
|   +-- ...
|
+-- LEAF DATA
    +-- First RGB Value
    +-- Subsequent RGB Deltas
    +-- ...
```

Each node needs an identifier indicating whether it is:

- An internal node that has four children.
- A leaf node that contains image data.

The decoder reconstructs the tree structure first, then restores the leaf colors using the stored deltas.

This is an initial conceptual format, not a finalized binary specification.

---

## 6. Technology

### Initial Implementation: Python

Use Python for experimenting with the algorithm.

Libraries:

- **Pillow:** Image loading and saving.
- **NumPy:** Pixel matrix operations and variance calculations.

Installation:

```bash
pip install pillow numpy
```

Python is suitable for quickly experimenting with different thresholds, subdivision strategies, and encoding approaches.

C++ can be considered later if performance becomes an interesting challenge.

---

## 7. Development Roadmap

### Phase 1 — Quadtree Construction

- Load an RGB image.
- Implement recursive subdivision.
- Calculate block variance.
- Add a configurable threshold.
- Add a minimum block size and maximum depth.
- Visualize the resulting subdivisions.

### Phase 2 — Image Reconstruction

- Traverse the quadtree.
- Reconstruct each leaf using its average RGB color.
- Generate a reconstructed image.
- Compare the original and reconstructed images.

### Phase 3 — Delta Encoding

- Extract leaf colors in a consistent traversal order.
- Store the first leaf's RGB value.
- Calculate subsequent RGB deltas.
- Implement delta decoding.
- Verify that decoding restores the original representative leaf colors exactly.

### Phase 4 — Binary Serialization

- Design a compact node representation.
- Encode internal and leaf nodes.
- Store leaf color deltas.
- Implement a binary encoder and decoder.
- Create and read `.qtc` files.

### Phase 5 — Experimentation

Compare different configurations:

- Different variance thresholds.
- Different minimum block sizes.
- Different maximum tree depths.
- Average versus median leaf colors.
- Raw RGB versus delta encoding.

Measure:

- Compressed file size.
- Compression ratio.
- Reconstruction quality.
- Encoding time.
- Decoding time.
- Number of tree nodes and leaves.

---

## 8. Future Ideas (Not Part of the Initial Implementation)

These are possible extensions to explore after the basic codec works.

- **Predictive Residual Encoding:** Predict a leaf's color using neighboring leaves and store the prediction error instead.
- **Gradient Representation:** Represent simple gradients mathematically instead of using a single average color.
- **Adaptive Subdivision:** Experiment with different subdivision criteria instead of relying exclusively on variance.
- **Entropy Coding:** Apply Huffman coding or another entropy coder to the serialized data.
- **Different Leaf Encoders:** Use different representations depending on the characteristics of a block.
- **Color Space Experiments:** Try RGB, YCbCr, or other color spaces.

These are optional experiments, not requirements for the initial codec.

---

## 9. Important Design Decisions

Keep these principles in mind when resuming development:

1. Build the quadtree before worrying about compression efficiency.
2. Make sure image reconstruction works before implementing delta encoding.
3. Keep the initial leaf representation simple: average RGB.
4. Use a deterministic traversal order for delta encoding and decoding.
5. Keep the tree structure separate from the leaf color data.
6. Measure actual serialized file sizes rather than assuming delta encoding saves space.
7. Do not optimize prematurely.

**The initial objective is simple: build an image codec that recursively subdivides images using a quadtree, represents uniform regions using average colors, and experiments with delta encoding to store those colors.**

The interesting part is discovering how the subdivision strategy and encoding choices affect file size and reconstruction quality.
