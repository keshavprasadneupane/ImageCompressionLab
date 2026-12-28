from quad_tree.node import Node, Point, Rectangle
from quad_tree.quad_tree import QuadTree


boundary = Rectangle(Point(0, 0), Point(100, 100))

tree = QuadTree[str](boundary)

tree.insert(Node(Point(10, 20), "Player"))
tree.insert(Node(Point(50, 60), "Enemy"))
tree.insert(Node(Point(80, 90), "NPC"))
tree.insert(Node(Point(70, 20), "NPC"))
tree.insert(Node(Point(30, 50), "NPC"))


tree.show_tree()
