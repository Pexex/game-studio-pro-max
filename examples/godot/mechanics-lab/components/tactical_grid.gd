extends RefCounted
## Bounded rectangular grid, cardinal movement and uniform step cost.
const DIRECTIONS = [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP]
var _size := Vector2i.ZERO
var _walls: Dictionary = {}

func configure(size: Vector2i, walls: Array) -> bool:
	if size.x < 1 or size.y < 1 or size.x > 32 or size.y > 32 or walls.size() > size.x * size.y:
		return false
	var next: Dictionary = {}
	for cell in walls:
		if typeof(cell) != TYPE_VECTOR2I or cell.x < 0 or cell.y < 0 or cell.x >= size.x or cell.y >= size.y or next.has(cell):
			return false
		next[cell] = true
	_size = size
	_walls = next
	return true

func contains(cell: Vector2i) -> bool:
	return cell.x >= 0 and cell.y >= 0 and cell.x < _size.x and cell.y < _size.y

func open(cell: Vector2i) -> bool:
	return contains(cell) and not _walls.has(cell)

func path(start: Vector2i, goal: Vector2i, occupied: Array = []) -> Array[Vector2i]:
	var empty: Array[Vector2i] = []
	if not open(start) or not open(goal) or occupied.size() > _size.x * _size.y:
		return empty
	var blocked: Dictionary = {}
	for cell in occupied:
		if typeof(cell) != TYPE_VECTOR2I or not open(cell) or cell == start:
			return empty
		blocked[cell] = true
	if blocked.has(goal):
		return empty
	var queue: Array[Vector2i] = [start]
	var parent: Dictionary = {start: start}
	var cursor: int = 0
	while cursor < queue.size():
		var current: Vector2i = queue[cursor]
		cursor += 1
		if current == goal:
			var route: Array[Vector2i] = [goal]
			while route.back() != start:
				route.append(parent[route.back()])
			route.reverse()
			return route
		for direction in DIRECTIONS:
			var next: Vector2i = current + direction
			if open(next) and not blocked.has(next) and not parent.has(next):
				parent[next] = current
				queue.append(next)
	return empty
