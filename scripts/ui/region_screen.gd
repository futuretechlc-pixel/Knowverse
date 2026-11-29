extends Control
## Math Kingdom — Region 1 "Number Forest" stage list (KNV-09).
## Unlock chain: stage N+1 opens only when N is completed (KNV-06).
## Stage 10 shows the Number Guardian.
## v1.1: drawn forest background, drawn star rows per stage.

var _msg_label: Label


func _ready() -> void:
	UiKit.apply_locale(self)
	ArtFactory.background(self, "forest")
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 28)
	margin.add_theme_constant_override("margin_right", 28)
	margin.add_theme_constant_override("margin_top", 24)
	margin.add_theme_constant_override("margin_bottom", 24)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 14)
	UiKit.title_bar(root, _t("REGION.MATH.R1.NAME"), func() -> void: _goto("res://scenes/hub/hub.tscn"))
	UiKit.label(root, _t("REGION.MATH.R1.DESC"), 26, UiKit.COLOR_TEXT_LIGHT)

	var scroll: ScrollContainer = ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	root.add_child(scroll)
	var list: VBoxContainer = UiKit.vbox(scroll, 12)
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL

	var content: Node = get_node_or_null("/root/ContentService")
	var prog: Node = get_node_or_null("/root/ProgressService")
	if content != null:
		for st in content.get_region_stages("number_forest"):
			_add_stage_row(list, st, prog)

	_msg_label = UiKit.label(root, "", 26, UiKit.COLOR_GOLD)
	_msg_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART


func _t(key: String) -> String:
	var loc: Node = get_node_or_null("/root/LocaleService")
	return loc.t(key) if loc != null else key


func _add_stage_row(list: VBoxContainer, st: Dictionary, prog: Node) -> void:
	var sid: String = str(st.get("stage_id", ""))
	var seq: int = int(st.get("sequence_number", 0))
	var unlocked: bool = prog.is_stage_unlocked(sid) if prog != null else seq == 1
	var stars: int = prog.get_stars(sid) if prog != null else 0
	var is_guardian: bool = seq == 10
	var card: PanelContainer = UiKit.card(list)
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var row: HBoxContainer = UiKit.hbox(card, 12)
	row.alignment = BoxContainer.ALIGNMENT_BEGIN
	if is_guardian:
		var g: CharacterArt = CharacterArt.new()
		g.custom_minimum_size = Vector2(84, 84)
		g.setup("guardian")
		row.add_child(g)
	else:
		var num: Label = UiKit.label(row, str(seq), 40, UiKit.COLOR_TEXT_DARK)
		num.custom_minimum_size = Vector2(64, 64)
	var col: VBoxContainer = UiKit.vbox(row, 2)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var obj_key: String = str((st.get("locale_keys", {}) as Dictionary).get("objective", ""))
	var title: String = _t(obj_key)
	if is_guardian:
		title = "%s — %s" % [_t("REGION.GUARDIAN"), title]
	var title_lbl: Label = UiKit.label(col, title, 28, UiKit.COLOR_TEXT_DARK, HORIZONTAL_ALIGNMENT_LEFT)
	title_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var meta: Label = UiKit.label(col, "%s %d" % [_t("REGION.STAGE"), seq], 24, Color("4a5568"), HORIZONTAL_ALIGNMENT_LEFT)
	ArtFactory.stars_row(col, stars, 36)
	var template_lbl: Label = UiKit.label(col, str(st.get("template_id", "")), 20, Color("8a94a6"), HORIZONTAL_ALIGNMENT_LEFT)
	var btn: TextureButton = UiKit.button(row, _t("UI.PLAY") if unlocked else _t("HUB.LOCKED"), 26, UiKit.COLOR_PRIMARY if unlocked else UiKit.COLOR_LOCKED)
	btn.custom_minimum_size = Vector2(150, 84)
	if unlocked:
		btn.pressed.connect(func() -> void:
			var router: Node = get_node_or_null("/root/SceneRouter")
			if router != null:
				router.goto_activity(sid))
	else:
		btn.pressed.connect(func() -> void: _msg_label.text = _t("REGION.STAGE_LOCKED"))


func _goto(path: String) -> void:
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto(path)
