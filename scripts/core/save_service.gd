extends Node
## Autoload SaveService: local, versioned, atomic save (KNV-06, doc §12.3/§13.4).
## Schema version 1. No server, no personal data beyond a display alias.
## Atomic write: write user://knowverse_save.json.tmp, then rename over the
## real file, so a crash mid-write never leaves a half-written save.

const SAVE_PATH: String = "user://knowverse_save.json"
const SAVE_TMP: String = "user://knowverse_save.json.tmp"
const SCHEMA_VERSION: int = 1

# Profile / onboarding
var profile_complete: bool = false
var display_alias: String = ""
var language: String = "ar"
var age_band: String = "7_9" # "7_9" | "10_12" | "13_14"
var avatar_color: int = 0 # index into UiKit.AVATAR_COLORS
var avatar_pet: String = "cat" # "cat" | "owl" | "fox"

# Settings
var sound_enabled: bool = true
var music_enabled: bool = true
var reduced_motion: bool = false
var large_text: bool = false

# Progression (KNV-06)
var coins: int = 0
var stars: Dictionary = {} # stage_id -> int 0..3
var completed_stages: Array = [] # stage_ids
var highest_stage: Dictionary = {} # region_id -> highest completed sequence
var skill_events: Dictionary = {} # skill_id -> {"correct": n, "total": n}

# Parent gate (placeholder, local only — KNV parent controls, Phase F later)
var parent_pin: String = "1234" # DEFAULT placeholder PIN; changeable in parent screen
var daily_limit_minutes: int = 60
var quiet_hours_enabled: bool = false


func _ready() -> void:
	_load()


func _load() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if not (parsed is Dictionary):
		push_warning("SaveService: corrupt save, using defaults")
		return
	var d: Dictionary = parsed
	if int(d.get("version", 0)) != SCHEMA_VERSION:
		push_warning("SaveService: unknown schema version, using defaults")
		return
	profile_complete = bool(d.get("profile_complete", profile_complete))
	display_alias = str(d.get("display_alias", display_alias))
	language = str(d.get("language", language))
	if language != "ar" and language != "en":
		language = "ar"
	age_band = str(d.get("age_band", age_band))
	if age_band != "7_9" and age_band != "10_12" and age_band != "13_14":
		age_band = "7_9"
	avatar_color = int(d.get("avatar_color", avatar_color))
	avatar_pet = str(d.get("avatar_pet", avatar_pet))
	sound_enabled = bool(d.get("sound_enabled", sound_enabled))
	music_enabled = bool(d.get("music_enabled", music_enabled))
	reduced_motion = bool(d.get("reduced_motion", reduced_motion))
	large_text = bool(d.get("large_text", large_text))
	coins = int(d.get("coins", coins))
	stars = _str_int_dict(d.get("stars", stars))
	completed_stages = _str_array(d.get("completed_stages", completed_stages))
	highest_stage = _str_int_dict(d.get("highest_stage", highest_stage))
	skill_events = d.get("skill_events", skill_events) if d.get("skill_events") is Dictionary else {}
	parent_pin = str(d.get("parent_pin", parent_pin))
	daily_limit_minutes = int(d.get("daily_limit_minutes", daily_limit_minutes))
	quiet_hours_enabled = bool(d.get("quiet_hours_enabled", quiet_hours_enabled))


func _str_int_dict(value: Variant) -> Dictionary:
	if not (value is Dictionary):
		return {}
	var out: Dictionary = {}
	for k in value.keys():
		out[str(k)] = int(value[k])
	return out


func _str_array(value: Variant) -> Array:
	if not (value is Array):
		return []
	var out: Array = []
	for v in value:
		out.append(str(v))
	return out


func _to_dict() -> Dictionary:
	return {
		"version": SCHEMA_VERSION,
		"profile_complete": profile_complete,
		"display_alias": display_alias,
		"language": language,
		"age_band": age_band,
		"avatar_color": avatar_color,
		"avatar_pet": avatar_pet,
		"sound_enabled": sound_enabled,
		"music_enabled": music_enabled,
		"reduced_motion": reduced_motion,
		"large_text": large_text,
		"coins": coins,
		"stars": stars,
		"completed_stages": completed_stages,
		"highest_stage": highest_stage,
		"skill_events": skill_events,
		"parent_pin": parent_pin,
		"daily_limit_minutes": daily_limit_minutes,
		"quiet_hours_enabled": quiet_hours_enabled,
	}


func save() -> bool:
	var text: String = JSON.stringify(_to_dict())
	var f: FileAccess = FileAccess.open(SAVE_TMP, FileAccess.WRITE)
	if f == null:
		push_error("SaveService: cannot open tmp save file")
		return false
	f.store_string(text)
	f.close()
	var dir: DirAccess = DirAccess.open("user://")
	if dir == null:
		push_error("SaveService: cannot open user:// for atomic rename")
		return false
	var err: Error = dir.rename("knowverse_save.json.tmp", "knowverse_save.json")
	if err != OK:
		push_error("SaveService: atomic rename failed: %s" % error_string(err))
		return false
	return true


func set_language(code: String) -> void:
	if code != "ar" and code != "en":
		return
	language = code
	save()


func reset_progress() -> void:
	coins = 0
	stars = {}
	completed_stages = []
	highest_stage = {}
	skill_events = {}
	save()
