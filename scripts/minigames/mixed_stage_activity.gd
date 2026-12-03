class_name MixedStageActivity
extends BaseActivity
## Mixed-stage runner (pilot): plays a stage's 2–3 sections in sequence
## and aggregates ONE ActivityResult (score / max_score / attempts /
## mistakes / hints / skill_events), so stars and coins keep working
## through ProgressService exactly like a single-template stage.
##
## Section types: the six new pilot types (picture_choice, match_pairs,
## order_sequence, true_false, fill_gap, timed_round), the quiz section
## (QuestionCard-based QuizSectionPlayer below — NOT the legacy
## QuizActivity, so the whole mixed stage uses the frozen pilot UI), and
## the existing puzzle_drag_drop / number_run templates as bonus sections
## (their own activities are reused unchanged, driven with a synthetic
## stage whose content IS the section).
##
## Difficulty drives the type pool and the timer (mirrors the table in
## tools/gen_mixed_sections.py — the gen script is the single source):
##   D1: quiz, picture_choice, true_false            — 20s per timed Q
##   D2: + fill_gap                                  — 15s
##   D3: + match_pairs, order_sequence, timed_round  — 12s
##   D4: full mix                                    — 10s
##   D5: full mix                                    — 8s
## Puzzle / Number Run are anchor sections in every pool. timed_round
## enters at D3 so the Region 1 guardian (difficulty 3) can be a TIMED
## MIX; the planner only uses it outside guardians at D4+.
## Stage 10 of every region (guardian) is a TIMED MIX: its sections
## always include a timed_round.
##
## Lifecycle: initialize → start_game → one section activity at a time
## (each emits activity_finished exactly once) → finish_game emits
## activity_finished exactly once for the whole stage. A section that is
## abandoned abandons the whole stage. A timed-out question counts as
## missed (score 0) but never blocks progress.

const SECTION_SCRIPTS: Dictionary = {
	"picture_choice": "res://scripts/minigames/picture_choice_activity.gd",
	"match_pairs": "res://scripts/minigames/match_pairs_activity.gd",
	"order_sequence": "res://scripts/minigames/order_sequence_activity.gd",
	"true_false": "res://scripts/minigames/true_false_activity.gd",
	"fill_gap": "res://scripts/minigames/fill_gap_activity.gd",
	"timed_round": "res://scripts/minigames/timed_round_activity.gd",
	"puzzle_drag_drop": "res://scripts/minigames/puzzle_activity.gd",
	"number_run": "res://scripts/minigames/number_run_activity.gd",
}

# Mirror of tools/gen_mixed_sections.py DIFFICULTY_TYPE_POOLS.
const DIFFICULTY_TYPE_POOLS: Dictionary = {
	1: ["quiz", "picture_choice", "true_false", "puzzle_drag_drop", "number_run"],
	2: ["quiz", "picture_choice", "true_false", "fill_gap", "puzzle_drag_drop", "number_run"],
	3: ["quiz", "picture_choice", "true_false", "fill_gap", "match_pairs", "order_sequence", "timed_round", "puzzle_drag_drop", "number_run"],
	4: ["quiz", "picture_choice", "true_false", "fill_gap", "match_pairs", "order_sequence", "timed_round", "puzzle_drag_drop", "number_run"],
	5: ["quiz", "picture_choice", "true_false", "fill_gap", "match_pairs", "order_sequence", "timed_round", "puzzle_drag_drop", "number_run"],
}

# Mirror of tools/gen_mixed_sections.py TIMED_SECONDS_PER_QUESTION.
const TIMED_SECONDS_PER_QUESTION: Dictionary = {1: 20, 2: 15, 3: 12, 4: 10, 5: 8}

const SECTION_TYPES: Array = ["quiz", "picture_choice", "match_pairs", "order_sequence", "true_false", "fill_gap", "timed_round", "puzzle_drag_drop", "number_run"]


## Quiz section player: the quiz questions inside a mixed stage, driven
## through the frozen QuestionCard like the other new types.
class QuizSectionPlayer:
	extends CardQuestionActivity

	func _load_items(section: Dictionary) -> Array:
		return section.get("questions", [])


var _sections: Array = []
var _section_index: int = 0
var _current: BaseActivity = null
var _section_host: Control = null
var _section_label: Label = null


func _build_ui() -> void:
	for child in get_children():
		child.queue_free()
	_current = null
	_section_index = 0
	_sections = (stage.get("content", {}) as Dictionary).get("sections", [])
	result.max_score = _total_max_score()

	var bg: ColorRect = ColorRect.new()
	bg.color = PilotTheme.BASE
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 28)
	margin.add_theme_constant_override("margin_right", 28)
	margin.add_theme_constant_override("margin_top", 24)
	margin.add_theme_constant_override("margin_bottom", 24)
	add_child(margin)
	var root: VBoxContainer = VBoxContainer.new()
	root.add_theme_constant_override("separation", 14)
	margin.add_child(root)

	var top: HBoxContainer = HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	root.add_child(top)
	var obj: Label = Label.new()
	obj.text = _t(str((stage.get("locale_keys", {}) as Dictionary).get("objective", "")))
	obj.add_theme_font_size_override("font_size", 26)
	obj.add_theme_color_override("font_color", PilotTheme.INK)
	obj.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	obj.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	top.add_child(obj)
	_section_label = Label.new()
	_section_label.add_theme_font_size_override("font_size", 26)
	_section_label.add_theme_color_override("font_color", PilotTheme.INK)
	top.add_child(_section_label)

	_section_host = VBoxContainer.new()
	_section_host.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(_section_host)

	if _sections.is_empty():
		push_error("MixedStageActivity: stage %s has no sections" % str(stage.get("stage_id", "")))
		return
	_play_section(0)


func _total_max_score() -> int:
	var total: int = 0
	for s in _sections:
		total += _section_max_score(s)
	return total


static func _section_max_score(section: Dictionary) -> int:
	if not (section is Dictionary):
		return 0
	match str(section.get("type", "")):
		"quiz", "timed_round":
			return (section.get("questions", []) as Array).size()
		"picture_choice", "true_false", "fill_gap", "order_sequence":
			return (section.get("items", []) as Array).size()
		"match_pairs":
			return (section.get("pairs", []) as Array).size()
		"puzzle_drag_drop":
			var n: int = (section.get("pairs", []) as Array).size()
			if not (section.get("followup", {}) as Dictionary).is_empty():
				n += 1
			return n
		"number_run":
			var rule: String = str(section.get("rule", ""))
			var good: int = 0
			for it in section.get("items", []):
				if _run_item_matches(int(it), rule):
					good += 1
			return good
	return 0


static func _run_item_matches(value: int, rule: String) -> bool:
	if rule == "even":
		return value % 2 == 0
	if rule == "multiple_of_3":
		return value % 3 == 0
	if rule == "multiple_of_5":
		return value % 5 == 0
	return false


func _section_skills(section: Dictionary) -> Array:
	var out: Array = []
	var seen: Dictionary = {}
	var lists: Array = [section.get("questions", []), section.get("items", []), section.get("pairs", [])]
	for lst in lists:
		for entry in lst:
			if entry is Dictionary:
				var sk: String = str(entry.get("skill", ""))
				if sk != "" and not seen.has(sk):
					seen[sk] = true
					out.append(sk)
	if out.is_empty():
		out = _skills()
	return out


func _play_section(idx: int) -> void:
	if state == STATE_FINISHED:
		return
	if idx >= _sections.size():
		finish_game(result)
		return
	_section_index = idx
	var section: Dictionary = _sections[idx]
	var type_id: String = str(section.get("type", ""))
	_section_label.text = "%s %d / %d" % [_t("UI.SECTION"), idx + 1, _sections.size()]
	var pool: Array = DIFFICULTY_TYPE_POOLS.get(int(stage.get("difficulty", 1)), [])
	if not pool.is_empty() and type_id not in pool:
		push_error("MixedStageActivity: section type %s not in difficulty %d pool" % [type_id, int(stage.get("difficulty", 1))])
	var sub_stage: Dictionary = {
		"stage_id": str(stage.get("stage_id", "")),
		"kingdom_id": "language",
		"region_id": str(stage.get("region_id", "")),
		"sequence_number": int(stage.get("sequence_number", 0)),
		"content_version": int(stage.get("content_version", 1)),
		"locale_keys": {
			"objective": str((stage.get("locale_keys", {}) as Dictionary).get("objective", "")),
			"instruction": str(section.get("prompt_key", "")),
		},
		"content": section,
		"mechanic": {
			"timed_seconds_per_question": int(section.get("seconds_per_question", TIMED_SECONDS_PER_QUESTION.get(int(stage.get("difficulty", 1)), 12))),
		},
		"skills": _section_skills(section),
	}
	if type_id == "quiz":
		_current = QuizSectionPlayer.new()
	else:
		var script_path: String = str(SECTION_SCRIPTS.get(type_id, ""))
		if script_path == "":
			push_error("MixedStageActivity: no section activity for type %s" % type_id)
			result.completion_state = "abandoned"
			finish_game(result)
			return
		_current = (load(script_path) as GDScript).new()
	_current.set_anchors_preset(Control.PRESET_FULL_RECT)
	_section_host.add_child(_current)
	_current.activity_finished.connect(_on_section_finished)
	_current.initialize({
		"stage": sub_stage,
		"template_id": type_id,
		"section": section,
		"section_index": idx,
		"section_count": _sections.size(),
	})
	if state == STATE_RUNNING:
		_current.start_game()


func _on_section_finished(sub: ActivityResult) -> void:
	if state == STATE_FINISHED:
		return
	if sub.completion_state == "abandoned":
		result.completion_state = "abandoned"
		if _current != null:
			_current.queue_free()
			_current = null
		finish_game(result)
		return
	result.score += sub.score
	result.attempts += sub.attempts
	result.mistakes += sub.mistakes
	result.hints_used += sub.hints_used
	result.skill_events.append_array(sub.skill_events)
	if _current != null:
		_current.queue_free()
		_current = null
	_play_section(_section_index + 1)


func start_game() -> void:
	super.start_game()
	if _current != null and not _current.is_running():
		_current.start_game()


func pause_game() -> void:
	super.pause_game()
	if _current != null:
		_current.pause_game()


func resume_game() -> void:
	super.resume_game()
	if _current != null:
		_current.resume_game()


func reset_game() -> void:
	_section_index = 0
	_current = null
	super.reset_game()


## Headless/test hooks.
func current_section() -> BaseActivity:
	return _current


func section_count() -> int:
	return _sections.size()


func section_index() -> int:
	return _section_index
