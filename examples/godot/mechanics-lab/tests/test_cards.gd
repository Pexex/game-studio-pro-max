extends SceneTree
const Rules = preload("res://components/deck_rules.gd")
const Zones = preload("res://components/card_zones.gd")
const Costs = preload("res://components/card_costs.gd")
const Effects = preload("res://components/card_effects.gd")
const Battle = preload("res://demo/card_battle.gd")
var failures: int = 0
var checks: int = 0

func check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures += 1
		push_error(description)

func _initialize() -> void:
	var rules = Rules.new()
	var defs: Dictionary = {"a": {}, "b": {}}
	check(rules.build({"a": 2, "b": 2}, defs).size() == 4, "unique copies")
	check(rules.build({"a": 2, "b": 2}, defs) == rules.build({"b": 2, "a": 2}, defs), "stable instance mapping")
	check(rules.build({"a": 5}, defs).is_empty(), "copy limit")
	check(rules.build({"a": 3}, defs).is_empty(), "minimum deck")
	check(rules.build({"c": 4}, defs).is_empty(), "unknown definition")
	check(rules.build({"a": 4.0}, defs).is_empty(), "integer counts")
	var z = Zones.new()
	var other = Zones.new()
	check(z.configure(["a", "b", "c"], 42, 2) and other.configure(["a", "b", "c"], 42, 2), "configure")
	check(z.snapshot() == other.snapshot(), "seed reproducibility")
	check(not z.configure(["a", "a"], 42), "reject duplicate instance")
	var first: String = z.draw_one()
	var second: String = z.draw_one()
	check(first != "" and second != "" and first != second, "distinct draws")
	check(z.draw_one() == "", "hand capacity")
	check(z.discard_card(first) and not z.discard_card(first), "discard once")
	check(z.draw_one() != "", "draw remaining")
	z.discard_hand()
	check(z.snapshot()["discard"].size() == 3, "all instances conserved")
	check(z.draw_one() != "" and z.snapshot()["draw"].size() == 2, "recycle discard")
	var snap: Dictionary = z.snapshot()
	snap["hand"].clear()
	check(z.snapshot()["hand"].size() == 1, "snapshot isolation")
	var c = Costs.new(3)
	check(not c.pay(0), "not started")
	check(c.begin_turn(0) and c.pay(2) and c.remaining() == 1, "cost")
	check(not c.pay(2) and c.remaining() == 1, "insufficient atomic")
	check(not c.begin_turn(0) and c.remaining() == 1, "no double refill")
	check(c.pay(0) and not c.pay(-1), "free and invalid cost")
	check(c.begin_turn(1) and c.remaining() == 3, "next turn")
	var e = Effects.new()
	check(not e.enqueue_batch([{"kind": "heal_player", "amount": 2}, {"kind": "unknown", "amount": 1}]) and e.pending_count() == 0, "batch atomic")
	check(e.enqueue_batch([{"kind": "heal_player", "amount": 5}, {"kind": "damage_enemy", "amount": 6}, {"kind": "heal_player", "amount": 2}]), "queue")
	check(e.resolve(0, 20, 6).is_empty() and e.pending_count() == 3, "invalid state preserves queue")
	var result: Dictionary = e.resolve(18, 20, 6)
	check(result["player_hp"] == 20 and result["enemy_hp"] == 0 and result["applied"] == 2 and result["skipped"] == 1, "ordered resolution stops on defeat")
	check(e.pending_count() == 0, "queue drained")
	var b = Battle.new()
	check(b.setup({"strike": 4}, 42) and b.hand().size() == 3 and b.energy() == 3, "battle setup")
	var id: String = b.hand()[0]["id"]
	var rev: int = b.revision
	check(not b.play("missing", rev) and b.energy() == 3, "illegal card")
	check(b.play(id, rev) and b.enemy_hp == 12 and b.energy() == 2, "integrated play")
	check(not b.play(id, rev) and not b.end_turn(rev), "stale revision")
	check(b.play(b.hand()[0]["id"], b.revision), "second strike")
	check(b.play(b.hand()[0]["id"], b.revision) and b.finished() and b.enemy_hp == 0, "victory")
	check(not b.end_turn(b.revision), "terminal victory")
	check(b.setup({"mend": 4}, 42), "restart")
	check(not b.play(id, rev), "prior encounter revision rejected")
	check(b.end_turn(b.revision) and b.player_hp == 17 and b.turn == 1 and b.energy() == 3 and b.hand().size() == 3, "enemy turn and refill")
	for i in range(6):
		b.end_turn(b.revision)
	check(b.finished() and b.player_hp == 0 and not b.end_turn(b.revision), "terminal defeat")
	print("Card Lab: %d checks, %d failures" % [checks, failures])
	quit(0 if failures == 0 else 1)
