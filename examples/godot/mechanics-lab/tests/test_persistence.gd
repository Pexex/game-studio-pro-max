extends SceneTree
const Store = preload("res://components/save_store.gd")
const Model = preload("res://demo/persistence_model.gd")
var failures: int = 0
var checks: int = 0

func check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures += 1
		push_error(description)

func _write(path: String, value: String) -> bool:
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(value)
	file.close()
	return true

func _initialize() -> void:
	var directory: String = "user://gspm_test_%d_%d" % [OS.get_process_id(), Time.get_ticks_usec()]
	var absolute: String = ProjectSettings.globalize_path(directory)
	var s = Store.new(directory)
	var accept := func(data: Dictionary) -> bool: return data.has("count")
	var migrate := func(data: Dictionary) -> Dictionary:
		data["count"] = int(data["count"]) + 1
		return data
	var reject := func(_data: Dictionary) -> bool: return false
	var bad_migration := func(_data: Dictionary) -> Variant: return null
	check(s.load_slot("slot", 1, {}, accept)["status"] == "missing", "missing slot")
	check(s.save_slot("../escape", 1, {"count": 1}) == "invalid", "traversal rejected")
	check(s.save_slot("UPPER", 1, {"count": 1}) == "invalid", "slot alphabet")
	check(Store.new("res://bad").save_slot("slot", 1, {"count": 1}) == "invalid", "directory scope")
	check(s.save_slot("slot", 0, {"count": 1}) == "invalid", "invalid version")
	check(s.save_slot("slot", 1, {"count": Vector2.ZERO}) == "invalid", "non JSON value")
	check(s.save_slot("slot", 1, {"count": INF}) == "invalid", "nonfinite number")
	check(s.save_slot("slot", 1, {"count": 9007199254740992}) == "invalid", "unsafe integer")
	check(s.save_slot("slot", 1, {"count": "a".repeat(8193)}) == "invalid", "string limit")
	var large: Dictionary = {}
	for i in range(40):
		large[str(i)] = "a".repeat(8192)
	check(s.save_slot("slot", 1, large) == "too-large", "file size limit")
	check(s.save_slot("slot", 1, {"count": 1, "text": "Olá", "flag": true}) == "ok", "first save")
	var loaded: Dictionary = s.load_slot("slot", 1, {}, accept)
	check(loaded["status"] == "ok" and loaded["source"] == "primary" and loaded["state"]["count"] == 1 and loaded["state"]["text"] == "Olá" and loaded["state"]["flag"] == true, "round trip")
	check(s.load_slot("slot", 1, {}, reject)["status"] == "state-invalid", "schema validator")
	check(s.load_slot("slot", 2, {}, accept)["status"] == "migration-missing", "missing migration")
	check(s.load_slot("slot", 2, {1: bad_migration}, accept)["status"] == "migration-invalid", "invalid migration")
	loaded = s.load_slot("slot", 2, {1: migrate}, accept)
	check(loaded["status"] == "ok" and loaded["state"]["count"] == 2 and loaded["original_version"] == 1 and loaded["version"] == 2, "migration")
	check(s.load_slot("slot", 1, {}, accept)["state"]["count"] == 1, "migration not persisted")
	check(s.save_slot("slot", 2, {"count": 2}) == "ok", "second save rotates backup")
	check(s.load_slot("slot", 1, {}, accept)["status"] == "future-version", "future primary not downgraded")
	check(s.save_slot("slot", 1, {"count": 0}) == "future-version", "future save protected")
	var path: String = absolute.path_join("slot.json")
	check(_write(path, "{broken"), "corrupt primary fixture")
	loaded = s.load_slot("slot", 2, {1: migrate}, accept)
	check(loaded["status"] == "ok" and loaded["source"] == "backup" and loaded["state"]["count"] == 2, "backup recovery and migration")
	check(s.save_slot("slot", 2, {"count": 3}) == "ok", "save after recovery")
	check(_write(path, JSON.stringify({"payload": "{}", "sha256": "wrong"})), "checksum mismatch fixture")
	check(s.load_slot("slot", 1, {}, accept)["source"] == "backup", "checksum recovery preserves previous backup")
	check(_write(path + ".bak", "broken"), "corrupt backup fixture")
	check(s.load_slot("slot", 2, {}, accept)["status"] == "corrupt", "both copies corrupt")
	check(s.save_slot("slot", 2, {"count": 4}) == "corrupt", "no destructive overwrite")
	check(s.save_slot("future", 3, {"count": 1}) == "ok" and s.save_slot("future", 3, {"count": 2}) == "ok", "future backup fixture")
	check(_write(absolute.path_join("future.json"), "broken"), "future primary corrupt")
	check(s.load_slot("future", 2, {}, accept)["status"] == "future-version" and s.save_slot("future", 2, {"count": 0}) == "future-version", "future backup protected")
	var future_payload: String = JSON.stringify({"version": 1001, "state": {"count": 1}})
	check(_write(absolute.path_join("newer.json"), JSON.stringify({"payload": future_payload, "sha256": future_payload.sha256_text()})), "higher version fixture")
	check(s.load_slot("newer", 2, {}, accept)["status"] == "future-version" and s.save_slot("newer", 2, {"count": 2}) == "future-version", "version beyond writer limit protected")
	check(s.save_slot("interrupted", 1, {"count": 1}) == "ok" and s.save_slot("interrupted", 1, {"count": 2}) == "ok", "interrupted rotation fixture")
	var interrupted: String = absolute.path_join("interrupted.json")
	check(DirAccess.rename_absolute(interrupted, interrupted + ".tmp") == OK, "simulate interrupted rename")
	loaded = s.load_slot("interrupted", 1, {}, accept)
	check(loaded["status"] == "ok" and loaded["source"] == "backup" and loaded["state"]["count"] == 1, "ignore uncommitted temporary file")
	check(s.save_slot("interrupted", 1, {"count": 3}) == "ok" and s.load_slot("interrupted", 1, {}, accept)["state"]["count"] == 3, "resume after interrupted rotation")
	var model = Model.new(directory)
	check(model.visit() and model.visit(), "narrative progress")
	check(model.save("story") == "ok", "integrated save")
	model.reset_memory()
	check(model.quest.progress == 0 and model.inventory.used() == 0, "reset only memory")
	loaded = model.load_saved("story")
	check(loaded["status"] == "ok" and model.quest.progress == 2 and model.inventory.quantity("token") == 2 and model.story.relationship("neighbor") == 20 and model.story.flag("promised"), "integrated restore")
	check(model.visit() and model.snapshot()["chapter_id"] == "festival" and not model.visit(), "continue after restore")
	check(s.save_slot("legacy", 1, {"chapter": "garden", "visits": 1, "relationship": 10, "items": {"token": 1}}) == "ok", "legacy fixture")
	loaded = model.load_saved("legacy")
	check(loaded["status"] == "ok" and loaded["original_version"] == 1 and model.quest.progress == 1 and model.story.flag("promised"), "integrated migration")
	check(not model.restore({"visits": 3}) and model.quest.progress == 1, "invalid restore atomic")
	var dir := DirAccess.open(absolute)
	if dir != null:
		for name in dir.get_files():
			DirAccess.remove_absolute(absolute.path_join(name))
		DirAccess.remove_absolute(absolute)
	print("Persistence: %d checks, %d failures" % [checks, failures])
	quit(0 if failures == 0 else 1)
