class_name OrderSequenceActivity
extends BaseActivity
## Order-sequence type (pilot): tokens (words of a sentence, or letters
## of a word) shown shuffled on the QuestionCard; the player taps them
## in the right order to build the answer. A wrong tap counts a mistake
## and the token stays available — never blocked. Section items:
##   {"id", "text_key", "tokens": ["The", "cat", "sat"], "skill"}
## Tokens are stored in the CORRECT order in the data; the activity
## shuffles them for display. One point per item, scored only when the
## item is completed first-try.


var _card: QuestionCard
var _progress_label: Label
var _answer_label: Label
var _feedback_label: Label
var _next_button: TextureButton
var _items: Array = []
var _index: int = 0
var _first_try: bool = true
var _answered: bool = false
var _tokens: Array = [] # correct order for the current item
var _shuffled_tokens: Array = []
var _built: Array = []
var _token_buttons: Array = []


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
	_items = _section().get("items", [])
	_index = 0
	result.max_score = _items.size()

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

	_feedback_label = Label.new()
	_feedback_label.add_theme_font_size_override("font_size", 26)
	_feedback_label.add_theme_color_override("font_color", PilotTheme.INK)
	_feedback_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	root.add_child(_feedback_label)

	_next_button = ArtFactory.texture_button(root, "primary", _t("UI.NEXT"), 28, Vector2(0, 64))
	_next_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_next_button.disabled = true
	_next_button.pressed.connect(_on_next)

	_show_item()


func _show_item() -> void:
	if _index >= _items.size():
		finish_game(result)
		return
	var item: Dictionary = _items[_index]
	_first_try = true
	_answered = false
	_tokens = (item.get("tokens", []) as Array).duplicate()
	_built = []
	_progress_label.text = "%d / %d" % [_index + 1, _items.size()]
	_feedback_label.text = ""
	_next_button.disabled = true
	_card.show_prompt_only(_t(str(item.get("text_key", ""))))
	var parent: Control = _card.options_parent()
	for c in parent.get_children():
		c.queue_free()
	_token_buttons.clear()
	_answer_label = Label.new()
	_answer_label.add_theme_font_size_override("font_size", 30)
	_answer_label.add_theme_color_override("font_color", PilotTheme.INK)
	_answer_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_answer_label.custom_minimum_size = Vector2(0, 44)
	parent.add_child(_answer_label)
	_update_answer_label()
	var shuffled: Array = BaseActivity.shuffle_options(_tokens, 0)
	_shuffled_tokens = shuffled[0]
	var grid: GridContainer = GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	parent.add_child(grid)
	for i in _shuffled_tokens.size():
		var b: TextureButton = ArtFactory.texture_button(grid, "secondary", str(_shuffled_tokens[i]), 26, Vector2(0, 64))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var idx: int = i
		b.pressed.connect(func() -> void: _on_token(idx))
		_token_buttons.append(b)


## Swap a token between drawn states: "normal" (drawn secondary, light
## label) and "correct" (drawn green art, dark label — white fails AA
## on the bright art). No per-token wrong state: a wrong tap leaves the
## token available, exactly as before.
func _set_token_look(b: TextureButton, state: String) -> void:
	ArtFactory.set_button_state(b, state)
	if state == "correct":
		ArtFactory.set_button_label_color(b, PilotTheme.INK)
	else:
		ArtFactory.set_button_label_color(b, PilotTheme.CARD_BG)


func _update_answer_label() -> void:
	_answer_label.text = " ".join(_built) if not _built.is_empty() else "…"


func _on_token(idx: int) -> void:
	if state != STATE_RUNNING or _answered or idx < 0 or idx >= _shuffled_tokens.size():
		return
	var token: String = str(_shuffled_tokens[idx])
	var expected: String = str(_tokens[_built.size()])
	result.attempts += 1
	if token == expected:
		_built.append(token)
		_token_buttons[idx].disabled = true
		_set_token_look(_token_buttons[idx], "correct")
		_update_answer_label()
		if _built.size() >= _tokens.size():
			_answered = true
			var item: Dictionary = _items[_index]
			if _first_try:
				result.score += 1
			result.skill_events.append({"skill_id": str(item.get("skill", "sentence_building")), "correct": true})
			var exp_key: String = str(item.get("explanation_key", ""))
			var exp: String = (" " + _t(exp_key)) if exp_key != "" else ""
			_feedback_label.text = "✓ " + _t("FEEDBACK.CORRECT") + exp
			_feedback_label.add_theme_color_override("font_color", PilotTheme.SUCCESS)
			var audio: Node = _audio()
			if audio != null:
				audio.play_correct()
			_next_button.disabled = false
	else:
		_first_try = false
		result.mistakes += 1
		result.skill_events.append({"skill_id": str(_items[_index].get("skill", "sentence_building")), "correct": false})
		_feedback_label.text = "✗ " + _t("FEEDBACK.TRY_AGAIN")
		_feedback_label.add_theme_color_override("font_color", PilotTheme.ERROR)
		var audio2: Node = _audio()
		if audio2 != null:
			audio2.play_wrong()


func _on_next() -> void:
	if state != STATE_RUNNING:
		return
	_index += 1
	_show_item()


## Headless/test hook: solve every item by tapping tokens in order.
func simulate_solve_all() -> bool:
	while _index < _items.size():
		if _answered:
			_on_next()
			continue
		var expected: String = str(_tokens[_built.size()])
		_on_token(_shuffled_tokens.find(expected))
	return state == STATE_FINISHED
