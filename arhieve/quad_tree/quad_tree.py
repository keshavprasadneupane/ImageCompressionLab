from typing import Generic
from .node import (
	Node,
	Point,
	Rectangle,
	T,  # Reuse the TypeVar defined in node.py to keep both classes consistent.
)
class QuadTree(Generic[T]):
	def __init__(
		self,
		boundary: Rectangle,
		capacity: int = 4,
		max_depth: int = 10,
		depth: int = 0
	):
		self.boundary: Rectangle = boundary
		self.capacity: int = capacity
		self.max_depth: int = max_depth
		self.depth: int = depth

		self.nodes: list[Node[T]] = []
		self.divided: bool = False

	def subdivide(self):
		x, y = self.boundary.min.x, self.boundary.min.y
		size = self.boundary.size

		hw, hh = size.x / 2, size.y / 2

		self.nw = QuadTree[T](
			Rectangle(self.boundary.min, Point(x + hw, y + hh)),
			self.capacity, self.max_depth, self.depth + 1
		)

		self.ne = QuadTree[T](
			Rectangle(Point(x + hw, y), Point(x + hw + hw, y + hh)),
			self.capacity, self.max_depth, self.depth + 1
		)

		self.sw = QuadTree[T](
			Rectangle(Point(x, y - hh), Point(x + hw, y)),
			self.capacity, self.max_depth, self.depth + 1
		)

		self.se = QuadTree[T](
			Rectangle(Point(x + hw, y - hh), self.boundary.max),
			self.capacity, self.max_depth, self.depth + 1
		)

		self.divided = True

	def insert(self, node: Node[T]) -> bool:
		if not self.boundary.contains(node.point):
			return False

		if (
			len(self.nodes) < self.capacity
			or self.depth >= self.max_depth
		) and not self.divided:
			self.nodes.append(node)
			return True

		if not self.divided:
			self.subdivide()

			# Move existing nodes into children
			for existing in self.nodes:
				self._insert_into_children(existing)

			self.nodes.clear()

		return self._insert_into_children(node)

	def _insert_into_children(self, node: Node[T]) -> bool:
		return (
			self.nw.insert(node)
			or self.ne.insert(node)
			or self.sw.insert(node)
			or self.se.insert(node)
		)

	def query(
		self,
		range_rect: Rectangle,
		found: list[Node[T]] | None = None
	) -> list[Node[T]]:
		if found is None:
			found = []

		if not self.boundary.intersects(range_rect):
			return found

		for node in self.nodes:
			if range_rect.contains(node.point):
				found.append(node)

		if self.divided:
			self.nw.query(range_rect, found)
			self.ne.query(range_rect, found)
			self.sw.query(range_rect, found)
			self.se.query(range_rect, found)

		return found



	def show_tree(self):
		def _display(tree: 'QuadTree[T]', prefix="", label="Root", is_last=True):
			connector = "" if label == "Root" else (
				"└── " if is_last else "├── "
			)

			print(
				f"{prefix}{connector}{label} "
				f"[Depth: {tree.depth}, Nodes: {len(tree.nodes)}]"
			)

			child_prefix = prefix + (
				"    " if is_last or label == "Root" else "│   "
			)

			for node in tree.nodes:
				print(f"{child_prefix}└── {node}")

			if tree.divided:
				children = [
					("NW", tree.nw),
					("NE", tree.ne),
					("SW", tree.sw),
					("SE", tree.se),
				]

				for i, (name, child) in enumerate(children):
					_display(
						child,
						child_prefix,
						name,
						i == len(children) - 1
					)

		_display(self)






# Example usage (uncomment to test) 

# from quad_tree.node import Node, Point, Rectangle
# from quad_tree.quad_tree import QuadTree


# boundary = Rectangle(Point(0, 0), Point(100, 100))

# tree = QuadTree[str](boundary)

# tree.insert(Node(Point(10, 20), "Player"))
# tree.insert(Node(Point(50, 60), "Enemy"))
# tree.insert(Node(Point(80, 90), "NPC"))
# tree.insert(Node(Point(70, 20), "NPC"))
# tree.insert(Node(Point(30, 50), "NPC"))


# tree.show_tree()
