class_name PuzzleActivity
extends BaseActivity
## Puzzle drag-drop template (doc §5.1): match fraction pieces to the pie
## that shows the same fraction. Drag a chip onto a pie, or tap a chip
## then tap a pie (tap-tap fallback — easier for small hands).
## Stage 7 adds a second phase: after building 3/4, answer a follow-up
## question. Wrong drops never punish — the piece bounces back and NOVA
## encourages a retry.

class PieView:
	extends Control
	var filled: int = 1
	var total: int = 2
	var placed_piece: String = ""
	var highlight: bool = false

	func setup(p_filled: int, p_total: int) -> void:
		filled = p_filled
		total = p_total
		custom_minimum_size = Vector2(150, 150)
		queue_redraw()

	func _draw() -> void:
		var c: Vector2 = size * 0.5
		var r: float = minf(size.x, size.y) * 0.48
		# Whole pie background
		draw_circle(c, r, Color("ffffff"))
		# Filled slices
		for i in filled:
			var a0: float = -PI / 2.0 + TAU * float(i) / float(total)
			var a1: float = -PI / 2.0 + TAU * float(i + 1) / float(total)
			var pts: PackedVector2Array = PackedVector2Array([c])
			var steps: int = 12
			for s in steps + 1:
				var a: float = a0 + (a1 - a0) * float(s) / float(steps)
				pts.append(c + Vector2(cos(a), sin(a)) * r)
			draw_colored_polygon(pts, Color("f4a259"))
		# Slice dividers + outline
		for i in total:
			var a: float = -PI / 2.0 + TAU * float(i) / float(total)
			draw_line(c, c + Vector2(cos(a), sin(a)) * r, Color("16264f"), 3.0)
		draw_arc(c, r, 0, TAU, 32, Color("16264f"), 4.0)
		if highlight:
			draw_arc(c, r + 6, 0, TAU, 32, Color("ffd166"), 5.0)
		if placed_piece != "":
			var f: Font = ThemeDB.fallback_font
			draw_string(f, c + Vector2(0, r + 44), placed_piece, HORIZONTAL_ALIGNMENT_CENTER, 90, 30, Color("16264f"))


var _pairs: Array = []
var _followup: Dictionary = {}
var _phase: int = 1 # 1 = drag pieces, 2 = follow-up question
var _placed: int = 0
var _selected_chip: Button = null
var _chip_for_button: Dictionary = {}
var _target_for_index: Dictionary = {} # piece -> target PieView
var _drag_chip: String = ""
var _drag_ghost: Label = null
var _feedback_label: Label
var _hint_label: Label
var _progress_label: Label
var _targets_box: HBoxContainer
var _chips_box: HBoxContainer
var _followup_box: VBoxContainer
var _next_button: Button


func _build_ui() -> void:
	for child in get_children():
		child.queue_free()
	var content: Dictionary = stage.get("content", {})
	_pairs = content.get("pairs", [])
	_followup = content.get("followup", {})
	_phase = 1
	_placed = 0
	result.max_score = _pairs.size() + (1 if not _followup.is_empty() else 0)

	UiKit.bg(self, UiKit.COLOR_BG2)
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 28)
	margin.add_theme_constant_override("margin_right", 28)
	margin.add_theme_constant_override("margin_top", 24)
	margin.add_theme_constant_override("margin_bottom", 24)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 14)

	var top: HBoxContainer = UiKit.hbox(root, 10)
	var back_btn: Button = UiKit.button(top, "‹", 36, UiKit.COLOR_ACCENT)
	back_btn.custom_minimum_size = Vector2(76, 76)
	back_btn.pressed.connect(_on_exit)
	var obj: Label = UiKit.label(top, _t(str((stage.get("locale_keys", {}) as Dictionary).get("objective", ""))), 26, UiKit.COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_LEFT)
	obj.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	obj.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_progress_label = UiKit.label(top, "", 26, UiKit.COLOR_GOLD)

	var nova_row: HBoxContainer = UiKit.hbox(root, 12)
	var nova: CharacterArt = CharacterArt.new()
	nova.custom_minimum_size = Vector2(96, 96)
	nova.setup("nova")
	nova_row.add_child(nova)
	var inst: Label = UiKit.label(nova_row, _t(str((stage.get("locale_keys", {}) as Dictionary).get("instruction", ""))), 26, UiKit.COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_LEFT)
	inst.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	inst.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART

	_targets_box = UiKit.hbox(root, 14)
	_targets_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	for p in _pairs:
		var target: Dictionary = p.get("target", {})
		var pie: PieView = PieView.new()
		pie.setup(int(target.get("filled", 1)), int(target.get("total", 2)))
		pie.gui_input.connect(func(event: InputEvent) -> void: _on_target_input(pie, event))
		_targets_box.add_child(pie)
		_target_for_index[str(p.get("piece", ""))] = pie

	_chips_box = UiKit.hbox(root, 12)
	for p in _pairs:
		var piece: String = str(p.get("piece", ""))
		var chip: Button = UiKit.button(_chips_box, piece, 36, Color("2b4a7f"))
		chip.custom_minimum_size = Vector2(120, 100)
		chip.pressed.connect(func() -> void: _on_chip_tapped(chip))
		chip.button_down.connect(func() -> void: _on_chip_drag_start(piece))
		_chip_for_button[chip] = piece

	_feedback_label = UiKit.label(root, "", 28, UiKit.COLOR_GOLD)
	_feedback_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_hint_label = UiKit.label(root, "", 26, Color("bde0fe"))
	_hint_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_followup_box = UiKit.vbox(root, 12)
	_next_button = UiKit.button(root, _t("UI.NEXT"), 28, UiKit.COLOR_PRIMARY)
	_next_button.visible = false
	_next_button.pressed.connect(func() -> void: finish_game(result))
	_update_progress()


func _update_progress() -> void:
	_progress_label.text = "%d / %d" % [_placed, _pairs.size()]


func _on_chip_tapped(chip: Button) -> void:
	if state != STATE_RUNNING or _phase != 1:
		return
	if _selected_chip == chip:
		_selected_chip = null
		chip.add_theme_stylebox_override("normal", _chip_style(Color("2b4a7f")))
		return
	if _selected_chip is Button:
		_selected_chip.add_theme_stylebox_override("normal", _chip_style(Color("2b4a7f")))
	_selected_chip = chip
	chip.add_theme_stylebox_override("normal", _chip_style(UiKit.COLOR_GOLD))


func _chip_style(col: Color) -> StyleBoxFlat:
	var sb: StyleBoxFlat = StyleBoxFlat.new()
	sb.bg_color = col
	sb.set_corner_radius_all(20)
	sb.content_margin_left = 24
	sb.content_margin_right = 24
	sb.content_margin_top = 10
	sb.content_margin_bottom = 10
	return sb


func _on_chip_drag_start(piece: String) -> void:
	if state != STATE_RUNNING or _phase != 1:
		return
	_drag_chip = piece
	if _drag_ghost == null:
		_drag_ghost = Label.new()
		_drag_ghost.add_theme_font_size_override("font_size", 40)
		_drag_ghost.add_theme_color_override("font_color", UiKit.COLOR_TEXT_DARK)
		var bg: StyleBoxFlat = StyleBoxFlat.new()
		bg.bg_color = Color(1, 1, 1, 0.9)
		bg.set_corner_radius_all(16)
		_drag_ghost.add_theme_stylebox_override("normal", bg)
		add_child(_drag_ghost)
	_drag_ghost.text = " " + piece + " "
	_drag_ghost.visible = true
	_drag_ghost.position = get_global_mouse_position() - Vector2(40, 30)


func _input(event: InputEvent) -> void:
	if _drag_chip == "" or _drag_ghost == null:
		return
	if event is InputEventMouseMotion or event is InputEventScreenDrag:
		_drag_ghost.position = get_global_mouse_position() - Vector2(40, 30)
	elif event is InputEventMouseButton:
		var mb: InputEventMouseButton = event
		if mb.button_index == MOUSE_BUTTON_LEFT and not mb.pressed:
			_finish_drag()
	elif event is InputEventScreenTouch:
		var st: InputEventScreenTouch = event
		if not st.pressed:
			_finish_drag()


func _finish_drag() -> void:
	var piece: String = _drag_chip
	_drag_chip = ""
	if _drag_ghost != null:
		_drag_ghost.visible = false
	var pos: Vector2 = get_global_mouse_position()
	for key in _target_for_index.keys():
		var pie: PieView = _target_for_index[key]
		if pie.get_global_rect().has_point(pos):
			_try_place(piece, pie)
			return


func _on_target_input(pie: PieView, event: InputEvent) -> void:
	# Tap-tap: a selected chip + a tapped pie places the piece.
	if event is InputEventMouseButton:
		var mb: InputEventMouseButton = event
		if mb.button_index == MOUSE_BUTTON_LEFT and mb.pressed and _selected_chip is Button:
			var piece: String = str(_chip_for_button.get(_selected_chip, ""))
			_try_place(piece, pie)


func _try_place(piece: String, pie: PieView) -> void:
	if state != STATE_RUNNING or _phase != 1:
		return
	result.attempts += 1
	# Find which pair this pie belongs to.
	var correct_piece: String = ""
	for p in _pairs:
		if _target_for_index.get(str(p.get("piece", ""))) == pie:
			correct_piece = str(p.get("piece", ""))
			break
	if piece == correct_piece and pie.placed_piece == "":
		pie.placed_piece = piece
		pie.queue_redraw()
		_placed += 1
		result.score += 1
		result.skill_events.append({"skill_id": "fraction_recognition", "correct": true})
		_feedback_label.text = _t("FEEDBACK.CORRECT")
		_feedback_label.add_theme_color_override("font_color", Color("7bd389"))
		var audio: Node = _audio()
		if audio != null:
			audio.play_correct()
		# Remove the placed chip.
		for chip in _chip_for_button.keys():
			if str(_chip_for_button[chip]) == piece:
				chip.disabled = true
				chip.visible = false
		_selected_chip = null
		_update_progress()
		if _placed >= _pairs.size():
			_on_all_placed()
	else:
		result.mistakes += 1
		result.skill_events.append({"skill_id": "fraction_recognition", "correct": false})
		_feedback_label.text = _t("FEEDBACK.TRY_AGAIN")
		_feedback_label.add_theme_color_override("font_color", Color("ffd166"))
		_selected_chip = null
		for chip in _chip_for_button.keys():
			chip.add_theme_stylebox_override("normal", _chip_style(Color("2b4a7f")))
		var audio2: Node = _audio()
		if audio2 != null:
			audio2.play_wrong()


func _on_all_placed() -> void:
	if _followup.is_empty():
		finish_game(result)
		return
	_phase = 2
	_chips_box.visible = false
	UiKit.label(_followup_box, _t(str(_followup.get("text_key", ""))), 32, UiKit.COLOR_TEXT_LIGHT)
	var options: Array = _followup.get("options", [])
	for i in options.size():
		var b: Button = UiKit.button(_followup_box, str(options[i]), 30, Color("2b4a7f"))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var idx: int = i
		b.pressed.connect(func() -> void: _on_followup(idx, b))


func _on_followup(idx: int, btn: Button) -> void:
	if _phase != 2:
		return
	result.attempts += 1
	if idx == int(_followup.get("correct_index", -1)):
		result.score += 1
		result.skill_events.append({"skill_id": "fraction_multi_step", "correct": true})
		_feedback_label.text = _t("FEEDBACK.CORRECT")
		_feedback_label.add_theme_color_override("font_color", Color("7bd389"))
		var audio: Node = _audio()
		if audio != null:
			audio.play_correct()
		_phase = 3
		_next_button.visible = true
		for child in _followup_box.get_children():
			if child is Button:
				child.disabled = true
	else:
		result.mistakes += 1
		result.skill_events.append({"skill_id": "fraction_multi_step", "correct": false})
		_feedback_label.text = _t("FEEDBACK.TRY_AGAIN")
		btn.disabled = true
		var audio2: Node = _audio()
		if audio2 != null:
			audio2.play_wrong()


## Headless/test hook: drives the same placement logic as a real drag.
func simulate_drop(piece: String, target_piece: String) -> bool:
	var pie: PieView = _target_for_index.get(target_piece, null)
	if pie == null:
		return false
	var before: int = _placed
	_try_place(piece, pie)
	return _placed > before


func _on_exit() -> void:
	result.completion_state = "abandoned"
	finish_game(result)
