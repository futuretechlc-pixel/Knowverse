class_name NumberRunActivity
extends BaseActivity
## Number Run template (doc §5.1 platformer-lite): move the Explorer
## left/right, collect numbers that match the rule, avoid the rest.
## No fail state, no timer pressure for core progress: a wrong collect
## costs a heart (feedback only) and the run simply ends with fewer stars.
## Items spawn in the fixed order from the stage data (deterministic —
## the same stage always plays the same sequence, good for classrooms).
## v1.1: move buttons are drawn icons, hearts are drawn images, falling
## number tiles are drawn discs with a text label — no code-drawn shapes.

const FALL_SPEED: float = 260.0
const SPAWN_INTERVAL: float = 1.1
var _fall_speed: float = 260.0

var _rule: String = "even"
var _rule_key: String = ""
var _items: Array = []
var _need_correct: int = 1
var _spawn_index: int = 0
var _spawn_timer: float = 0.0
var _good_total: int = 0
var _good_collected: int = 0
var _hearts: int = 3
var _player_x: float = 360.0
var _falling: Array = [] # [{"node": Control, "value": int, "good": bool}]
var _running: bool = false

var _play_area: Control
var _player: CharacterArt
var _score_label: Label
var _hearts_row: HBoxContainer
var _feedback_label: Label
var _left_btn: TextureButton
var _right_btn: TextureButton


func _build_ui() -> void:
	for child in get_children():
		child.queue_free()
	var content: Dictionary = stage.get("content", {})
	_rule = str(content.get("rule", "even"))
	# Difficulty scaling by age band (doc §5.4): older players get faster falls.
	var save_node: Node = get_node_or_null("/root/SaveService")
	var age_factor: float = 1.0
	if save_node != null:
		age_factor = {"7_9": 1.0, "10_12": 1.15, "13_14": 1.3}.get(str(save_node.age_band), 1.0)
	_fall_speed = float((stage.get("mechanic", {}) as Dictionary).get("fall_speed_base", FALL_SPEED)) * age_factor
	_rule_key = str(content.get("rule_key", ""))
	_items = content.get("items", []).duplicate()
	_need_correct = int(content.get("need_correct", 1))
	_spawn_index = 0
	_spawn_timer = 0.0
	_good_collected = 0
	_hearts = 3
	_falling = []
	_good_total = 0
	for it in _items:
		if _matches(int(it)):
			_good_total += 1
	result.max_score = _good_total

	ArtFactory.background(self, str(stage.get("region_id", "forest")))
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 28)
	margin.add_theme_constant_override("margin_right", 28)
	margin.add_theme_constant_override("margin_top", 24)
	margin.add_theme_constant_override("margin_bottom", 24)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 10)

	var top: HBoxContainer = UiKit.hbox(root, 10)
	var back_btn: TextureButton = ArtFactory.icon_button(top, "back", Vector2(76, 76))
	back_btn.pressed.connect(_on_exit)
	var obj: Label = UiKit.label(top, _t(str((stage.get("locale_keys", {}) as Dictionary).get("objective", ""))), 26, UiKit.COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_LEFT)
	obj.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	obj.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_hearts_row = ArtFactory.hearts_row(top, _hearts, 44)

	# Rule banner
	var rule_card: PanelContainer = UiKit.card(root)
	var rule_label: Label = UiKit.label(rule_card, _t(_rule_key), 30, UiKit.COLOR_TEXT_DARK)
	rule_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART

	# Play area (drawn forest background, no code-drawn ground)
	_play_area = Control.new()
	_play_area.custom_minimum_size = Vector2(664, 560)
	_play_area.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_play_area.clip_contents = true
	var area_bg: TextureRect = TextureRect.new()
	var area_bg_path: String = "res://art/backgrounds/bg_forest.png"
	var region_bg_path: String = "res://art/backgrounds/bg_%s.png" % str(stage.get("region_id", "forest"))
	if ResourceLoader.exists(region_bg_path):
		area_bg_path = region_bg_path
	area_bg.texture = ArtFactory.texture(area_bg_path)
	area_bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	area_bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	area_bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	area_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_play_area.add_child(area_bg)
	_player = CharacterArt.new()
	_player.custom_minimum_size = Vector2(110, 110)
	_player.setup("explorer", 0)
	_player.position = Vector2(_player_x - 55, 430)
	_play_area.add_child(_player)
	_play_area.gui_input.connect(_on_area_input)
	root.add_child(_play_area)

	_score_label = UiKit.label(root, "", 28, UiKit.COLOR_GOLD)
	_feedback_label = UiKit.label(root, "", 26, UiKit.COLOR_GOLD)
	_feedback_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var move_row: HBoxContainer = UiKit.hbox(root, 24)
	_left_btn = ArtFactory.icon_button(move_row, "left", Vector2(150, 96))
	_right_btn = ArtFactory.icon_button(move_row, "right", Vector2(150, 96))
	_update_hud()


func _matches(value: int) -> bool:
	if _rule == "even":
		return value % 2 == 0
	if _rule == "multiple_of_3":
		return value % 3 == 0
	if _rule == "multiple_of_5":
		return value % 5 == 0
	return false


func _update_hud() -> void:
	_score_label.text = "%s: %d / %d" % [_t("UI.SCORE"), _good_collected, _good_total]
	if _hearts_row != null:
		ArtFactory.set_hearts(_hearts_row, _hearts)


func start_game() -> void:
	super.start_game()
	_running = true


func pause_game() -> void:
	super.pause_game()
	_running = false


func resume_game() -> void:
	super.resume_game()
	_running = true


func _process(delta: float) -> void:
	if not _running or state != STATE_RUNNING:
		return
	# Keyboard / held buttons
	var speed: float = 420.0
	if Input.is_key_pressed(KEY_LEFT) or Input.is_action_pressed("ui_left") or (_left_btn != null and _left_btn.button_pressed):
		_player_x = maxf(60.0, _player_x - speed * delta)
	if Input.is_key_pressed(KEY_RIGHT) or Input.is_action_pressed("ui_right") or (_right_btn != null and _right_btn.button_pressed):
		_player_x = minf(604.0, _player_x + speed * delta)
	if _player != null:
		_player.position = Vector2(_player_x - 55, 430)
	# Spawn
	_spawn_timer += delta
	if _spawn_index < _items.size() and _spawn_timer >= SPAWN_INTERVAL:
		_spawn_timer = 0.0
		_spawn_item(int(_items[_spawn_index]))
		_spawn_index += 1
	# Fall + collect
	var done: Array = []
	for item in _falling:
		var node: Control = item["node"]
		node.position.y += _fall_speed * delta
		var item_rect: Rect2 = Rect2(node.position, node.size)
		var player_rect: Rect2 = Rect2(Vector2(_player_x - 55, 430), Vector2(110, 110))
		if item_rect.intersects(player_rect):
			_collect(item)
			done.append(item)
		elif node.position.y > 560:
			_miss(item)
			done.append(item)
	for item in done:
		_falling.erase(item)
	# End of run
	if _spawn_index >= _items.size() and _falling.is_empty():
		_running = false
		result.score = _good_collected
		finish_game(result)


func _spawn_item(value: int) -> void:
	var good: bool = _matches(value)
	# Drawn disc tile (gold for a matching number, white otherwise) + number label.
	var node: Control = Control.new()
	node.custom_minimum_size = Vector2(80, 80)
	node.size = Vector2(80, 80)
	var disc: TextureRect = TextureRect.new()
	disc.texture = ArtFactory.dot_texture()
	disc.modulate = Color("ffd166") if good else Color.WHITE
	disc.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	disc.stretch_mode = TextureRect.STRETCH_SCALE
	disc.set_anchors_preset(Control.PRESET_FULL_RECT)
	disc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	node.add_child(disc)
	var num: Label = Label.new()
	num.text = str(value)
	num.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	num.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	num.add_theme_font_override("font", load("res://fonts/NotoSansArabic-Bold.ttf") as Font)
	num.add_theme_font_size_override("font_size", 40)
	num.add_theme_color_override("font_color", UiKit.COLOR_TEXT_DARK)
	num.set_anchors_preset(Control.PRESET_FULL_RECT)
	num.mouse_filter = Control.MOUSE_FILTER_IGNORE
	node.add_child(num)
	# Deterministic x: spread across the area by spawn order.
	var x_slots: Array = [60.0, 190.0, 320.0, 450.0, 560.0]
	node.position = Vector2(x_slots[_spawn_index % x_slots.size()], -90)
	_play_area.add_child(node)
	_falling.append({"node": node, "value": value, "good": good})


func _collect(item: Dictionary) -> void:
	(item["node"] as Node).queue_free()
	result.attempts += 1
	if bool(item["good"]):
		_good_collected += 1
		result.skill_events.append({"skill_id": "number_sense", "correct": true})
		_feedback_label.text = _t("FEEDBACK.CORRECT")
		_feedback_label.add_theme_color_override("font_color", Color("7bd389"))
		var audio: Node = _audio()
		if audio != null:
			audio.play_correct()
	else:
		_hearts = maxi(0, _hearts - 1)
		result.mistakes += 1
		result.skill_events.append({"skill_id": "number_sense", "correct": false})
		_feedback_label.text = _t("FEEDBACK.TRY_AGAIN")
		_feedback_label.add_theme_color_override("font_color", Color("ffd166"))
		var audio2: Node = _audio()
		if audio2 != null:
			audio2.play_wrong()
	_update_hud()


func _miss(item: Dictionary) -> void:
	(item["node"] as Node).queue_free()
	if bool(item["good"]):
		# Missing a good number is a missed chance, not a punishment.
		result.skill_events.append({"skill_id": "number_sense", "correct": false})


func _on_area_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		var mb: InputEventMouseButton = event
		if mb.button_index == MOUSE_BUTTON_LEFT and mb.pressed:
			_player_x = clampf(mb.position.x, 60.0, 604.0)
	elif event is InputEventScreenTouch:
		var st: InputEventScreenTouch = event
		if st.pressed:
			_player_x = clampf(st.position.x, 60.0, 604.0)
	elif event is InputEventScreenDrag:
		var sd: InputEventScreenDrag = event
		_player_x = clampf(sd.position.x, 60.0, 604.0)


## Headless/test hook: resolve one falling item as if the player caught it.
func simulate_collect(value: int) -> bool:
	for item in _falling:
		if int(item["value"]) == value:
			_collect(item)
			_falling.erase(item)
			return true
	return false


func _on_exit() -> void:
	result.completion_state = "abandoned"
	_running = false
	finish_game(result)
