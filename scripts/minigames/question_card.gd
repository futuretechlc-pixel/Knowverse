class_name QuestionCard
extends PanelContainer
## Shared pilot question card: solid opaque card, large readable text,
## neutral equal option controls, green/red feedback WITH a ✓/✗ glyph.
## Never text over art — the card is always the opaque drawn white card
## (ArtFactory.card_stylebox()), and every option is the same drawn
## "secondary" TextureButton, so no option is ever color-coded before
## the answer. Feedback swaps the chosen control to the drawn green/red
## art and prefixes it with ✓/✗; the correct option is also revealed
## when the pick was wrong.
## No code-drawn chrome here by project rule (verify §11): the panel is
## the drawn card texture and the options are drawn TextureButtons.
## PUBLIC API IS FROZEN for the pilot: do not rename/remove signals or
## functions; the question-type activities depend on them.
## Font sizes: prompt 26px, options 24px. The design viewport is
## 720x1280 with canvas_items stretch, so these are design-resolution
## px; at 96 dpi, pt = px * 72/96, i.e. prompt 26px = 19.5pt and
## options 24px = 18pt — inside the required 18-20pt band.

signal answered(correct: bool, chosen_index: int)

const PROMPT_FONT_SIZE: int = 26
const OPTION_FONT_SIZE: int = 24
# Feedback explanation matches the option size (24px = 18pt).
const FEEDBACK_FONT_SIZE: int = 24
# Label ink on the drawn green/red art: white fails AA on those bright
# textures (2.85:1 / 3.16:1), black passes (7.37:1 on correct, 6.65:1
# on wrong, measured on the sampled texture mid-tones).
const FEEDBACK_LABEL_COLOR: Color = Color("000000")

var correct_index: int = -1
var chosen_index: int = -1
var _answered: bool = false
var _feedback_shown: bool = false
var _prompt_label: Label
var _feedback_label: Label
var _options_box: VBoxContainer
var _option_buttons: Array = []


func _ready() -> void:
	add_theme_stylebox_override("panel", ArtFactory.card_stylebox())
	var margin: MarginContainer = MarginContainer.new()
	margin.add_theme_constant_override("margin_left", 24)
	margin.add_theme_constant_override("margin_right", 24)
	margin.add_theme_constant_override("margin_top", 20)
	margin.add_theme_constant_override("margin_bottom", 20)
	add_child(margin)
	var root: VBoxContainer = VBoxContainer.new()
	root.add_theme_constant_override("separation", 14)
	margin.add_child(root)
	_prompt_label = Label.new()
	_prompt_label.add_theme_font_size_override("font_size", PROMPT_FONT_SIZE)
	_prompt_label.add_theme_color_override("font_color", PilotTheme.INK)
	_prompt_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	root.add_child(_prompt_label)
	_options_box = VBoxContainer.new()
	_options_box.add_theme_constant_override("separation", 12)
	root.add_child(_options_box)
	_feedback_label = Label.new()
	_feedback_label.add_theme_font_size_override("font_size", FEEDBACK_FONT_SIZE)
	_feedback_label.add_theme_color_override("font_color", PilotTheme.INK)
	_feedback_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	root.add_child(_feedback_label)


## Show a prompt with neutral equal option controls.
func show_question(text: String, options: Array, p_correct_index: int) -> void:
	correct_index = p_correct_index
	chosen_index = -1
	_answered = false
	_feedback_shown = false
	_prompt_label.text = text
	_feedback_label.text = ""
	_feedback_label.add_theme_color_override("font_color", PilotTheme.INK)
	for b in _option_buttons:
		b.queue_free()
	_option_buttons.clear()
	for i in options.size():
		var b: TextureButton = ArtFactory.texture_button(
			_options_box, "secondary", str(options[i]), OPTION_FONT_SIZE, Vector2(0, 64)
		)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var idx: int = i
		b.pressed.connect(func() -> void: _on_option(idx))
		_option_buttons.append(b)


## Prompt only; the activity builds its own option UI under the card via
## options_parent(). Use for match_pairs / order_sequence / fill_gap.
func show_prompt_only(text: String) -> void:
	correct_index = -1
	chosen_index = -1
	_answered = false
	_feedback_shown = false
	_prompt_label.text = text
	_feedback_label.text = ""
	_feedback_label.add_theme_color_override("font_color", PilotTheme.INK)
	for b in _option_buttons:
		b.queue_free()
	_option_buttons.clear()


## Parent an activity may add custom option controls to.
func options_parent() -> Control:
	return _options_box


func _on_option(idx: int) -> void:
	if _answered:
		return
	_answered = true
	chosen_index = idx
	var correct: bool = idx == correct_index
	show_feedback(correct, "")
	answered.emit(correct, idx)


## Color the chosen control green/red with a ✓/✗ glyph; show explanation.
## A wrong pick also reveals the correct option in green with a ✓.
func show_feedback(correct: bool, explanation: String) -> void:
	_answered = true
	if not _feedback_shown:
		_feedback_shown = true
		for i in _option_buttons.size():
			var b: TextureButton = _option_buttons[i]
			b.disabled = true
			if i == chosen_index:
				_mark_option(b, correct)
			elif not correct and i == correct_index:
				_mark_option(b, true)
		# VFX: correct = star burst at the chosen option + gentle card
		# pop; wrong = short gentle card shake. Fires once per question
		# (guarded by _feedback_shown, same as the colour marking).
		if correct:
			PilotFx.pop(self)
			var origin: Vector2 = size * 0.5
			if chosen_index >= 0 and chosen_index < _option_buttons.size():
				var chosen: TextureButton = _option_buttons[chosen_index]
				origin = make_canvas_position_local(chosen.get_global_rect().get_center())
			PilotFx.burst_at(self, PilotFx.STAR_TEXTURE, 18, origin, 70.0, 0.07)
		else:
			PilotFx.shake(self)
	if explanation != "":
		_feedback_label.text = ("%s %s" % ["✓" if correct else "✗", explanation])
		_feedback_label.add_theme_color_override(
			"font_color", PilotTheme.SUCCESS if correct else PilotTheme.ERROR
		)


func _mark_option(b: TextureButton, correct: bool) -> void:
	ArtFactory.set_button_state(b, "correct" if correct else "wrong")
	ArtFactory.set_button_label_color(b, FEEDBACK_LABEL_COLOR)
	ArtFactory.set_button_text(b, ("%s %s" % ["✓" if correct else "✗", ArtFactory.get_button_text(b)]))


func clear() -> void:
	_prompt_label.text = ""
	_feedback_label.text = ""
	_feedback_label.add_theme_color_override("font_color", PilotTheme.INK)
	for b in _option_buttons:
		b.queue_free()
	_option_buttons.clear()
	correct_index = -1
	chosen_index = -1
	_answered = false
	_feedback_shown = false
