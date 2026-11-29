class_name QuizActivity
extends BaseActivity
## Quiz template (doc §5.1): read, choose, get an explanation, continue.
## Gentle by design: a wrong answer never punishes — the option is marked,
## NOVA encourages, and the player retries. Score counts FIRST-TRY correct
## answers, so hints and retries lower stars but never block progress.
## Stage 10 (guardian) shows the Number Guardian with an HP bar: each
## first-try correct answer damages the Guardian.

var _questions: Array = []
var _q_index: int = 0
var _first_try: Array = [] # bool per question
var _answered: bool = false
var _hint_used_this_q: bool = false
var _guardian_mode: bool = false
var _guardian_hp: int = 6

var _objective_label: Label
var _progress_label: Label
var _question_label: Label
var _feedback_label: Label
var _hint_label: Label
var _options_box: VBoxContainer
var _option_buttons: Array = []
var _next_button: Button
var _hint_button: Button
var _guardian_bar: ProgressBar
var _guardian_art: CharacterArt


func _build_ui() -> void:
	for child in get_children():
		child.queue_free()
	_questions = (stage.get("content", {}) as Dictionary).get("questions", [])
	_guardian_mode = int(stage.get("sequence_number", 0)) == 10
	_guardian_hp = _questions.size()
	_q_index = 0
	_first_try = []
	for i in _questions.size():
		_first_try.append(true)
	result.max_score = _questions.size()

	UiKit.bg(self, UiKit.COLOR_BG2)
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 28)
	margin.add_theme_constant_override("margin_right", 28)
	margin.add_theme_constant_override("margin_top", 24)
	margin.add_theme_constant_override("margin_bottom", 24)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 14)

	# Top bar: back / progress / pause
	var top: HBoxContainer = UiKit.hbox(root, 10)
	var back_btn: Button = UiKit.button(top, "‹", 36, UiKit.COLOR_ACCENT)
	back_btn.custom_minimum_size = Vector2(76, 76)
	back_btn.pressed.connect(_on_exit)
	_objective_label = UiKit.label(top, _t(str((stage.get("locale_keys", {}) as Dictionary).get("objective", ""))), 26, UiKit.COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_LEFT)
	_objective_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_objective_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_progress_label = UiKit.label(top, "", 26, UiKit.COLOR_GOLD)
	var pause_btn: Button = UiKit.button(top, "II", 28, UiKit.COLOR_ACCENT)
	pause_btn.custom_minimum_size = Vector2(76, 76)
	pause_btn.pressed.connect(_on_pause_pressed)

	if _guardian_mode:
		var guard_row: HBoxContainer = UiKit.hbox(root, 12)
		_guardian_art = CharacterArt.new()
		_guardian_art.custom_minimum_size = Vector2(120, 120)
		_guardian_art.setup("guardian")
		guard_row.add_child(_guardian_art)
		var guard_col: VBoxContainer = UiKit.vbox(guard_row, 4)
		guard_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		UiKit.label(guard_col, _t("STAGE.MATH.R1.S10.GUARDIAN"), 30, UiKit.COLOR_GOLD)
		_guardian_bar = ProgressBar.new()
		_guardian_bar.min_value = 0
		_guardian_bar.max_value = _questions.size()
		_guardian_bar.value = _questions.size()
		_guardian_bar.custom_minimum_size = Vector2(200, 30)
		_guardian_bar.show_percentage = false
		guard_col.add_child(_guardian_bar)
	else:
		var nova_row: HBoxContainer = UiKit.hbox(root, 12)
		var nova: CharacterArt = CharacterArt.new()
		nova.custom_minimum_size = Vector2(96, 96)
		nova.setup("nova")
		nova_row.add_child(nova)
		var nova_text: Label = UiKit.label(nova_row, _t(str((stage.get("locale_keys", {}) as Dictionary).get("instruction", ""))), 26, UiKit.COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_LEFT)
		nova_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		nova_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART

	_question_label = UiKit.label(root, "", 34, UiKit.COLOR_TEXT_LIGHT)
	_question_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_options_box = UiKit.vbox(root, 12)
	_options_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_feedback_label = UiKit.label(root, "", 28, UiKit.COLOR_GOLD)
	_feedback_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_hint_label = UiKit.label(root, "", 26, Color("bde0fe"))
	_hint_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var bottom: HBoxContainer = UiKit.hbox(root, 12)
	_hint_button = UiKit.button(bottom, _t("UI.HINT"), 26, UiKit.COLOR_ACCENT)
	_hint_button.pressed.connect(_on_hint)
	_next_button = UiKit.button(bottom, _t("UI.NEXT"), 28, UiKit.COLOR_PRIMARY)
	_next_button.disabled = true
	_next_button.pressed.connect(_on_next)
	_show_question()


func _show_question() -> void:
	if _q_index >= _questions.size():
		_finish()
		return
	var q: Dictionary = _questions[_q_index]
	_answered = false
	_hint_used_this_q = false
	_progress_label.text = "%d / %d" % [_q_index + 1, _questions.size()]
	_question_label.text = _t(str(q.get("text_key", "")))
	_feedback_label.text = ""
	_hint_label.text = ""
	_next_button.disabled = true
	for b in _option_buttons:
		b.queue_free()
	_option_buttons.clear()
	var options: Array = q.get("options", [])
	for i in options.size():
		var b: Button = UiKit.button(_options_box, str(options[i]), 30, Color("2b4a7f"))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var idx: int = i
		b.pressed.connect(func() -> void: _on_option(idx))
		_option_buttons.append(b)


func _on_option(idx: int) -> void:
	if _answered or state != STATE_RUNNING:
		return
	var q: Dictionary = _questions[_q_index]
	result.attempts += 1
	if idx == int(q.get("correct_index", -1)):
		_answered = true
		if _first_try[_q_index]:
			result.score += 1
		_record_skill(q, true)
		_feedback_label.text = _t("FEEDBACK.CORRECT")
		_feedback_label.add_theme_color_override("font_color", Color("7bd389"))
		_option_buttons[idx].add_theme_stylebox_override("normal", _opt_style(UiKit.COLOR_GOOD))
		var audio: Node = _audio()
		if audio != null:
			audio.play_correct()
		if _guardian_mode and _first_try[_q_index]:
			_guardian_hp = maxi(0, _guardian_hp - 1)
			_guardian_bar.value = _guardian_hp
		var exp_key: String = str(q.get("explanation_key", ""))
		if exp_key != "":
			_hint_label.text = _t(exp_key)
		_next_button.disabled = false
		for b in _option_buttons:
			b.disabled = true
	else:
		# Gentle retry: mark the wrong option, encourage, allow another try.
		_first_try[_q_index] = false
		result.mistakes += 1
		_record_skill(q, false)
		_feedback_label.text = _t("FEEDBACK.TRY_AGAIN")
		_feedback_label.add_theme_color_override("font_color", Color("ffd166"))
		_option_buttons[idx].disabled = true
		_option_buttons[idx].add_theme_stylebox_override("disabled", _opt_style(UiKit.COLOR_SOFT_BAD))
		var audio2: Node = _audio()
		if audio2 != null:
			audio2.play_wrong()


func _opt_style(col: Color) -> StyleBoxFlat:
	var sb: StyleBoxFlat = StyleBoxFlat.new()
	sb.bg_color = col
	sb.set_corner_radius_all(20)
	sb.content_margin_left = 24
	sb.content_margin_right = 24
	sb.content_margin_top = 10
	sb.content_margin_bottom = 10
	return sb


func _record_skill(q: Dictionary, correct: bool) -> void:
	var skills: Array = _skills()
	var skill_id: String = str(q.get("skill", skills[0] if not skills.is_empty() else "number_sense"))
	result.skill_events.append({"skill_id": skill_id, "correct": correct})


func _on_hint() -> void:
	if _answered or state != STATE_RUNNING:
		return
	var q: Dictionary = _questions[_q_index]
	var hint_key: String = str(q.get("hint_key", ""))
	if hint_key == "":
		return
	if not _hint_used_this_q:
		result.hints_used += 1
		_hint_used_this_q = true
	_hint_label.text = _t("UI.HINT") + ": " + _t(hint_key)
	var audio: Node = _audio()
	if audio != null:
		audio.play_hint()


func _on_next() -> void:
	_q_index += 1
	_show_question()


func _finish() -> void:
	finish_game(result)


func _on_pause_pressed() -> void:
	if state == STATE_RUNNING:
		pause_game()
		_feedback_label.text = _t("UI.PAUSED")
	elif state == STATE_PAUSED:
		resume_game()
		_feedback_label.text = ""


func _on_exit() -> void:
	result.completion_state = "abandoned"
	finish_game(result)
