extends SceneTree
const Story = preload("res://components/story_state.gd")
const Quest = preload("res://components/quest_state.gd")
const Dialogue = preload("res://components/dialogue.gd")
const Example = preload("res://demo/story_example.gd")
var failures: int = 0
var checks: int = 0

func check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures += 1
		push_error(description)

func _initialize() -> void:
	var s = Story.new()
	check(not s.flag("missing") and s.relationship("missing") == 0, "defaults")
	check(s.apply({"help": true}, {"npc": 90}), "valid effect")
	check(s.apply({}, {"npc": 20}) and s.relationship("npc") == 100, "upper clamp")
	check(not s.apply({"bad": true}, {"npc": 101}) and not s.flag("bad"), "invalid effect atomic")
	check(s.apply({}, {"npc": -100}) and s.apply({}, {"npc": -100}) and s.relationship("npc") == -100, "lower clamp")
	var q = Quest.new(3)
	check(not q.advance(1, 0), "inactive quest")
	check(q.start() and not q.start(), "start once")
	check(q.advance(1, 1) and q.progress == 1, "progress")
	check(not q.advance(1, 1), "duplicate event")
	check(q.advance(9, 2) and q.progress == 3 and q.status == Quest.Status.COMPLETED, "completion")
	check(not q.fail() and not q.advance(1, 3), "terminal completion")
	var failed = Quest.new()
	check(failed.start() and failed.fail() and not failed.start(), "terminal failure")
	var d = Dialogue.new()
	var story = Story.new()
	var nodes: Dictionary = Example.new().nodes()
	check(d.configure(nodes, "arrival", story), "configure")
	check(d.choices().size() == 2, "initial choices")
	check(not d.choose("arrival", "missing"), "unknown choice")
	check(d.choose("arrival", "help") and story.flag("promised"), "choice effects")
	check(story.relationship("neighbor") == 10, "relationship effect")
	check(not d.choose("arrival", "help"), "stale node")
	check(d.choose("accepted", "confirm") and d.choices().is_empty(), "terminal node")
	check(d.configure(nodes, "accepted", Story.new()) and d.choices().is_empty(), "condition hides choice")
	nodes["arrival"]["choices"][0]["next"] = "missing"
	check(not d.configure(nodes, "arrival", story) and d.current_id() == "accepted", "invalid graph preserves prior state")
	check(d.configure(Example.new().nodes(), "arrival", Story.new()), "restart")
	check(d.choose("arrival", "leave") and d.current_id() == "declined", "alternative ending")
	print("Narrative: %d checks, %d failures" % [checks, failures])
	quit(0 if failures == 0 else 1)
