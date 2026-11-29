extends Control
## Hub (KNV-03, doc §3.1): Knowledge Citadel with 12 kingdom portals.
## Only Math Kingdom is playable in this slice; the other 11 are visible
## but locked with "coming soon" (AR+EN). Parent-gate entry at the bottom.

var _msg_label: Label


func _ready() -> void:
	UiKit.apply_locale(self)
	UiKit.bg(self, UiKit.COLOR_BG)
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
	UiKit.label(stats, "%s: %d" % [_t("MENU.COINS"), save_node.coins if save_node != null else 0], 26, UiKit.COLOR_GOLD)
	UiKit.label(stats, "%s: %d" % [_t("MENU.STARS"), prog.total_stars() if prog != null else 0], 26, UiKit.COLOR_GOLD)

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
	var parent_btn: Button = UiKit.button(root, _t("HUB.PARENT_GATE"), 26, UiKit.COLOR_ACCENT)
	parent_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent_btn.pressed.connect(func() -> void: _goto("res://scenes/parent/parent_gate.tscn"))


func _t(key: String) -> String:
	var loc: Node = get_node_or_null("/root/LocaleService")
	return loc.t(key) if loc != null else key


func _add_portal(grid: GridContainer, k: Dictionary) -> void:
	var playable: bool = bool(k.get("playable", false))
	var card: PanelContainer = UiKit.card(grid)
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var col: VBoxContainer = UiKit.vbox(card, 6)
	var badge: Label = UiKit.label(col, str(k.get("icon_letter", "?")), 44, Color(str(k.get("color", "#2a9d8f"))))
	var name_lbl: Label = UiKit.label(col, _t(str(k.get("name_key", ""))), 28, UiKit.COLOR_TEXT_DARK)
	name_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var desc_lbl: Label = UiKit.label(col, _t(str(k.get("desc_key", ""))), 22, Color("4a5568"))
	desc_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var btn_text: String = _t("UI.PLAY") if playable else _t("HUB.COMING_SOON")
	var btn: Button = UiKit.button(col, btn_text, 26, UiKit.COLOR_PRIMARY if playable else UiKit.COLOR_LOCKED)
	btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if playable:
		btn.pressed.connect(func() -> void: _goto("res://scenes/kingdoms/math_region.tscn"))
	else:
		btn.pressed.connect(func() -> void:
			_msg_label.text = "%s — %s" % [_t(str(k.get("name_key", ""))), _t("HUB.COMING_SOON")])


func _goto(path: String) -> void:
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto(path)
