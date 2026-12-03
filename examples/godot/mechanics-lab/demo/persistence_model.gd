extends RefCounted
const Store = preload("res://components/save_store.gd")
const Story = preload("res://components/story_state.gd")
const Quest = preload("res://components/quest_state.gd")
const Inventory = preload("res://components/inventory.gd")
const VERSION: int = 2
var story = Story.new()
var quest = Quest.new(3)
var inventory = Inventory.new(8)
var store: Store

func _init(directory: String = "user://gspm_persistence_demo") -> void:
	store = Store.new(directory)
	quest.start()

func visit() -> bool:
	if quest.progress >= 3:
		return false
	var event_id: int = quest.progress + 1
	if not inventory.transact({}, {"token": 1}, event_id):
		return false
	story.apply({"promised": true}, {"neighbor": 10})
	return quest.advance(1, event_id)

func snapshot() -> Dictionary:
	return {"chapter_id": "festival" if quest.progress == 3 else "garden", "visits": quest.progress,
		"promised": story.flag("promised"), "relationship": story.relationship("neighbor"), "items": inventory.snapshot()}

func valid_state(data: Dictionary) -> bool:
	if data.size() != 5 or not store.integer_in(data.get("visits"), 0, 3):
		return false
	var visits: int = int(data["visits"])
	if data.get("chapter_id") != ("festival" if visits == 3 else "garden"):
		return false
	if typeof(data.get("promised")) != TYPE_BOOL or data["promised"] != (visits > 0):
		return false
	if not store.integer_in(data.get("relationship"), 0, 30) or int(data["relationship"]) != visits * 10:
		return false
	if typeof(data.get("items")) != TYPE_DICTIONARY:
		return false
	var items: Dictionary = data["items"]
	if visits == 0:
		return items.is_empty()
	return items.size() == 1 and store.integer_in(items.get("token"), visits, visits)

func migrate_v1(data: Dictionary) -> Variant:
	if data.size() != 4 or not data.has("chapter") or not store.integer_in(data.get("visits"), 0, 3):
		return null
	data["chapter_id"] = data["chapter"]
	data.erase("chapter")
	data["promised"] = int(data["visits"]) > 0
	return data

func restore(data: Dictionary) -> bool:
	if not valid_state(data):
		return false
	var next_story = Story.new()
	var next_quest = Quest.new(3)
	var next_inventory = Inventory.new(8)
	var visits: int = int(data["visits"])
	next_quest.start()
	if visits > 0:
		if not next_inventory.transact({}, {"token": visits}, 0) or not next_quest.advance(visits, 0):
			return false
	if not next_story.apply({"promised": data["promised"]}, {"neighbor": int(data["relationship"])}):
		return false
	story = next_story
	quest = next_quest
	inventory = next_inventory
	return true

func save(slot: String = "demo") -> String:
	var data: Dictionary = snapshot()
	return store.save_slot(slot, VERSION, data) if valid_state(data) else "state-invalid"

func load_saved(slot: String = "demo") -> Dictionary:
	var result: Dictionary = store.load_slot(slot, VERSION, {1: migrate_v1}, valid_state)
	if result["status"] == "ok" and not restore(result["state"]):
		return {"status": "state-invalid"}
	return result

func reset_memory() -> void:
	story = Story.new()
	quest = Quest.new(3)
	quest.start()
	inventory = Inventory.new(8)
