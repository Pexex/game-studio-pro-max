extends RefCounted
## Local single-writer JSON checkpoints. SHA256 detects accidental corruption,
## not tampering. No fsync guarantee, locking, encryption or cloud sync.
const MAX_BYTES: int = 262144
const MAX_VERSION: int = 1000
var _directory: String = ""

func _init(directory: String = "user://gspm_checkpoints") -> void:
	if not directory.begins_with("user://"):
		return
	var relative: String = directory.trim_prefix("user://")
	for part in relative.split("/"):
		if not valid_slot(part):
			return
	_directory = ProjectSettings.globalize_path(directory)

func valid_slot(slot: String) -> bool:
	if slot.is_empty() or slot.length() > 64:
		return false
	for i in range(slot.length()):
		var c: int = slot.unicode_at(i)
		if not ((c >= 97 and c <= 122) or (c >= 48 and c <= 57) or c == 45 or c == 95):
			return false
	return true

func integer_in(value: Variant, low: int, high: int) -> bool:
	if typeof(value) == TYPE_INT:
		return value >= low and value <= high
	if typeof(value) == TYPE_FLOAT:
		return is_finite(value) and value >= low and value <= high and floor(value) == value
	return false

func _json_safe(value: Variant, depth: int, budget: Array[int]) -> bool:
	budget[0] -= 1
	if depth > 12 or budget[0] < 0:
		return false
	match typeof(value):
		TYPE_NIL, TYPE_BOOL:
			return true
		TYPE_INT:
			return value >= -9007199254740991 and value <= 9007199254740991
		TYPE_FLOAT:
			return is_finite(value)
		TYPE_STRING:
			return value.length() <= 8192
		TYPE_ARRAY:
			if value.size() > 128:
				return false
			for item in value:
				if not _json_safe(item, depth + 1, budget):
					return false
			return true
		TYPE_DICTIONARY:
			if value.size() > 128:
				return false
			for key in value:
				if typeof(key) != TYPE_STRING or key.length() > 128 or not _json_safe(value[key], depth + 1, budget):
					return false
			return true
	return false

func _safe_state(state: Dictionary) -> bool:
	var budget: Array[int] = [4096]
	return _json_safe(state, 0, budget)

func _read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {"status": "missing"}
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return {"status": "io-error"}
	var length: int = file.get_length()
	if length <= 0 or length > MAX_BYTES:
		file.close()
		return {"status": "corrupt"}
	var bytes: PackedByteArray = file.get_buffer(length)
	file.close()
	if bytes.size() != length:
		return {"status": "io-error"}
	var parser := JSON.new()
	if parser.parse(bytes.get_string_from_utf8()) != OK or typeof(parser.data) != TYPE_DICTIONARY:
		return {"status": "corrupt"}
	var envelope: Dictionary = parser.data
	if typeof(envelope.get("payload")) != TYPE_STRING or typeof(envelope.get("sha256")) != TYPE_STRING:
		return {"status": "corrupt"}
	var payload: String = envelope["payload"]
	if payload.sha256_text() != envelope["sha256"]:
		return {"status": "corrupt"}
	if parser.parse(payload) != OK or typeof(parser.data) != TYPE_DICTIONARY:
		return {"status": "corrupt"}
	var document: Dictionary = parser.data
	if not integer_in(document.get("version"), 1, 9007199254740991) or typeof(document.get("state")) != TYPE_DICTIONARY:
		return {"status": "corrupt"}
	if not _safe_state(document["state"]):
		return {"status": "corrupt"}
	return {"status": "ok", "version": int(document["version"]), "state": document["state"], "digest": envelope["sha256"]}

func _base(slot: String) -> String:
	return _directory.path_join(slot + ".json")

func save_slot(slot: String, version: int, state: Dictionary) -> String:
	if _directory.is_empty() or not valid_slot(slot) or version < 1 or version > MAX_VERSION or not _safe_state(state):
		return "invalid"
	var payload: String = JSON.stringify({"version": version, "state": state}, "", true, true)
	var envelope: String = JSON.stringify({"payload": payload, "sha256": payload.sha256_text()})
	if envelope.to_utf8_buffer().size() > MAX_BYTES:
		return "too-large"
	if DirAccess.make_dir_recursive_absolute(_directory) != OK:
		return "io-error"
	var primary: String = _base(slot)
	var backup: String = primary + ".bak"
	var temporary: String = primary + ".tmp"
	var old: Dictionary = _read(primary)
	var previous: Dictionary = _read(backup)
	for entry in [old, previous]:
		if entry["status"] == "io-error":
			return "io-error"
		if entry["status"] == "ok" and entry["version"] > version:
			return "future-version"
	# Preserve the last recoverable file. Never silently overwrite a slot
	# whose only remaining copies are corrupt.
	if old["status"] != "ok" and previous["status"] != "ok" and (old["status"] == "corrupt" or previous["status"] == "corrupt"):
		return "corrupt"
	var file := FileAccess.open(temporary, FileAccess.WRITE)
	if file == null:
		return "io-error"
	file.store_string(envelope)
	file.flush()
	var write_error: Error = file.get_error()
	file.close()
	var written: Dictionary = _read(temporary)
	if write_error != OK or written["status"] != "ok" or written.get("digest") != payload.sha256_text():
		return "io-error"
	if old["status"] == "ok":
		if FileAccess.file_exists(backup) and DirAccess.remove_absolute(backup) != OK:
			return "io-error"
		if DirAccess.rename_absolute(primary, backup) != OK:
			return "io-error"
	elif old["status"] == "corrupt":
		# A valid backup exists; keep it intact.
		if DirAccess.remove_absolute(primary) != OK:
			return "io-error"
	if DirAccess.rename_absolute(temporary, primary) != OK:
		return "io-error"
	return "ok"

func load_slot(slot: String, current_version: int, migrations: Dictionary, validator: Callable) -> Dictionary:
	if _directory.is_empty() or not valid_slot(slot) or current_version < 1 or current_version > MAX_VERSION or not validator.is_valid():
		return {"status": "invalid"}
	var primary: String = _base(slot)
	var result: Dictionary = _read(primary)
	var source: String = "primary"
	if result["status"] in ["missing", "corrupt"]:
		var previous: Dictionary = _read(primary + ".bak")
		if previous["status"] == "ok":
			result = previous
			source = "backup"
		elif previous["status"] != "missing":
			return {"status": previous["status"]}
	if result["status"] != "ok":
		return {"status": result["status"]}
	var version: int = result["version"]
	if version > current_version:
		return {"status": "future-version"}
	var original_version: int = version
	var state: Dictionary = result["state"]
	while version < current_version:
		if not migrations.has(version) or typeof(migrations[version]) != TYPE_CALLABLE:
			return {"status": "migration-missing"}
		var migrate: Callable = migrations[version]
		if not migrate.is_valid():
			return {"status": "migration-missing"}
		var next: Variant = migrate.call(state.duplicate(true))
		if typeof(next) != TYPE_DICTIONARY or not _safe_state(next):
			return {"status": "migration-invalid"}
		state = next
		version += 1
	if validator.call(state.duplicate(true)) != true:
		return {"status": "state-invalid"}
	return {"status": "ok", "state": state, "version": version, "original_version": original_version, "source": source}
