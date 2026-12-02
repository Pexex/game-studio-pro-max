extends RefCounted
## Conservative supercover line of sight between cell centers.
## A corner crossing is blocked if either adjacent cell is a wall.
const Grid = preload("res://components/tactical_grid.gd")

func visible(grid: Grid, start: Vector2i, goal: Vector2i) -> bool:
	if grid == null or not grid.open(start) or not grid.open(goal):
		return false
	var dx: int = absi(goal.x - start.x)
	var dy: int = absi(goal.y - start.y)
	var sx: int = signi(goal.x - start.x)
	var sy: int = signi(goal.y - start.y)
	var ix: int = 0
	var iy: int = 0
	var cell: Vector2i = start
	while ix < dx or iy < dy:
		var decision: int = (1 + 2 * ix) * dy - (1 + 2 * iy) * dx
		if decision == 0:
			if not grid.open(cell + Vector2i(sx, 0)) or not grid.open(cell + Vector2i(0, sy)):
				return false
			cell += Vector2i(sx, sy)
			ix += 1
			iy += 1
		elif decision < 0:
			cell.x += sx
			ix += 1
		else:
			cell.y += sy
			iy += 1
		if not grid.open(cell):
			return false
	return true
