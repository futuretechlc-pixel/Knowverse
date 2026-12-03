class_name CardQuestionActivity
extends BaseActivity
## Shared QuestionCard driver for the pilot's single-question types
## (true/false, fill-the-gap, timed round, and the quiz section inside a
## mixed stage). One item at a time: prompt + options on the frozen
## QuestionCard, Hint / Next buttons, first-try scoring, gentle retry.
## A wrong answer marks the option red with ✗, counts a mistake, and
## after a short beat the question is shown again WITHOUT the wrong
## option — the player is never blocked. All colors come from
## PilotTheme only; the card supplies the green/red ✓/✗ feedback.
##
## Subclasses only override what differs:
##   _load_items(section) — which list holds this type's items
##   _options_for(item) / _correct_value(item) — how options are built
##   _timed — true for the timed round (per-question countdown)

var _card: QuestionCard
var _progress_label: Label
var _prompt_label: Label
var _hint_label: Label
var _explain_label: Label
var _timer_label: Label
var _next_button: TextureButton
var _hint_button: TextureButton
var _retry_timer: Timer

var _items: Array = []
var _index: int = 0
var _first_try: bool = true
var _excluded: Array = [] # option values already tried wrong on this item
var _answered: bool = false
var _hint_used_this_item: bool = false
var _display_options: Array = []
var _display_correct_index: int = -1
var _timer_mode: String = "" # "retry" | "advance" | ""

var _timed: bool = false
var _seconds_per_question: float = 0.0
var _time_left: float = 0.0


## The section this activity plays: config["section"] when the mixed
## runner drives it, else the stage's first section, else the content.
func _section() -> Dictionary:
	if config.has("section") and config["section"] is Dictionary:
		return config["section"]
	var content: Dictionary = stage.get("content", {})
	if content.has("sections"):
		var secs: Array = content["sections"]
		if not secs.is_empty():
			return secs[0]
	return content


func _load_items(section: Dictionary) -> Array:
	return section.get("questions", section.get("items", []))


func _build_ui() -> void:
	for child in get_children():
		child.queue_free()
	_items = _load_items(_section())
	_index = 0
	_first_try = true
	_excluded = []
	_answered = false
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

	_prompt_label = Label.new()
	_prompt_label.text = _t(str(_section().get("prompt_key", "")))
	_prompt_label.add_theme_font_size_override("font_size", 26)
	_prompt_label.add_theme_color_override("font_color", PilotTheme.accent_for("language"))
	_prompt_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	root.add_child(_prompt_label)

	_timer_label = Label.new()
	_timer_label.add_theme_font_size_override("font_size", 30)
	_timer_label.add_theme_color_override("font_color", PilotTheme.INK)
	_timer_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_timer_label.visible = _timed
	root.add_child(_timer_label)

	_card = QuestionCard.new()
	_card.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(_card)
	_card.answered.connect(_on_card_answered)

	_hint_label = Label.new()
	_hint_label.add_theme_font_size_override("font_size", 24)
	_hint_label.add_theme_color_override("font_color", PilotTheme.INK)
	_hint_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	root.add_child(_hint_label)
	_explain_label = Label.new()
	_explain_label.add_theme_font_size_override("font_size", 26)
	_explain_label.add_theme_color_override("font_color", PilotTheme.INK)
	_explain_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	root.add_child(_explain_label)

	var bottom: HBoxContainer = HBoxContainer.new()
	bottom.add_theme_constant_override("separation", 12)
	root.add_child(bottom)
	_hint_button = _make_button(bottom, _t("UI.HINT"), false)
	_hint_button.pressed.connect(_on_hint)
	_next_button = _make_button(bottom, _t("UI.NEXT"), true)
	_next_button.disabled = true
	_next_button.pressed.connect(_on_next)

	_retry_timer = Timer.new()
	_retry_timer.one_shot = true
	_retry_timer.wait_time = 1.2
	add_child(_retry_timer)
	_retry_timer.timeout.connect(_on_retry_timeout)

	_show_item()


## Drawn option control: the primary action is the drawn "primary"
## TextureButton, the hint the drawn "secondary" one — same pattern
## as the QuestionCard options. No code-drawn styling here.
func _make_button(parent: Control, text: String, primary: bool) -> TextureButton:
	var b: TextureButton = ArtFactory.texture_button(
		parent, "primary" if primary else "secondary", text, 28, Vector2(0, 64)
	)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return b


func _item_text(item: Dictionary) -> String:
	return _t(str(item.get("text_key", "")))


func _options_for(item: Dictionary) -> Array:
	return item.get("options", [])


func _correct_value(item: Dictionary) -> Variant:
	var options: Array = _options_for(item)
	var ci: int = int(item.get("correct_index", -1))
	if ci < 0 or ci >= options.size():
		return null
	return options[ci]


func _item_skill(item: Dictionary) -> String:
	var skills: Array = _skills()
	return str(item.get("skill", skills[0] if not skills.is_empty() else "language"))


func _show_item() -> void:
	if _index >= _items.size():
		finish_game(result)
		return
	_first_try = true
	_excluded = []
	_answered = false
	_hint_used_this_item = false
	_progress_label.text = "%d / %d" % [_index + 1, _items.size()]
	_hint_label.text = ""
	_explain_label.text = ""
	_next_button.disabled = true
	_hint_button.disabled = str(_items[_index].get("hint_key", "")) == ""
	_present_item(_items[_index])


func _present_item(item: Dictionary) -> void:
	var options: Array = _options_for(item)
	var correct: Variant = _correct_value(item)
	_display_options = []
	for o in options:
		if not _excluded.has(str(o)):
			_display_options.append(o)
	var shuffled: Array = BaseActivity.shuffle_options(_display_options, _display_options.find(correct))
	_display_options = shuffled[0]
	_display_correct_index = int(shuffled[1])
	_card.show_question(_item_text(item), _display_options, _display_correct_index)
	if _timed:
		_time_left = _seconds_per_question
		_update_timer_label()


func _update_timer_label() -> void:
	if not _timed:
		return
	_timer_label.text = "%s: %d" % [_t("UI.TIME_LEFT"), maxi(0, int(ceil(_time_left)))]
	_timer_label.add_theme_color_override("font_color", PilotTheme.ERROR if _time_left <= 5.0 else PilotTheme.INK)


func _process(delta: float) -> void:
	if not _timed or state != STATE_RUNNING or _answered:
		return
	if _time_left > 0.0:
		_time_left -= delta
		_update_timer_label()
		if _time_left <= 0.0:
			_on_timeout()


func _on_card_answered(correct: bool, chosen_index: int) -> void:
	if state != STATE_RUNNING or _answered:
		return
	var item: Dictionary = _items[_index]
	result.attempts += 1
	if correct:
		_answered = true
		if _first_try:
			result.score += 1
		_record_skill(item, true)
		var exp_key: String = str(item.get("explanation_key", ""))
		var exp: String = (" " + _t(exp_key)) if exp_key != "" else ""
		_explain_label.text = _t("FEEDBACK.CORRECT") + exp
		_explain_label.add_theme_color_override("font_color", PilotTheme.SUCCESS)
		var audio: Node = _audio()
		if audio != null:
			audio.play_correct()
		_next_button.disabled = false
	else:
		_first_try = false
		result.mistakes += 1
		_record_skill(item, false)
		_explain_label.text = _t("FEEDBACK.TRY_AGAIN")
		_explain_label.add_theme_color_override("font_color", PilotTheme.ERROR)
		var audio2: Node = _audio()
		if audio2 != null:
			audio2.play_wrong()
		if chosen_index >= 0 and chosen_index < _display_options.size():
			_excluded.append(str(_display_options[chosen_index]))
		_timer_mode = "retry"
		_retry_timer.start()


func _on_timeout() -> void:
	if state != STATE_RUNNING or _answered:
		return
	_answered = true
	_first_try = false
	result.attempts += 1
	result.mistakes += 1
	_record_skill(_items[_index], false)
	_explain_label.text = _t("UI.TIME_UP")
	_explain_label.add_theme_color_override("font_color", PilotTheme.ERROR)
	var audio: Node = _audio()
	if audio != null:
		audio.play_wrong()
	_timer_mode = "advance"
	_retry_timer.start()


func _on_retry_timeout() -> void:
	if state != STATE_RUNNING:
		return
	if _timer_mode == "retry":
		_timer_mode = ""
		if not _answered and _index < _items.size():
			_present_item(_items[_index])
	elif _timer_mode == "advance":
		_timer_mode = ""
		_on_next()


func _record_skill(item: Dictionary, correct: bool) -> void:
	result.skill_events.append({"skill_id": _item_skill(item), "correct": correct})


func _on_hint() -> void:
	if _answered or state != STATE_RUNNING or _index >= _items.size():
		return
	var hint_key: String = str(_items[_index].get("hint_key", ""))
	if hint_key == "":
		return
	if not _hint_used_this_item:
		result.hints_used += 1
		_hint_used_this_item = true
	_hint_label.text = _t("UI.HINT") + ": " + _t(hint_key)
	var audio: Node = _audio()
	if audio != null:
		audio.play_hint()


func _on_next() -> void:
	if state != STATE_RUNNING:
		return
	_index += 1
	_show_item()


## Headless/test hooks: drive the same handlers a real tap would reach.
func simulate_answer_correct() -> bool:
	if _index >= _items.size() or _answered:
		return false
	_on_card_answered(true, _display_correct_index)
	return true


func simulate_answer_wrong() -> bool:
	if _index >= _items.size() or _answered:
		return false
	var wrong: int = 0
	if _display_correct_index == 0:
		wrong = 1
	if wrong >= _display_options.size():
		return false
	_on_card_answered(false, wrong)
	return true


func simulate_timeout() -> bool:
	if not _timed or _index >= _items.size() or _answered:
		return false
	_on_timeout()
	return true
