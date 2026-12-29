from typing import TypeVar


T = TypeVar('T')

class Point:
	def __init__(self, x: float, y: float):
		self.x: float = x
		self.y: float = y
	def __repr__(self):
		return f"Point({self.x}, {self.y})"


class Node[T]:
	def __init__(self, point: Point, data: T):
		self.point: Point = point
		self.data: T = data

	def __repr__(self):
		return f"Node({self.point}, {self.data})"


class Rectangle:
	def __init__(self, min_point: Point, max_point: Point):
		self.min: Point = min_point
		self.max: Point = max_point


	@property
	def size(self) -> Point:
		return Point(self.max.x - self.min.x, self.max.y - self.min.y)

	def __repr__(self):
		return f"BoundingBox({self.min}, {self.max})"

	def contains(self, point: Point) -> bool:
		return (self.min.x <= point.x <= self.max.x and
				self.min.y <= point.y <= self.max.y)
	
	def intersects(self, other: 'Rectangle') -> bool:
		return not (self.max.x < other.min.x or
					self.min.x > other.max.x or
					self.max.y < other.min.y or
					self.min.y > other.max.y)

