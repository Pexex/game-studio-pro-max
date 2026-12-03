extends RefCounted
## One ordered local quest lifecycle. Terminal states cannot reopen.
enum Status { AVAILABLE, ACTIVE, COMPLETED, FAILED }
var status: Status = Status.AVAILABLE
var goal: int
var progress: int = 0
var _last_event: int = -1

func _init(required: int = 1) -> void:
	goal = clampi(required, 1, 1000000)

func start() -> bool:
	if status != Status.AVAILABLE:
		return false
	status = Status.ACTIVE
	return true

func advance(amount: int, event_id: int) -> bool:
	if status != Status.ACTIVE or amount <= 0 or event_id < 0 or event_id <= _last_event:
		return false
	_last_event = event_id
	progress += mini(amount, goal - progress)
	if progress == goal:
		status = Status.COMPLETED
	return true

func fail() -> bool:
	if status != Status.ACTIVE:
		return false
	status = Status.FAILED
	return true
