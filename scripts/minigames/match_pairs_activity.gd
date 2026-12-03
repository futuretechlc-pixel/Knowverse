class_name MatchPairsActivity
extends BaseActivity
## Match-pairs type (pilot): two columns on the QuestionCard — tap a word
## on the left, then its partner on the right. A correct match locks both
## in green; a wrong match counts a mistake and lets the player try
## again — never blocked. Section data:
##   {"type": "match_pairs", "prompt_key": "...",
##    "pairs": [{"left": "cat", "right": "قطة", "skill": "word_meaning"}]}
## The right column is shuffled; the left column stays in stored order
## so the child can scan it. One point per pair, scored only when the
## pair is matched first-try.


var _card: QuestionCard
var _progress_label: Label
var _feedback_label: Label
var _next_button: TextureButton
var _pairs: Array = []
var _right_order: Array = [] # shuffled right-column values
var _left_buttons: Array = []
var _right_buttons: Array = []
var _selected_left: int = -1
var _matched: Dictionary = {} # pair index -> true
var _pair_first_try: Array = []
var _matched_count: int = 0


func _section() -> Dictionary:
	if config.has("section") and config["section"] is Dictionary:
		return config["section"]
	var content: Dictionary = stage.get("content", {})
	if content.has("sections"):
		var secs: Array = content["sections"]
		if not secs.is_empty():
			return secs[0]
	return content


func _build_ui() -> void:
	for child in get_children():
		child.queue_free()
	var section: Dictionary = _section()
	_pairs = section.get("pairs", [])
	_matched = {}
	_pair_first_try = []
	for i in _pairs.size():
		_pair_first_try.append(true)
	_matched_count = 0
	_selected_left = -1
	result.max_score = _pairs.size()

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
	_progress_label = Label.new()
	_progress_label.add_theme_font_size_override("font_size", 26)
	_progress_label.add_theme_color_override("font_color", PilotTheme.INK)
	top.add_child(_progress_label)

	_card = QuestionCard.new()
	_card.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(_card)
	_card.show_prompt_only(_t(str(section.get("prompt_key", ""))))
	var parent: Control = _card.options_parent()
	var cols: HBoxContainer = HBoxContainer.new()
	cols.add_theme_constant_override("separation", 20)
	cols.size_flags_vertical = Control.SIZE_EXPAND_FILL
	parent.add_child(cols)
	var left_col: VBoxContainer = VBoxContainer.new()
	left_col.add_theme_constant_override("separation", 12)
	left_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cols.add_child(left_col)
	var right_col: VBoxContainer = VBoxContainer.new()
	right_col.add_theme_constant_override("separation", 12)
	right_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cols.add_child(right_col)

	_left_buttons = []
	_right_buttons = []
	for i in _pairs.size():
		var lb: TextureButton = _pair_button(left_col, str(_pairs[i].get("left", "")))
		var li: int = i
		lb.pressed.connect(func() -> void: _on_left(li))
		_left_buttons.append(lb)
	# Shuffle the right column; the left column stays in stored order.
	var rights: Array = []
	for p in _pairs:
		rights.append(str(p.get("right", "")))
	var shuffled: Array = BaseActivity.shuffle_options(rights, 0)
	_right_order = shuffled[0]
	for j in _right_order.size():
		var rb: TextureButton = _pair_button(right_col, str(_right_order[j]))
		var rj: int = j
		rb.pressed.connect(func() -> void: _on_right(rj))
		_right_buttons.append(rb)

	_feedback_label = Label.new()
	_feedback_label.add_theme_font_size_override("font_size", 26)
	_feedback_label.add_theme_color_override("font_color", PilotTheme.INK)
	_feedback_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	root.add_child(_feedback_label)

	_next_button = ArtFactory.texture_button(root, "primary", _t("UI.NEXT"), 28, Vector2(0, 64))
	_next_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_next_button.disabled = true
	_next_button.pressed.connect(func() -> void: finish_game(result))
	_update_progress()


## Neutral equal option control: the drawn "secondary" TextureButton,
## same as the QuestionCard options. Look changes go through
## _set_button_look(), which only swaps drawn ArtFactory states.
func _pair_button(parent: Control, text: String) -> TextureButton:
	var b: TextureButton = ArtFactory.texture_button(parent, "secondary", text, 26, Vector2(0, 64))
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return b


## Swap a pair control between drawn states: "normal" (drawn secondary,
## light label), "selected" (drawn accent art, dark label), "correct"
## (drawn green art, dark label — white fails AA on the bright art).
func _set_button_look(b: TextureButton, state: String) -> void:
	ArtFactory.set_button_state(b, state)
	if state == "correct" or state == "selected":
		ArtFactory.set_button_label_color(b, PilotTheme.INK)
	else:
		ArtFactory.set_button_label_color(b, PilotTheme.CARD_BG)


func _update_progress() -> void:
	_progress_label.text = "%d / %d" % [_matched_count, _pairs.size()]


func _on_left(idx: int) -> void:
	if state != STATE_RUNNING or _matched.has(idx):
		return
	if _selected_left == idx:
		_selected_left = -1
		_set_button_look(_left_buttons[idx], "normal")
		return
	if _selected_left >= 0:
		_set_button_look(_left_buttons[_selected_left], "normal")
	_selected_left = idx
	_set_button_look(_left_buttons[idx], "selected")


func _on_right(col_idx: int) -> void:
	if state != STATE_RUNNING or _selected_left < 0:
		return
	var left_idx: int = _selected_left
	var right_value: String = str(_right_order[col_idx])
	var pair: Dictionary = _pairs[left_idx]
	result.attempts += 1
	if str(pair.get("right", "")) == right_value and not _matched.has(left_idx):
		_matched[left_idx] = true
		_matched_count += 1
		if _pair_first_try[left_idx]:
			result.score += 1
		result.skill_events.append({"skill_id": str(pair.get("skill", "word_meaning")), "correct": true})
		_set_button_look(_left_buttons[left_idx], "correct")
		_set_button_look(_right_buttons[col_idx], "correct")
		_left_buttons[left_idx].disabled = true
		_right_buttons[col_idx].disabled = true
		_feedback_label.text = "✓ " + _t("FEEDBACK.CORRECT")
		_feedback_label.add_theme_color_override("font_color", PilotTheme.SUCCESS)
		var audio: Node = _audio()
		if audio != null:
			audio.play_correct()
		_selected_left = -1
		_update_progress()
		if _matched_count >= _pairs.size():
			_next_button.disabled = false
	else:
		_pair_first_try[left_idx] = false
		result.mistakes += 1
		result.skill_events.append({"skill_id": str(pair.get("skill", "word_meaning")), "correct": false})
		_feedback_label.text = "✗ " + _t("FEEDBACK.TRY_AGAIN")
		_feedback_label.add_theme_color_override("font_color", PilotTheme.ERROR)
		var audio2: Node = _audio()
		if audio2 != null:
			audio2.play_wrong()
		_set_button_look(_left_buttons[left_idx], "normal")
		_selected_left = -1


## Headless/test hook: match every pair correctly, then finish.
func simulate_match_all() -> bool:
	for i in _pairs.size():
		if _matched.has(i):
			continue
		_on_left(i)
		var right_value: String = str(_pairs[i].get("right", ""))
		_on_right(_right_order.find(right_value))
	if _matched_count >= _pairs.size():
		finish_game(result)
	return state == STATE_FINISHED
