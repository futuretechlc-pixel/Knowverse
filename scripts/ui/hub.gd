extends Control
## Hub (KNV-03, doc §3.1): Knowledge Citadel with 12 kingdom portals.
## Only Math Kingdom is playable in this slice; the other 11 are visible
## but locked with "coming soon" (AR+EN). Parent-gate entry at the bottom.
## v1.1: portals are DRAWN medallion images (art/kingdoms/portal_*.png)
## with a drawn lock overlay when locked; coin/star stats use drawn icons.

var _msg_label: Label


func _ready() -> void:
	UiKit.apply_locale(self)
	ArtFactory.background(self, "hub")
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 28)
	margin.add_theme_constant_override("margin_right", 28)
	margin.add_theme_constant_override("margin_top", 24)
	margin.add_theme_constant_override("margin_bottom", 24)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 14)
	UiKit.title_bar(root, _t("HUB.TITLE"), func() -> void: _goto("res://scenes/menus/main_menu.tscn"))
	UiKit.label(root, _t("HUB.CITADEL"), 26, UiKit.COLOR_TEXT_LIGHT)

	var save_node: Node = get_node_or_null("/root/SaveService")
	var prog: Node = get_node_or_null("/root/ProgressService")
	var stats: HBoxContainer = UiKit.hbox(root, 24)
	var coin_img: TextureRect = TextureRect.new()
	coin_img.texture = ArtFactory.coin_texture()
	coin_img.custom_minimum_size = Vector2(44, 44)
	coin_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	coin_img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	stats.add_child(coin_img)
	UiKit.label(stats, "%d" % (save_node.coins if save_node != null else 0), 26, UiKit.COLOR_GOLD)
	var star_img: TextureRect = TextureRect.new()
	star_img.texture = ArtFactory.star_texture(true)
	star_img.custom_minimum_size = Vector2(44, 44)
	star_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	star_img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	stats.add_child(star_img)
	UiKit.label(stats, "%d" % (prog.total_stars() if prog != null else 0), 26, UiKit.COLOR_GOLD)

	var scroll: ScrollContainer = ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	root.add_child(scroll)
	var grid: GridContainer = GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(grid)

	var content: Node = get_node_or_null("/root/ContentService")
	if content != null:
		for k in content.kingdoms:
			_add_portal(grid, k)

	_msg_label = UiKit.label(root, "", 26, UiKit.COLOR_GOLD)
	_msg_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var parent_btn: TextureButton = UiKit.button(root, _t("HUB.PARENT_GATE"), 26, UiKit.COLOR_ACCENT)
	parent_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent_btn.pressed.connect(func() -> void: _goto("res://scenes/parent/parent_gate.tscn"))


func _t(key: String) -> String:
	var loc: Node = get_node_or_null("/root/LocaleService")
	return loc.t(key) if loc != null else key


func _add_portal(grid: GridContainer, k: Dictionary) -> void:
	var playable: bool = bool(k.get("playable", false))
	var kingdom_id: String = str(k.get("kingdom_id", "math"))
	var card: PanelContainer = UiKit.card(grid)
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var col: VBoxContainer = UiKit.vbox(card, 6)
	# Drawn portal medallion (with a drawn lock on top when locked).
	var portal_holder: Control = Control.new()
	portal_holder.custom_minimum_size = Vector2(150, 150)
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
	var btn: TextureButton = UiKit.button(col, btn_text, 26, UiKit.COLOR_PRIMARY if playable else UiKit.COLOR_LOCKED)
	btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if playable:
		btn.pressed.connect(func() -> void:
			var router: Node = get_node_or_null("/root/SceneRouter")
			if router != null:
				router.goto_kingdom(kingdom_id))
	else:
		btn.pressed.connect(func() -> void:
			_msg_label.text = "%s — %s" % [_t(str(k.get("name_key", ""))), _t("HUB.COMING_SOON")])


func _goto(path: String) -> void:
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto(path)
