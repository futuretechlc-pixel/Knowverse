extends Control
## Living hub (Redesign Slice 1): the Knowledge Citadel as a living scene.
## Parallax citadel layers (hub_sky/far/mid/foreground), animated Explorer
## + NOVA from the ChatGPT sprite sheets, tap-to-run, tap feedback
## (button squash, tap ripple, star pop, chest coin burst), real music.
## All 12 kingdom portals work exactly as in the classic hub
## (scenes/hub/hub.tscn + scripts/ui/hub.gd are kept intact, just no
## longer routed to). No code-drawn visuals: every image is a drawn PNG.

const LIVING_HUB_SCENE: String = "res://scenes/hub/living_hub.tscn"

const STRIP_HEIGHT: float = 220.0
const EXPLORER_SIZE: Vector2 = Vector2(300, 180)
const EXPLORER_HOME: Vector2 = Vector2(10, 30)
const NOVA_SIZE: Vector2 = Vector2(150, 90)
const NOVA_HOME: Vector2 = Vector2(330, 10)
const CHEST_SIZE: Vector2 = Vector2(130, 130)
const CHEST_POS: Vector2 = Vector2(520, 80)
const RUN_SPEED: float = 260.0

var _msg_label: Label
var _strip: Control
var _scroll: ScrollContainer
var _grid: GridContainer
var _fx_layer: Control
var _explorer: AnimatedCharacter
var _nova: AnimatedCharacter
var _chest: TextureButton
var _chest_open: bool = false
var _run_tween: Tween = null
var _nova_tween: Tween = null
var _sway_t: float = 0.0
var _layers: Array = []


func _ready() -> void:
	UiKit.apply_locale(self)
	_build_parallax()
	# FX layer sits above the parallax, below the UI, and never eats input.
	_fx_layer = Control.new()
	_fx_layer.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fx_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_fx_layer)

	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 28)
	margin.add_theme_constant_override("margin_right", 28)
	margin.add_theme_constant_override("margin_top", 44)
	margin.add_theme_constant_override("margin_bottom", 24)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 14)
	# Header is title-only, centred: the back button used to sit on the
	# sun's face at the top-right, and the title crowded the top edge.
	# The back button now lives in the bottom row instead. A dark shadow
	# keeps the white title readable where sun rays cross behind it.
	var title_lbl: Label = UiKit.label(root, _t("HUB.TITLE"), 36, UiKit.COLOR_TEXT_LIGHT)
	_add_text_shadow(title_lbl)
	var subtitle_lbl: Label = UiKit.label(root, _t("HUB.CITADEL"), 26, UiKit.COLOR_TEXT_LIGHT)
	_add_text_shadow(subtitle_lbl)
	_build_stats(root)
	_build_stage(root)

	var scroll: ScrollContainer = ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	# Always show the scrollbar: it is the visible sign that more
	# kingdoms wait below the two rows that fit on screen.
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_ALWAYS
	root.add_child(scroll)
	_scroll = scroll
	var grid: GridContainer = GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(grid)
	_grid = grid
	var content: Node = get_node_or_null("/root/ContentService")
	if content != null:
		for k in content.kingdoms:
			_add_portal(grid, k)
	# Size the scroll area to a whole number of card rows once layout
	# settles, so no portal card is ever half-cut in the default view.
	call_deferred("_fit_scroll_to_rows")

	_msg_label = UiKit.label(root, "", 26, UiKit.COLOR_GOLD)
	_msg_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var bottom: HBoxContainer = UiKit.hbox(root, 12)
	var back_btn: TextureButton = ArtFactory.icon_button(bottom, "back", Vector2(72, 72))
	_add_squash(back_btn)
	back_btn.pressed.connect(func() -> void:
		_play_click()
		_goto("res://scenes/menus/main_menu.tscn"))
	var parent_btn: TextureButton = ArtFactory.texture_button(bottom, "frame", _t("HUB.PARENT_GATE"), 26, Vector2(0, 92))
	parent_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_add_squash(parent_btn)
	parent_btn.pressed.connect(func() -> void:
		_play_click()
		_goto("res://scenes/parent/parent_gate.tscn"))


func _add_text_shadow(l: Label) -> void:
	l.add_theme_color_override("font_shadow_color", Color(0.09, 0.15, 0.31, 0.55))
	l.add_theme_constant_override("shadow_offset_x", 2)
	l.add_theme_constant_override("shadow_offset_y", 2)


## Fit the scroll container to a whole number of portal rows (2 when
## they fit, else 1), so the default view never ends mid-card. Runs
## deferred, after the first layout pass has measured the cards. The
## first deferred call can land before the grid has sorted (the card
## size is then stale — 0, or far too big), so retry until the card
## size matches its minimum for two consecutive calls.
var _fit_tries: int = 0
var _fit_last_card_h: float = -1.0


func _fit_scroll_to_rows() -> void:
	if _scroll == null or _grid == null or _grid.get_child_count() == 0:
		return
	var card: Control = _grid.get_child(0) as Control
	if card == null:
		return
	_fit_tries += 1
	var card_h: float = card.size.y
	var card_min_h: float = card.get_combined_minimum_size().y
	if card_h <= 0.0 or card_h != card_min_h or card_h != _fit_last_card_h:
		_fit_last_card_h = card_h
		if _fit_tries < 30:
			call_deferred("_fit_scroll_to_rows")
		return
	var sep: float = 14.0
	var pitch: float = card_h + sep
	var avail: float = _scroll.size.y
	var rows: int = int(clampf(floor((avail + sep) / pitch), 1.0, 2.0))
	_scroll.custom_minimum_size = Vector2(0, rows * card_h + (rows - 1) * sep)
	_scroll.size_flags_vertical = Control.SIZE_SHRINK_CENTER


func _t(key: String) -> String:
	var loc: Node = get_node_or_null("/root/LocaleService")
	return loc.t(key) if loc != null else key


func _play_click() -> void:
	var audio: Node = get_node_or_null("/root/AudioService")
	if audio != null:
		audio.play_click()


func _goto(path: String) -> void:
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto(path)


# --- Parallax ---

func _build_parallax() -> void:
	# Sky is the opaque base; far/mid/foreground are transparent layers.
	# Each layer is 28 px larger than the viewport on every side so the
	# idle sway never reveals an edge. Layers are 1024x1536, fitted with
	# COVERED (no distortion, slight side crop).
	var defs: Array = [
		["sky", 2.0, 2.0, 0.12, 0.0],
		["far", 5.0, 4.0, 0.18, 1.3],
		["mid", 10.0, 8.0, 0.25, 2.6],
		["foreground", 16.0, 14.0, 0.33, 4.1],
	]
	for d in defs:
		var img: TextureRect = TextureRect.new()
		img.texture = ArtFactory.hub_layer_texture(str(d[0]))
		img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		img.set_anchors_preset(Control.PRESET_FULL_RECT)
		img.offset_left = -28
		img.offset_top = -28
		img.offset_right = 28
		img.offset_bottom = 28
		img.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(img)
		_layers.append({"node": img, "amp": float(d[1]), "pointer_amp": float(d[2]), "speed": float(d[3]), "phase": float(d[4])})


func _process(delta: float) -> void:
	_sway_t += delta
	var pointer_x: float = 360.0
	var vp: Viewport = get_viewport()
	if vp != null:
		pointer_x = vp.get_mouse_position().x
	var pointer_k: float = clampf((pointer_x - 360.0) / 360.0, -1.0, 1.0)
	for entry in _layers:
		var img: TextureRect = entry["node"]
		var amp: float = entry["amp"]
		var ox: float = sin(_sway_t * entry["speed"] + entry["phase"]) * amp + pointer_k * entry["pointer_amp"]
		var oy: float = cos(_sway_t * entry["speed"] * 0.7 + entry["phase"]) * amp * 0.4
		img.offset_left = -28 + ox
		img.offset_top = -28 + oy
		img.offset_right = 28 + ox
		img.offset_bottom = 28 + oy


# --- Stats + stage strip ---

func _build_stats(root: VBoxContainer) -> void:
	var save_node: Node = get_node_or_null("/root/SaveService")
	var prog: Node = get_node_or_null("/root/ProgressService")
	var stats: HBoxContainer = UiKit.hbox(root, 24)
	# The coin/star icons are 44 px; keep the row tight so two portal
	# rows fit on screen (the row measured 75 px tall before).
	stats.custom_minimum_size = Vector2(0, 48)
	var coin_img: TextureRect = TextureRect.new()
	coin_img.texture = ArtFactory.gold_coin_texture()
	coin_img.custom_minimum_size = Vector2(44, 44)
	coin_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	coin_img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	stats.add_child(coin_img)
	var coin_lbl: Label = UiKit.label(stats, "%d" % (save_node.coins if save_node != null else 0), 26, UiKit.COLOR_GOLD)
	# Short numbers never wrap: autowrap inflates the label's minimum
	# height (75 px) and blows up the whole row for nothing.
	coin_lbl.autowrap_mode = TextServer.AUTOWRAP_OFF
	var star_img: TextureRect = TextureRect.new()
	star_img.texture = ArtFactory.gold_star_texture()
	star_img.custom_minimum_size = Vector2(44, 44)
	star_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	star_img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	stats.add_child(star_img)
	var star_lbl: Label = UiKit.label(stats, "%d" % (prog.total_stars() if prog != null else 0), 26, UiKit.COLOR_GOLD)
	star_lbl.autowrap_mode = TextServer.AUTOWRAP_OFF


func _build_stage(root: VBoxContainer) -> void:
	_strip = Control.new()
	_strip.custom_minimum_size = Vector2(664, STRIP_HEIGHT)
	_strip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	root.add_child(_strip)
	_strip.gui_input.connect(_on_strip_input)

	_explorer = AnimatedCharacter.new()
	_explorer.position = EXPLORER_HOME
	_explorer.size = EXPLORER_SIZE
	_explorer.setup(ArtFactory.hero_sheet_texture(), "idle")
	_explorer.character_tapped.connect(_on_character_tapped.bind("explorer"))
	_strip.add_child(_explorer)

	_nova = AnimatedCharacter.new()
	_nova.position = NOVA_HOME
	_nova.size = NOVA_SIZE
	_nova.setup(ArtFactory.nova_sheet_texture(), "idle")
	_nova.character_tapped.connect(_on_character_tapped.bind("nova"))
	_strip.add_child(_nova)
	# NOVA bobs gently forever (position.y only; follow tweens use x).
	var bob: Tween = create_tween().set_loops()
	bob.tween_property(_nova, "position:y", NOVA_HOME.y - 12.0, 0.9).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	bob.tween_property(_nova, "position:y", NOVA_HOME.y, 0.9).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)

	_chest = TextureButton.new()
	_chest.texture_normal = ArtFactory.chest_texture(false)
	_chest.texture_pressed = ArtFactory.chest_texture(false)
	_chest.texture_hover = ArtFactory.chest_texture(false)
	_chest.stretch_mode = TextureButton.STRETCH_SCALE
	_chest.ignore_texture_size = true
	_chest.focus_mode = Control.FOCUS_NONE
	_chest.position = CHEST_POS
	_chest.size = CHEST_SIZE
	_add_squash(_chest)
	_chest.pressed.connect(_on_chest_pressed)
	_strip.add_child(_chest)


func _strip_width() -> float:
	if _strip != null and _strip.size.x > 0.0:
		return _strip.size.x
	return 664.0


# --- Interaction ---

func _on_strip_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_LEFT and mb.pressed:
			if mb.double_click:
				_explorer_jump()
			else:
				_run_explorer_to(mb.position.x)
				_spawn_ripple(_strip.get_global_position() + mb.position)
	elif event is InputEventScreenTouch:
		var st: InputEventScreenTouch = event as InputEventScreenTouch
		if st.pressed:
			_run_explorer_to(st.position.x)
			_spawn_ripple(_strip.get_global_position() + st.position)


func _on_character_tapped(pose: String, who: String) -> void:
	var node: AnimatedCharacter = _explorer if who == "explorer" else _nova
	var audio: Node = get_node_or_null("/root/AudioService")
	if pose == "jump":
		_explorer_hop()
		if audio != null:
			audio.play_hint()
	else:
		_spawn_star_pop(node.get_global_position() + node.size * Vector2(0.5, -0.15))
		if audio != null:
			audio.play_star()


func _explorer_jump() -> void:
	_explorer.play_pose_once("jump")
	_explorer_hop()


func _explorer_hop() -> void:
	var base_y: float = _explorer.position.y
	var hop: Tween = create_tween()
	hop.tween_property(_explorer, "position:y", base_y - 44.0, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	hop.tween_property(_explorer, "position:y", base_y, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)


func _run_explorer_to(strip_x: float) -> void:
	var target_x: float = clampf(strip_x - EXPLORER_SIZE.x * 0.5, 0.0, _strip_width() - EXPLORER_SIZE.x)
	var dist: float = absf(target_x - _explorer.position.x)
	if dist < 8.0:
		return
	if _run_tween != null and _run_tween.is_valid():
		_run_tween.kill()
	if _nova_tween != null and _nova_tween.is_valid():
		_nova_tween.kill()
	var dur: float = clampf(dist / RUN_SPEED, 0.3, 1.2)
	_explorer.play_pose("run")
	_run_tween = create_tween()
	_run_tween.tween_property(_explorer, "position:x", target_x, dur).set_trans(Tween.TRANS_LINEAR)
	_run_tween.tween_callback(func() -> void:
		if _explorer.current_pose == "run":
			_explorer.play_pose("idle"))
	var nova_target: float = clampf(target_x + 320.0, 0.0, _strip_width() - NOVA_SIZE.x)
	_nova_tween = create_tween()
	_nova_tween.tween_property(_nova, "position:x", nova_target, dur).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func _on_chest_pressed() -> void:
	if _chest_open:
		return
	_chest_open = true
	_chest.texture_normal = ArtFactory.chest_texture(true)
	_chest.texture_pressed = ArtFactory.chest_texture(true)
	_chest.texture_hover = ArtFactory.chest_texture(true)
	var audio: Node = get_node_or_null("/root/AudioService")
	if audio != null:
		audio.play_reward()
	_spawn_coin_burst(_chest.get_global_position() + CHEST_SIZE * 0.5)
	await get_tree().create_timer(1.4).timeout
	if not is_inside_tree():
		return
	_chest.texture_normal = ArtFactory.chest_texture(false)
	_chest.texture_pressed = ArtFactory.chest_texture(false)
	_chest.texture_hover = ArtFactory.chest_texture(false)
	_chest_open = false


# --- Tap feedback: ripple, star pop, coin burst, button squash ---

func _spawn_ripple(at: Vector2) -> void:
	var dot: TextureRect = TextureRect.new()
	dot.texture = ArtFactory.dot_texture()
	dot.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	dot.stretch_mode = TextureRect.STRETCH_SCALE
	dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dot.size = Vector2(30, 30)
	dot.position = at - Vector2(15, 15)
	dot.pivot_offset = Vector2(15, 15)
	dot.modulate = Color(1, 1, 1, 0.85)
	_fx_layer.add_child(dot)
	var tw: Tween = create_tween()
	tw.set_parallel(true)
	tw.tween_property(dot, "scale", Vector2(5, 5), 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(dot, "modulate:a", 0.0, 0.5)
	tw.chain().tween_callback(dot.queue_free)


func _spawn_star_pop(at: Vector2) -> void:
	var star: TextureRect = TextureRect.new()
	star.texture = ArtFactory.gold_star_texture()
	star.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	star.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	star.mouse_filter = Control.MOUSE_FILTER_IGNORE
	star.size = Vector2(72, 72)
	star.position = at - Vector2(36, 36)
	star.pivot_offset = Vector2(36, 36)
	star.scale = Vector2(0.2, 0.2)
	_fx_layer.add_child(star)
	var tw: Tween = create_tween()
	tw.tween_property(star, "scale", Vector2(1.15, 1.15), 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(star, "position:y", star.position.y - 46.0, 0.7).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(star, "modulate:a", 0.0, 0.7)
	tw.tween_callback(star.queue_free)


func _spawn_coin_burst(at: Vector2) -> void:
	for i in 6:
		var coin: TextureRect = TextureRect.new()
		coin.texture = ArtFactory.gold_coin_texture()
		coin.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		coin.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		coin.mouse_filter = Control.MOUSE_FILTER_IGNORE
		coin.size = Vector2(64, 64)
		coin.position = at - Vector2(32, 32)
		coin.pivot_offset = Vector2(32, 32)
		_fx_layer.add_child(coin)
		var dx: float = randf_range(-110.0, 110.0)
		var dy: float = randf_range(-210.0, -120.0)
		var tw: Tween = create_tween()
		tw.set_parallel(true)
		tw.tween_property(coin, "position", coin.position + Vector2(dx, dy), 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(coin, "rotation", randf_range(-1.2, 1.2), 0.55)
		tw.tween_property(coin, "scale", Vector2(0.7, 0.7), 0.55)
		tw.chain().tween_property(coin, "modulate:a", 0.0, 0.35)
		tw.tween_callback(coin.queue_free)


func _add_squash(btn: TextureButton) -> void:
	btn.button_down.connect(func() -> void:
		_kill_squash(btn)
		btn.pivot_offset = btn.size * 0.5
		var tw: Tween = btn.create_tween()
		tw.tween_property(btn, "scale", Vector2(0.93, 0.93), 0.08)
		btn.set_meta("squash_tween", tw))
	btn.button_up.connect(func() -> void:
		_kill_squash(btn)
		btn.pivot_offset = btn.size * 0.5
		var tw: Tween = btn.create_tween()
		tw.tween_property(btn, "scale", Vector2.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		btn.set_meta("squash_tween", tw))


func _kill_squash(btn: TextureButton) -> void:
	if btn.has_meta("squash_tween"):
		var old: Tween = btn.get_meta("squash_tween") as Tween
		if old != null and old.is_valid():
			old.kill()


# --- Portals (same behaviour as the classic hub) ---

func _add_portal(grid: GridContainer, k: Dictionary) -> void:
	var playable: bool = bool(k.get("playable", false))
	var kingdom_id: String = str(k.get("kingdom_id", "math"))
	var card: PanelContainer = UiKit.card(grid)
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var col: VBoxContainer = UiKit.vbox(card, 6)
	var portal_holder: Control = Control.new()
	portal_holder.custom_minimum_size = Vector2(150, 120)
	col.add_child(portal_holder)
	var portal_img: TextureRect = TextureRect.new()
	portal_img.texture = ArtFactory.portal_texture(kingdom_id)
	portal_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	portal_img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	portal_img.set_anchors_preset(Control.PRESET_FULL_RECT)
	portal_img.mouse_filter = Control.MOUSE_FILTER_IGNORE
	portal_holder.add_child(portal_img)
	if not playable:
		portal_img.modulate = Color(0.65, 0.65, 0.7)
		var lock_img: TextureRect = TextureRect.new()
		lock_img.texture = ArtFactory.lock_texture()
		lock_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		lock_img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		lock_img.set_anchors_preset(Control.PRESET_CENTER)
		lock_img.custom_minimum_size = Vector2(64, 64)
		lock_img.size = Vector2(64, 64)
		lock_img.mouse_filter = Control.MOUSE_FILTER_IGNORE
		portal_holder.add_child(lock_img)
	var name_lbl: Label = UiKit.label(col, _t(str(k.get("name_key", ""))), 28, UiKit.COLOR_TEXT_DARK)
	name_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var desc_lbl: Label = UiKit.label(col, _t(str(k.get("desc_key", ""))), 22, Color("4a5568"))
	desc_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var btn_text: String = _t("UI.PLAY") if playable else _t("HUB.COMING_SOON")
	var btn: TextureButton = ArtFactory.texture_button(col, "frame", btn_text, 26, Vector2(0, 68))
	btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if not playable:
		btn.modulate = ArtFactory.LOCKED_MODULATE
	_add_squash(btn)
	if playable:
		btn.pressed.connect(func() -> void:
			_play_click()
			_run_explorer_to(get_viewport().get_mouse_position().x - _strip.get_global_position().x)
			var router: Node = get_node_or_null("/root/SceneRouter")
			if router != null:
				router.goto_kingdom(kingdom_id))
	else:
		btn.pressed.connect(func() -> void:
			_play_click()
			_msg_label.text = "%s — %s" % [_t(str(k.get("name_key", ""))), _t("HUB.COMING_SOON")])
