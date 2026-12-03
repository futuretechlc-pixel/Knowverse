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
		if str(st.get("template_id", "")) not in ["quiz", "puzzle_drag_drop", "number_run", "mixed"]:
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
		errors.append_array(_validate_questions(sid, content.get("questions", [])))
	elif template == "mixed":
		errors.append_array(_validate_mixed_stage(st))
	elif template == "puzzle_drag_drop":
		errors.append_array(_validate_puzzle(sid, content))
	elif template == "number_run":
		errors.append_array(_validate_number_run(sid, content))
	return errors


## Difficulty -> section-type pool, and timed seconds per question.
## Mirrors tools/gen_mixed_sections.py (the gen script is the single
## source); the mixed runner mirrors the same table. Puzzle / Number Run
## are anchor sections in every pool; timed_round enters at D3 so the
## Region 1 guardian (difficulty 3) can be a TIMED MIX — the planner
## only uses it outside guardians at D4+.
const MIXED_TYPE_POOLS: Dictionary = {
	1: ["quiz", "picture_choice", "true_false", "puzzle_drag_drop", "number_run"],
	2: ["quiz", "picture_choice", "true_false", "fill_gap", "puzzle_drag_drop", "number_run"],
	3: ["quiz", "picture_choice", "true_false", "fill_gap", "match_pairs", "order_sequence", "timed_round", "puzzle_drag_drop", "number_run"],
	4: ["quiz", "picture_choice", "true_false", "fill_gap", "match_pairs", "order_sequence", "timed_round", "puzzle_drag_drop", "number_run"],
	5: ["quiz", "picture_choice", "true_false", "fill_gap", "match_pairs", "order_sequence", "timed_round", "puzzle_drag_drop", "number_run"],
}
const MIXED_TIMED_SECONDS: Dictionary = {1: 20, 2: 15, 3: 12, 4: 10, 5: 8}
const MIXED_SECTION_TYPES: Array = ["quiz", "picture_choice", "match_pairs", "order_sequence", "true_false", "fill_gap", "timed_round", "puzzle_drag_drop", "number_run"]


func _validate_mixed_stage(st: Dictionary) -> Array:
	var errors: Array = []
	var sid: String = str(st.get("stage_id", ""))
	var difficulty: int = int(st.get("difficulty", 1))
	var content: Dictionary = st.get("content", {})
	var sections: Array = content.get("sections", [])
	if sections.size() < 2 or sections.size() > 3:
		errors.append("stage %s mixed needs 2-3 sections, found %d" % [sid, sections.size()])
		return errors
	var types: Array = st.get("types", [])
	var section_types: Array = []
	for sec in sections:
		section_types.append(str((sec as Dictionary).get("type", "")))
	if types != section_types:
		errors.append("stage %s types %s do not match sections %s" % [sid, str(types), str(section_types)])
	var pool: Array = MIXED_TYPE_POOLS.get(difficulty, [])
	for t in section_types:
		if t not in MIXED_SECTION_TYPES:
			errors.append("stage %s unknown section type '%s'" % [sid, t])
		elif t not in pool:
			errors.append("stage %s section type '%s' not in difficulty %d pool" % [sid, t, difficulty])
	if int(st.get("sequence_number", 0)) == 10 and "timed_round" not in section_types:
		errors.append("stage %s guardian (seq 10) must be a TIMED MIX with a timed_round section" % sid)
	var seen_section: Dictionary = {}
	for i in sections.size():
		var sec: Dictionary = sections[i]
		var t: String = str(sec.get("type", ""))
		if seen_section.has(t):
			errors.append("stage %s duplicate section type '%s'" % [sid, t])
		seen_section[t] = true
		var prompt_key: String = str(sec.get("prompt_key", ""))
		if not has_locale_key(prompt_key):
			errors.append("stage %s section %d (%s) missing prompt_key %s" % [sid, i, t, prompt_key])
		match t:
			"quiz":
				errors.append_array(_validate_questions(sid, sec.get("questions", []), "section %d " % i))
			"timed_round":
				errors.append_array(_validate_questions(sid, sec.get("questions", []), "section %d " % i))
				var secs: int = int(sec.get("seconds_per_question", -1))
				if secs != int(MIXED_TIMED_SECONDS.get(difficulty, -1)):
					errors.append("stage %s timed_round seconds_per_question %d != difficulty %d table value %d" % [sid, secs, difficulty, int(MIXED_TIMED_SECONDS.get(difficulty, -1))])
			"picture_choice":
				errors.append_array(_validate_picture_choice(sid, sec, i))
			"true_false":
				errors.append_array(_validate_true_false(sid, sec, i))
			"fill_gap":
				errors.append_array(_validate_fill_gap(sid, sec, i))
			"match_pairs":
				errors.append_array(_validate_match_pairs(sid, sec, i))
			"order_sequence":
				errors.append_array(_validate_order_sequence(sid, sec, i))
			"puzzle_drag_drop":
				errors.append_array(_validate_puzzle(sid, sec, "section %d " % i))
			"number_run":
				errors.append_array(_validate_number_run(sid, sec, "section %d " % i))
	return errors


func _validate_questions(sid: String, questions: Array, prefix: String = "") -> Array:
	var errors: Array = []
	if questions.is_empty():
		errors.append("stage %s %squiz has no questions" % [sid, prefix])
	var seen_q: Dictionary = {}
	for q in questions:
		if not (q is Dictionary):
			errors.append("stage %s %squestion is not an object" % [sid, prefix])
			continue
		var qid: String = str(q.get("id", ""))
		if seen_q.has(qid):
			errors.append("stage %s %sduplicate question id %s" % [sid, prefix, qid])
		seen_q[qid] = true
		var text_key: String = str(q.get("text_key", ""))
		if not has_locale_key(text_key):
			errors.append("stage %s %squestion %s missing text_key %s" % [sid, prefix, qid, text_key])
		var hint_key: String = str(q.get("hint_key", ""))
		if hint_key != "" and not has_locale_key(hint_key):
			errors.append("stage %s %squestion %s missing hint_key %s" % [sid, prefix, qid, hint_key])
		var exp_key: String = str(q.get("explanation_key", ""))
		if exp_key != "" and not has_locale_key(exp_key):
			errors.append("stage %s %squestion %s missing explanation_key %s" % [sid, prefix, qid, exp_key])
		var options: Array = q.get("options", [])
		if options.size() < 2:
			errors.append("stage %s %squestion %s needs >= 2 options" % [sid, prefix, qid])
		var seen_opt: Dictionary = {}
		for o in options:
			var os: String = str(o)
			if seen_opt.has(os):
				errors.append("stage %s %squestion %s has duplicate option '%s'" % [sid, prefix, qid, os])
			seen_opt[os] = true
		var ci: int = int(q.get("correct_index", -1))
		if ci < 0 or ci >= options.size():
			errors.append("stage %s %squestion %s correct_index %d out of range" % [sid, prefix, qid, ci])
	return errors


func _validate_picture_choice(sid: String, sec: Dictionary, idx: int) -> Array:
	var errors: Array = []
	var items: Array = sec.get("items", [])
	if items.is_empty():
		errors.append("stage %s section %d picture_choice has no items" % [sid, idx])
	for item in items:
		if not (item is Dictionary):
			errors.append("stage %s section %d picture_choice item is not an object" % [sid, idx])
			continue
		var iid: String = str(item.get("id", ""))
		if not has_locale_key(str(item.get("text_key", ""))):
			errors.append("stage %s section %d picture_choice item %s missing text_key" % [sid, idx, iid])
		var options: Array = item.get("options", [])
		if options.size() < 2:
			errors.append("stage %s section %d picture_choice item %s needs >= 2 pictures" % [sid, idx, iid])
		var seen_img: Dictionary = {}
		for o in options:
			if not (o is Dictionary):
				errors.append("stage %s section %d picture_choice item %s option is not an object" % [sid, idx, iid])
				continue
			var img: String = str(o.get("image", ""))
			if img == "" or not ResourceLoader.exists(img):
				errors.append("stage %s section %d picture_choice item %s missing image '%s'" % [sid, idx, iid, img])
			if seen_img.has(img):
				errors.append("stage %s section %d picture_choice item %s duplicate image '%s'" % [sid, idx, iid, img])
			seen_img[img] = true
			if str(o.get("label", "")) == "":
				errors.append("stage %s section %d picture_choice item %s option missing label" % [sid, idx, iid])
		var ci: int = int(item.get("correct_index", -1))
		if ci < 0 or ci >= options.size():
			errors.append("stage %s section %d picture_choice item %s correct_index %d out of range" % [sid, idx, iid, ci])
	return errors


func _validate_true_false(sid: String, sec: Dictionary, idx: int) -> Array:
	var errors: Array = []
	var items: Array = sec.get("items", [])
	if items.is_empty():
		errors.append("stage %s section %d true_false has no items" % [sid, idx])
	for item in items:
		if not (item is Dictionary):
			errors.append("stage %s section %d true_false item is not an object" % [sid, idx])
			continue
		var iid: String = str(item.get("id", ""))
		if not has_locale_key(str(item.get("text_key", ""))):
			errors.append("stage %s section %d true_false item %s missing text_key" % [sid, idx, iid])
		if not (item.get("correct", null) is bool):
			errors.append("stage %s section %d true_false item %s correct is not a bool" % [sid, idx, iid])
		var exp_key: String = str(item.get("explanation_key", ""))
		if exp_key != "" and not has_locale_key(exp_key):
			errors.append("stage %s section %d true_false item %s missing explanation_key %s" % [sid, idx, iid, exp_key])
	return errors


func _validate_fill_gap(sid: String, sec: Dictionary, idx: int) -> Array:
	var errors: Array = []
	var items: Array = sec.get("items", [])
	if items.is_empty():
		errors.append("stage %s section %d fill_gap has no items" % [sid, idx])
	for item in items:
		if not (item is Dictionary):
			errors.append("stage %s section %d fill_gap item is not an object" % [sid, idx])
			continue
		var iid: String = str(item.get("id", ""))
		if not has_locale_key(str(item.get("text_key", ""))):
			errors.append("stage %s section %d fill_gap item %s missing text_key" % [sid, idx, iid])
		var options: Array = item.get("options", [])
		if options.size() < 2:
			errors.append("stage %s section %d fill_gap item %s needs >= 2 options" % [sid, idx, iid])
		var seen_opt: Dictionary = {}
		for o in options:
			var os: String = str(o)
			if seen_opt.has(os):
				errors.append("stage %s section %d fill_gap item %s duplicate option '%s'" % [sid, idx, iid, os])
			seen_opt[os] = true
		var ci: int = int(item.get("correct_index", -1))
		if ci < 0 or ci >= options.size():
			errors.append("stage %s section %d fill_gap item %s correct_index %d out of range" % [sid, idx, iid, ci])
		var exp_key: String = str(item.get("explanation_key", ""))
		if exp_key != "" and not has_locale_key(exp_key):
			errors.append("stage %s section %d fill_gap item %s missing explanation_key %s" % [sid, idx, iid, exp_key])
	return errors


func _validate_match_pairs(sid: String, sec: Dictionary, idx: int) -> Array:
	var errors: Array = []
	var pairs: Array = sec.get("pairs", [])
	if pairs.size() < 3:
		errors.append("stage %s section %d match_pairs needs >= 3 pairs, found %d" % [sid, idx, pairs.size()])
	var seen_left: Dictionary = {}
	var seen_right: Dictionary = {}
	for p in pairs:
		if not (p is Dictionary):
			errors.append("stage %s section %d match_pairs pair is not an object" % [sid, idx])
			continue
		var left: String = str(p.get("left", ""))
		var right: String = str(p.get("right", ""))
		if left == "" or right == "":
			errors.append("stage %s section %d match_pairs empty left/right" % [sid, idx])
		if seen_left.has(left):
			errors.append("stage %s section %d match_pairs duplicate left '%s'" % [sid, idx, left])
		seen_left[left] = true
		if seen_right.has(right):
			errors.append("stage %s section %d match_pairs duplicate right '%s'" % [sid, idx, right])
		seen_right[right] = true
	return errors


func _validate_order_sequence(sid: String, sec: Dictionary, idx: int) -> Array:
	var errors: Array = []
	var items: Array = sec.get("items", [])
	if items.is_empty():
		errors.append("stage %s section %d order_sequence has no items" % [sid, idx])
	for item in items:
		if not (item is Dictionary):
			errors.append("stage %s section %d order_sequence item is not an object" % [sid, idx])
			continue
		var iid: String = str(item.get("id", ""))
		if not has_locale_key(str(item.get("text_key", ""))):
			errors.append("stage %s section %d order_sequence item %s missing text_key" % [sid, idx, iid])
		var tokens: Array = item.get("tokens", [])
		if tokens.size() < 2:
			errors.append("stage %s section %d order_sequence item %s needs >= 2 tokens" % [sid, idx, iid])
		var seen_tok: Dictionary = {}
		for tok in tokens:
			var ts: String = str(tok)
			if seen_tok.has(ts):
				errors.append("stage %s section %d order_sequence item %s duplicate token '%s'" % [sid, idx, iid, ts])
			seen_tok[ts] = true
	return errors


func _validate_puzzle(sid: String, content: Dictionary, prefix: String = "") -> Array:
	var errors: Array = []
	var pairs: Array = content.get("pairs", [])
	if pairs.size() < 2:
		errors.append("stage %s %spuzzle needs >= 2 pairs" % [sid, prefix])
	var seen_piece: Dictionary = {}
	for p in pairs:
		if not (p is Dictionary):
			errors.append("stage %s %spuzzle pair is not an object" % [sid, prefix])
			continue
		var piece: String = str(p.get("piece", ""))
		if piece == "" or seen_piece.has(piece):
			errors.append("stage %s %spuzzle duplicate/empty piece '%s'" % [sid, prefix, piece])
		seen_piece[piece] = true
		var target: Dictionary = p.get("target", {})
		if int(target.get("total", 0)) < 1 or int(target.get("filled", 0)) < 0 or int(target.get("filled", 0)) > int(target.get("total", 0)):
			errors.append("stage %s %spuzzle bad target for piece '%s'" % [sid, prefix, piece])
	var followup: Dictionary = content.get("followup", {})
	if not followup.is_empty():
		if not has_locale_key(str(followup.get("text_key", ""))):
			errors.append("stage %s %spuzzle followup missing text_key" % [sid, prefix])
		var fopts: Array = followup.get("options", [])
		var fci: int = int(followup.get("correct_index", -1))
		if fci < 0 or fci >= fopts.size():
			errors.append("stage %s %spuzzle followup correct_index out of range" % [sid, prefix])
	return errors


func _validate_number_run(sid: String, content: Dictionary, prefix: String = "") -> Array:
	var errors: Array = []
	var rule: String = str(content.get("rule", ""))
	if rule not in ["even", "multiple_of_3", "multiple_of_5"]:
		errors.append("stage %s %snumber_run unknown rule '%s'" % [sid, prefix, rule])
	var items: Array = content.get("items", [])
	if items.size() < 6:
		errors.append("stage %s %snumber_run needs >= 6 items" % [sid, prefix])
	var good: int = 0
	for it in items:
		if _run_item_matches(int(it), rule):
			good += 1
	if good < int(content.get("need_correct", 1)):
		errors.append("stage %s %snumber_run has fewer good items than need_correct" % [sid, prefix])
	return errors


func _run_item_matches(value: int, rule: String) -> bool:
	if rule == "even":
		return value % 2 == 0
	if rule == "multiple_of_3":
		return value % 3 == 0
	if rule == "multiple_of_5":
		return value % 5 == 0
	return false
