# Bottom-Up Hierarchical Image Partitioning

## 1. Core Idea

Develop an image partitioning and compression structure using a **bottom-up hierarchical region-merging approach** rather than traditional top-down subdivision methods such as Quadtrees.

The goal is to partition an image into regions based on their statistical properties and progressively merge similar neighboring regions to construct a general tree.

The tree does not need to follow any fixed branching factor or rectangular structure.

## 2. Initial Partitioning

Start by dividing the image into a regular \(K \times M \times N\) grid of small chunks.

- Each initial chunk becomes a leaf node.
- Leaf regions must be rectangular.
- The initial chunk dimensions can be configured.
- Each leaf stores its location and size information.

### Leaf Storage

Use two `uint16` values:

| Attribute | Description |
|---|---|
| Start index | Starting position in the pixel storage |
| Width | Width of the rectangular region |

The region's height can be derived from its pixel count and width.

The initial grid provides the spatial organization for all leaf nodes.

## 3. Bottom-Up Merging

After creating the initial leaf nodes, construct a Region Adjacency Graph (RAG).

Each graph node represents an image region, while edges represent neighboring regions.

The merging process:

1. Calculate statistical properties of each leaf.
2. Identify neighboring regions.
3. Calculate similarity between neighboring regions.
4. Select regions satisfying the merging threshold.
5. Merge the selected regions into a new ancestor node.
6. Update the adjacency graph.
7. Repeat until the merging condition is no longer satisfied.

Unlike the initial leaves, ancestor nodes do not need to represent rectangular regions.

## 4. Statistical Properties

Use statistical properties to describe region complexity and similarity.

### Region Complexity

- Variance: Measures pixel-value variation.
- Shannon entropy: Measures the randomness of pixel-value distribution.
- Standard deviation: Measures the spread of pixel values.

### Region Similarity

- Mean difference: Difference between average pixel values.
- Variance difference: Difference in regional variation.
- Entropy difference: Difference in information distribution.
- Histogram distance: Difference between pixel-value distributions.

A weighted similarity metric can combine these properties:

\[
D(A,B) =
w_1D_{\text{mean}}+
w_2D_{\text{variance}}+
w_3D_{\text{entropy}}
\]

Regions can be merged when their similarity distance satisfies a predefined threshold.

## 5. Region Adjacency Graph (RAG)

Use the existing NetworkX RAG implementation as the foundation for region merging.

### Node attributes

- Area
- Centroid
- Mean color
- Variance
- Entropy

### Edge attributes

- Boundary length
- Color distance
- Additional similarity measurements

The graph will maintain adjacency information between currently active regions.

When two regions merge, their new ancestor becomes a graph node, and its adjacency relationships are updated.

## 6. Tree Structure

Maintain the hierarchy by preserving the original nodes during merging.

Every merge creates a new ancestor node referencing its children.

For example:

```text
             Root
            /    \
        Node A  Node B
        /  \     /  \
       L0  L1   L2  L3
```

- Leaf nodes represent initial rectangular chunks.
- Internal nodes represent merged regions.
- The root represents the final hierarchy.
- Nodes can have different numbers of children.

There is no requirement for a binary tree or quadtree structure.

## 7. Storage Representation

Use different storage representations for leaves and ancestors.

### Leaf nodes

Use spatial metadata:

```python
start_index: uint16
width: uint16
```

The initial grid provides the information needed to interpret the leaf regions.

### Ancestor nodes

Use an array-based indexing approach.

Store references to child nodes rather than duplicating pixel locations or rectangular dimensions.

A separate contiguous array can hold child IDs, with each ancestor storing the starting position and number of children.

This allows compact storage and efficient tree traversal.

## 8. Implementation Strategy

### Development stages

1. Implement configurable initial image partitioning.
2. Calculate statistical properties for every leaf.
3. Construct the initial RAG.
4. Implement region similarity calculations.
5. Implement iterative region merging.
6. Preserve merge history to construct the tree.
7. Implement array-based tree storage.
8. Evaluate partition quality and compression efficiency.

Use NetworkX initially for experimenting with the merging algorithm. Consider NumPy-based graph and tree storage once the algorithm is established.

## 9. Main Design Goals

- Adaptive image partitioning based on regional complexity.
- Bottom-up hierarchical construction.
- Flexible region shapes and tree branching.
- Statistical similarity-based merging.
- Compact metadata representation.
- Efficient access to pixel data through array indexing.
- Potential use as the structural foundation of an image compression algorithm.

**Core concept:** Start with small rectangular image chunks, identify similar neighboring regions, and progressively merge them into larger hierarchical regions while preserving the merge history in a general tree.