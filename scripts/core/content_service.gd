extends Node
## Autoload ContentService (KNV-04, doc §12.3): loads and validates content
## definitions. Content lives in JSON under data/ — never in scripts.
## validate_all() fails loudly on: duplicate stage ids, missing locale keys,
## invalid answers (correct index out of range, duplicate options),
## broken unlock chains, bad puzzle/run data. Called by tools/verify_slice.gd
## and at boot (warnings only, so a bad pack never hard-crashes the game).

const KINGDOMS_PATH: String = "res://data/kingdoms.json"
const KINGDOMS_DIR: String = "res://data/kingdoms/"
const L10N_PATH: String = "res://data/l10n.json"

var kingdoms: Array = []
var regions: Dictionary = {} # region_id -> region dict
var region_order: Array = [] # region_ids in play order (region01..region10)
var region_orders: Dictionary = {} # kingdom_id -> [region_ids in play order]
var stages: Dictionary = {} # stage_id -> stage dict
var stage_order: Array = [] # stage_ids in play order
var _l10n_keys: Dictionary = {}
var load_errors: Array = []


func _ready() -> void:
	_load_all()


func _load_json(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		load_errors.append("missing file: %s" % path)
		return null
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if parsed == null:
		load_errors.append("invalid JSON: %s" % path)
	return parsed


func _load_all() -> void:
	var l10n: Variant = _load_json(L10N_PATH)
	if l10n is Dictionary:
		_l10n_keys = l10n
	var kd: Variant = _load_json(KINGDOMS_PATH)
	if kd is Dictionary and kd.has("kingdoms"):
		kingdoms = kd["kingdoms"]
	# Region files: data/kingdoms/<kingdom>/regionNN.json for every kingdom
	# that lists regions in kingdoms.json, in file order.
	for k in kingdoms:
		if not (k is Dictionary):
			continue
		var kid: String = str(k.get("kingdom_id", ""))
		if kid == "" or (k.get("regions", []) as Array).is_empty():
			continue
		_load_kingdom_regions(kid)
	# region_order keeps its old meaning: the Math order (existing UI and
	# verify code read it).
	region_order = (region_orders.get("math", []) as Array).duplicate()


func _load_kingdom_regions(kingdom_id: String) -> void:
	var dir_path: String = KINGDOMS_DIR + kingdom_id + "/"
	var dir: DirAccess = DirAccess.open(dir_path)
	if dir == null:
		load_errors.append("missing dir: %s" % dir_path)
		region_orders[kingdom_id] = []
		return
	var files: Array = []
	dir.list_dir_begin()
	var entry: String = dir.get_next()
	while entry != "":
		if entry.begins_with("region") and entry.ends_with(".json"):
			files.append(entry)
		entry = dir.get_next()
	dir.list_dir_end()
	files.sort()
	var order: Array = []
	for fname in files:
		var region: Variant = _load_json(dir_path + fname)
		if region is Dictionary:
			var rid: String = str(region.get("region_id", ""))
			if rid == "":
				load_errors.append("region file %s has no region_id" % fname)
				continue
			if regions.has(rid):
				load_errors.append("duplicate region_id: %s" % rid)
				continue
			regions[rid] = region
			order.append(rid)
			for st in region.get("stages", []):
				if st is Dictionary:
					stages[st.get("stage_id", "")] = st
					stage_order.append(st.get("stage_id", ""))
	region_orders[kingdom_id] = order


func get_kingdom(kingdom_id: String) -> Dictionary:
	for k in kingdoms:
		if k is Dictionary and k.get("kingdom_id") == kingdom_id:
			return k
	return {}


func get_region(region_id: String) -> Dictionary:
	return regions.get(region_id, {})


func get_stage(stage_id: String) -> Dictionary:
	return stages.get(stage_id, {})


func get_region_stages(region_id: String) -> Array:
	var out: Array = []
	for sid in stage_order:
		var st: Dictionary = stages[sid]
		if st.get("region_id") == region_id:
			out.append(st)
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a.get("sequence_number", 0)) < int(b.get("sequence_number", 0)))
	return out


## Ordered regions for one kingdom's region-select screen: region_id,
## name_key, desc_key, background, medallion — from that kingdom's entry
## in kingdoms.json. Falls back to the loaded region files if the list is
## missing.
func get_kingdom_regions(kingdom_id: String) -> Array:
	var kingdom: Dictionary = get_kingdom(kingdom_id)
	var listed: Array = kingdom.get("regions", [])
	if not listed.is_empty():
		return listed
	var out: Array = []
	for rid in region_orders.get(kingdom_id, []):
		var region: Dictionary = regions.get(rid, {})
		out.append({"region_id": rid,
					"name_key": str(region.get("name_key", "")),
					"desc_key": "",
					"background": "bg_%s" % rid,
					"medallion": "region_%s" % rid})
	return out


func get_math_regions() -> Array:
	return get_kingdom_regions("math")


## Position of a region WITHIN its own kingdom (1-based): science R1 is
## region 1, not 11.
func get_region_number(region_id: String) -> int:
	var kid: String = get_region_kingdom(region_id)
	var order: Array = region_orders.get(kid, region_order)
	return order.find(region_id) + 1


func get_region_kingdom(region_id: String) -> String:
	var region: Dictionary = regions.get(region_id, {})
	return str(region.get("kingdom_id", ""))


func has_locale_key(key: String) -> bool:
	return _l10n_keys.has(key)


func locale_key_complete(key: String, lang: String) -> bool:
	if not _l10n_keys.has(key):
		return false
	var entry: Variant = _l10n_keys[key]
	return entry is Dictionary and entry.has(lang) and str(entry[lang]) != ""


func validate_all() -> Array:
	var errors: Array = []
	errors.append_array(load_errors)
	# Kingdoms: 12 defined, ids unique, math playable.
	var seen_kingdoms: Dictionary = {}
	for k in kingdoms:
		if not (k is Dictionary):
			errors.append("kingdom entry is not an object")
			continue
		var kid: String = str(k.get("kingdom_id", ""))
		if kid == "":
			errors.append("kingdom missing kingdom_id")
		elif seen_kingdoms.has(kid):
			errors.append("duplicate kingdom_id: %s" % kid)
		seen_kingdoms[kid] = true
		for lk in ["name_key", "desc_key"]:
			if not has_locale_key(str(k.get(lk, ""))):
				errors.append("kingdom %s missing locale key %s" % [kid, str(k.get(lk, ""))])
	if kingdoms.size() != 12:
		errors.append("expected 12 kingdoms, found %d" % kingdoms.size())
	if get_kingdom("math").get("playable", false) != true:
		errors.append("math kingdom must be playable in the slice")
	if get_kingdom("science").get("playable", false) != true:
		errors.append("science kingdom must be playable in the slice")
	if get_kingdom("language").get("playable", false) != true:
		errors.append("language kingdom must be playable in the slice")
	# Stages: unique ids, sequence 1..10 per region, unlock chain, locale
	# keys, answers. Every loaded region of every kingdom is validated the
	# same way.
	var seen_stages: Dictionary = {}
	if region_orders.is_empty():
		errors.append("no regions loaded")
		return errors
	# kingdoms.json must list the same regions, in the same order, per kingdom.
	for kid in region_orders.keys():
		var listed_ids: Array = []
		for entry in get_kingdom_regions(kid):
			listed_ids.append(str((entry as Dictionary).get("region_id", "")))
		if listed_ids != region_orders[kid]:
			errors.append("kingdoms.json %s regions %s do not match loaded regions %s" % [kid, str(listed_ids), str(region_orders[kid])])
	for kid in region_orders.keys():
		for rid in region_orders[kid]:
			errors.append_array(_validate_region(rid, kid, seen_stages))
	return errors


func _validate_region(rid: String, kingdom_id: String, seen_stages: Dictionary) -> Array:
	var errors: Array = []
	var region: Dictionary = get_region(rid)
	if region.is_empty():
		errors.append("missing region %s" % rid)
		return errors
	var rstages: Array = get_region_stages(rid)
	if rstages.size() != 10:
		errors.append("region %s must have exactly 10 stages, found %d" % [rid, rstages.size()])
		return errors
	if not has_locale_key(str(region.get("name_key", ""))):
		errors.append("region %s missing name_key %s" % [rid, str(region.get("name_key", ""))])
	var region_kingdom: String = str(region.get("kingdom_id", kingdom_id))
	var prev_seq: int = 0
	for st in rstages:
		var sid: String = str(st.get("stage_id", ""))
		if sid == "":
			errors.append("stage missing stage_id")
			continue
		if seen_stages.has(sid):
			errors.append("duplicate stage_id: %s" % sid)
		seen_stages[sid] = true
		var seq: int = int(st.get("sequence_number", 0))
		if seq != prev_seq + 1:
			errors.append("stage %s breaks sequence chain (seq %d after %d)" % [sid, seq, prev_seq])
		prev_seq = seq
		if str(st.get("kingdom_id", "")) != region_kingdom:
			errors.append("stage %s wrong kingdom_id" % sid)
		if str(st.get("region_id", "")) != rid:
			errors.append("stage %s wrong region_id (expected %s)" % [sid, rid])
		if str(st.get("template_id", "")) not in ["quiz", "puzzle_drag_drop", "number_run"]:
			errors.append("stage %s unknown template_id %s" % [sid, str(st.get("template_id", ""))])
		if int(st.get("content_version", 0)) < 1:
			errors.append("stage %s missing content_version" % sid)
		for lk in ["objective", "instruction"]:
			var key: String = str((st.get("locale_keys", {}) as Dictionary).get(lk, ""))
			if key == "" or not has_locale_key(key):
				errors.append("stage %s missing locale key for %s: %s" % [sid, lk, key])
		for lk in ["guardian", "guardian_defeated"]:
			var gkey: String = str((st.get("locale_keys", {}) as Dictionary).get(lk, ""))
			if gkey != "" and not has_locale_key(gkey):
				errors.append("stage %s missing locale key for %s: %s" % [sid, lk, gkey])
		if (st.get("skills", []) as Array).is_empty():
			errors.append("stage %s has no skills" % sid)
		var comp: Dictionary = st.get("completion", {})
		if int(comp.get("minimum_correct", 0)) < 1:
			errors.append("stage %s completion.minimum_correct < 1" % sid)
		errors.append_array(_validate_stage_content(st))
	return errors


func _validate_stage_content(st: Dictionary) -> Array:
	var errors: Array = []
	var sid: String = str(st.get("stage_id", ""))
	var template: String = str(st.get("template_id", ""))
	var content: Dictionary = st.get("content", {})
	if template == "quiz":
		var questions: Array = content.get("questions", [])
		if questions.is_empty():
			errors.append("stage %s quiz has no questions" % sid)
		var seen_q: Dictionary = {}
		for q in questions:
			if not (q is Dictionary):
				errors.append("stage %s question is not an object" % sid)
				continue
			var qid: String = str(q.get("id", ""))
			if seen_q.has(qid):
				errors.append("stage %s duplicate question id %s" % [sid, qid])
			seen_q[qid] = true
			var text_key: String = str(q.get("text_key", ""))
			if not has_locale_key(text_key):
				errors.append("stage %s question %s missing text_key %s" % [sid, qid, text_key])
			var hint_key: String = str(q.get("hint_key", ""))
			if hint_key != "" and not has_locale_key(hint_key):
				errors.append("stage %s question %s missing hint_key %s" % [sid, qid, hint_key])
			var exp_key: String = str(q.get("explanation_key", ""))
			if exp_key != "" and not has_locale_key(exp_key):
				errors.append("stage %s question %s missing explanation_key %s" % [sid, qid, exp_key])
			var options: Array = q.get("options", [])
			if options.size() < 2:
				errors.append("stage %s question %s needs >= 2 options" % [sid, qid])
			var seen_opt: Dictionary = {}
			for o in options:
				var os: String = str(o)
				if seen_opt.has(os):
					errors.append("stage %s question %s has duplicate option '%s'" % [sid, qid, os])
				seen_opt[os] = true
			var ci: int = int(q.get("correct_index", -1))
			if ci < 0 or ci >= options.size():
				errors.append("stage %s question %s correct_index %d out of range" % [sid, qid, ci])
	elif template == "puzzle_drag_drop":
		var pairs: Array = content.get("pairs", [])
		if pairs.size() < 2:
			errors.append("stage %s puzzle needs >= 2 pairs" % sid)
		var seen_piece: Dictionary = {}
		for p in pairs:
			if not (p is Dictionary):
				errors.append("stage %s puzzle pair is not an object" % sid)
				continue
			var piece: String = str(p.get("piece", ""))
			if piece == "" or seen_piece.has(piece):
				errors.append("stage %s puzzle duplicate/empty piece '%s'" % [sid, piece])
			seen_piece[piece] = true
			var target: Dictionary = p.get("target", {})
			if int(target.get("total", 0)) < 1 or int(target.get("filled", 0)) < 0 or int(target.get("filled", 0)) > int(target.get("total", 0)):
				errors.append("stage %s puzzle bad target for piece '%s'" % [sid, piece])
		var followup: Dictionary = content.get("followup", {})
		if not followup.is_empty():
			if not has_locale_key(str(followup.get("text_key", ""))):
				errors.append("stage %s puzzle followup missing text_key" % sid)
			var fopts: Array = followup.get("options", [])
			var fci: int = int(followup.get("correct_index", -1))
			if fci < 0 or fci >= fopts.size():
				errors.append("stage %s puzzle followup correct_index out of range" % sid)
	elif template == "number_run":
		var rule: String = str(content.get("rule", ""))
		if rule not in ["even", "multiple_of_3", "multiple_of_5"]:
			errors.append("stage %s number_run unknown rule '%s'" % [sid, rule])
		var items: Array = content.get("items", [])
		if items.size() < 6:
			errors.append("stage %s number_run needs >= 6 items" % sid)
		var good: int = 0
		for it in items:
			if _run_item_matches(int(it), rule):
				good += 1
		if good < int(content.get("need_correct", 1)):
			errors.append("stage %s number_run has fewer good items than need_correct" % sid)
	return errors


func _run_item_matches(value: int, rule: String) -> bool:
	if rule == "even":
		return value % 2 == 0
	if rule == "multiple_of_3":
		return value % 3 == 0
	if rule == "multiple_of_5":
		return value % 5 == 0
	return false
