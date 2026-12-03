class_name PictureChoiceActivity
extends BaseActivity
## Picture-choice type (pilot): "Which picture shows a cat?" — the prompt
## is on the frozen QuestionCard (show_prompt_only) and the options are
## real pictures as TextureButtons inside the card's options_parent().
## REAL ART ONLY: option images must be existing repo pictures
## (art/characters/pet_*.png, art/items/*.png); no drawn placeholders.
## Section items:
##   {"id", "text_key", "options": [{"image": "res://...", "label": "cat"}],
##    "correct_index": n, "skill"}
## The pictures are shuffled; the correct picture follows the shuffle.
## A wrong tap marks that picture wrong (red border + ✗), counts a
## mistake, and hides it so the player can try again — never blocked.


var _card: QuestionCard
var _progress_label: Label
var _feedback_label: Label
var _next_button: TextureButton
var _items: Array = []
var _index: int = 0
var _first_try: bool = true
var _answered: bool = false
var _display_options: Array = []
var _display_correct_index: int = -1
var _option_panels: Array = [] # PanelContainer per displayed option
var _option_buttons: Array = [] # TextureButton per displayed option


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
	_progress_label.text = "%d / %d" % [_index + 1, _items.size()]
	_feedback_label.text = ""
	_next_button.disabled = true
	_card.show_prompt_only(_t(str(item.get("text_key", ""))))
	var parent: Control = _card.options_parent()
	for c in parent.get_children():
		c.queue_free()
	_option_panels.clear()
	_option_buttons.clear()
	var options: Array = item.get("options", [])
	var shuffled: Array = BaseActivity.shuffle_options(options, int(item.get("correct_index", -1)))
	_display_options = shuffled[0]
	_display_correct_index = int(shuffled[1])
	var row: HBoxContainer = HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	parent.add_child(row)
	for i in _display_options.size():
		var opt: Dictionary = _display_options[i]
		var panel: PanelContainer = PanelContainer.new()
		panel.custom_minimum_size = Vector2(180, 180)
		panel.add_theme_stylebox_override("panel", ArtFactory.card_stylebox())
		row.add_child(panel)
		var tex: TextureRect = TextureRect.new()
		tex.texture = load(str(opt.get("image", "")))
		tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tex.set_anchors_preset(Control.PRESET_FULL_RECT)
		tex.mouse_filter = Control.MOUSE_FILTER_IGNORE
		panel.add_child(tex)
		var btn: TextureButton = TextureButton.new()
		btn.set_anchors_preset(Control.PRESET_FULL_RECT)
		btn.mouse_filter = Control.MOUSE_FILTER_STOP
		var idx: int = i
		btn.pressed.connect(func() -> void: _on_pick(idx))
		panel.add_child(btn)
		_option_panels.append(panel)
		_option_buttons.append(btn)


## Mark one picture's panel after a pick. The panel stays the drawn
## card art in every state (there is no drawn bordered-card variant to
## swap to); the feedback is the ✓/✗ glyph in the panel's top-right
## corner, in the PilotTheme feedback color, on top of the real
## picture — the same glyph the feedback label below already shows.
## States: "normal" (no glyph), "correct" (✓), "wrong" (✗).
func _panel_style(panel: PanelContainer, state: String) -> void:
	panel.add_theme_stylebox_override("panel", ArtFactory.card_stylebox())
	var glyph: Label = panel.get_node_or_null("FeedbackGlyph") as Label
	if glyph == null:
		glyph = Label.new()
		glyph.name = "FeedbackGlyph"
		glyph.add_theme_font_size_override("font_size", 64)
		glyph.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		glyph.vertical_alignment = VERTICAL_ALIGNMENT_TOP
		glyph.mouse_filter = Control.MOUSE_FILTER_IGNORE
		panel.add_child(glyph)
	if state == "correct":
		glyph.text = "✓"
		glyph.add_theme_color_override("font_color", PilotTheme.SUCCESS)
	elif state == "wrong":
		glyph.text = "✗"
		glyph.add_theme_color_override("font_color", PilotTheme.ERROR)
	else:
		glyph.text = ""


func _on_pick(idx: int) -> void:
	if state != STATE_RUNNING or _answered or idx < 0 or idx >= _display_options.size():
		return
	var item: Dictionary = _items[_index]
	result.attempts += 1
	if idx == _display_correct_index:
		_answered = true
		if _first_try:
			result.score += 1
		result.skill_events.append({"skill_id": str(item.get("skill", "word_meaning")), "correct": true})
		_panel_style(_option_panels[idx], "correct")
		var exp_key: String = str(item.get("explanation_key", ""))
		var exp: String = (" " + _t(exp_key)) if exp_key != "" else ""
		_feedback_label.text = "✓ " + _t("FEEDBACK.CORRECT") + exp
		_feedback_label.add_theme_color_override("font_color", PilotTheme.SUCCESS)
		var audio: Node = _audio()
		if audio != null:
			audio.play_correct()
		for b in _option_buttons:
			b.disabled = true
		_next_button.disabled = false
	else:
		_first_try = false
		result.mistakes += 1
		result.skill_events.append({"skill_id": str(item.get("skill", "word_meaning")), "correct": false})
		_panel_style(_option_panels[idx], "wrong")
		_feedback_label.text = "✗ " + _t("FEEDBACK.TRY_AGAIN")
		_feedback_label.add_theme_color_override("font_color", PilotTheme.ERROR)
		var audio2: Node = _audio()
		if audio2 != null:
			audio2.play_wrong()
		_option_buttons[idx].disabled = true


func _on_next() -> void:
	if state != STATE_RUNNING:
		return
	_index += 1
	_show_item()


## Headless/test hooks.
func simulate_pick_correct() -> bool:
	if _index >= _items.size() or _answered:
		return false
	_on_pick(_display_correct_index)
	return true


func simulate_pick_wrong() -> bool:
	if _index >= _items.size() or _answered:
		return false
	var wrong: int = 0
	if _display_correct_index == 0:
		wrong = 1
	if wrong >= _display_options.size():
		return false
	_on_pick(wrong)
	return true
