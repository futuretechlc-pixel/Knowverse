extends Node
## Autoload LocaleService (KNV-08, doc §9): key-based strings, AR + EN,
## fallback to English when a key is missing in the current language.
## Arabic uses NotoSansArabic (project default font) — Godot shapes it via
## HarfBuzz, so text renders joined, not vertical/broken.
## Numbers stay Western digits (0-9) in both locales: that is the standard
## for maths teaching in Egypt and keeps fraction/equation text readable.

const LOCALES: Array = ["ar", "en"]
const DEFAULT_LANG: String = "ar"

var lang: String = DEFAULT_LANG
var _strings: Dictionary = {}


func _ready() -> void:
	var save_node: Node = get_node_or_null("/root/SaveService")
	if save_node != null and save_node.language in LOCALES:
		lang = save_node.language
	_load()


func _load() -> void:
	if not FileAccess.file_exists("res://data/l10n.json"):
		push_error("LocaleService: missing res://data/l10n.json")
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/l10n.json"))
	if parsed is Dictionary:
		_strings = parsed
	else:
		push_error("LocaleService: l10n.json did not parse as a Dictionary")


func t(key: String) -> String:
	var entry: Variant = _strings.get(key, null)
	if entry is Dictionary:
		if entry.has(lang) and str(entry[lang]) != "":
			return str(entry[lang])
		if entry.has("en") and str(entry["en"]) != "":
			return str(entry["en"])
		if entry.has("ar") and str(entry["ar"]) != "":
			return str(entry["ar"])
	return key


func has_key(key: String) -> bool:
	return _strings.has(key)


func key_count() -> int:
	return _strings.size()


func missing_keys_for(target_lang: String) -> Array:
	var missing: Array = []
	for k in _strings.keys():
		var entry: Variant = _strings[k]
		if not (entry is Dictionary) or not entry.has(target_lang) or str(entry[target_lang]) == "":
			missing.append(str(k))
	return missing


func set_language(code: String) -> void:
	if code not in LOCALES:
		return
	lang = code
	var save_node: Node = get_node_or_null("/root/SaveService")
	if save_node != null:
		save_node.set_language(code)


func is_ar() -> bool:
	return lang == "ar"


func all_keys() -> Array:
	return _strings.keys()
