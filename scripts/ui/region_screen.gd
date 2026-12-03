extends Control
## Region screen — stage list for one region (KNV-09, extended to all 10
## Math regions, then generalized to any kingdom). The region comes from
## AppState.selected_region_id, set by SceneRouter.goto_region(). Unlock
## chain: stage N+1 opens only when N is completed (KNV-06); stage 1 also
## needs its region unlocked. Stage 10 shows the kingdom's Guardian.
## Back returns to the region's own kingdom screen.
## v1.1: drawn region background, drawn star rows per stage.

var _msg_label: Label
var _region_id: String = "number_forest"
var _kingdom_id: String = "math"


func _ready() -> void:
	UiKit.apply_locale(self)
	var app: Node = get_node_or_null("/root/AppState")
	if app != null and str(app.selected_region_id) != "":
		_region_id = str(app.selected_region_id)
	var content: Node = get_node_or_null("/root/ContentService")
	var region: Dictionary = content.get_region(_region_id) if content != null else {}
	# The region's own kingdom (from its data, falling back to the selected
	# kingdom) decides where Back goes — a Science region returns to the
	# Science kingdom screen, not Math.
	_kingdom_id = str(region.get("kingdom_id", ""))
	if _kingdom_id == "" and app != null:
		_kingdom_id = str(app.selected_kingdom_id)
	if _kingdom_id == "":
		_kingdom_id = "math"
	ArtFactory.background(self, _region_id)
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 28)
	margin.add_theme_constant_override("margin_right", 28)
	margin.add_theme_constant_override("margin_top", 24)
	margin.add_theme_constant_override("margin_bottom", 24)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 14)
	var name_key: String = str(region.get("name_key", "REGION.MATH.R1.NAME"))
	# The title sits directly on the drawn region background, so it
	# stays white with the pilot shadow (the art stays; the chrome on
	# the cards below uses the pilot palette).
	var bar: HBoxContainer = UiKit.title_bar(root, _t(name_key), func() -> void: _goto_kingdom())
	for child in bar.get_children():
		if child is Label:
			PilotTheme.add_text_shadow(child)
	var desc_key: String = ""
	for entry in content.get_kingdom_regions(_kingdom_id) if content != null else []:
		if str((entry as Dictionary).get("region_id", "")) == _region_id:
			desc_key = str((entry as Dictionary).get("desc_key", ""))
	if desc_key != "":
		var desc_lbl: Label = UiKit.label(root, _t(desc_key), 26, Color("ffffff"))
		PilotTheme.add_text_shadow(desc_lbl)

	var scroll: ScrollContainer = ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	root.add_child(scroll)
	var list: VBoxContainer = UiKit.vbox(scroll, 12)
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL

	var prog: Node = get_node_or_null("/root/ProgressService")
	if content != null:
		for st in content.get_region_stages(_region_id):
			_add_stage_row(list, st, prog)

	_msg_label = UiKit.label(root, "", 26, Color("ffffff"))
	PilotTheme.add_text_shadow(_msg_label)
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
		var num: Label = UiKit.label(row, str(seq), 40, PilotTheme.INK)
		num.custom_minimum_size = Vector2(64, 64)
	var col: VBoxContainer = UiKit.vbox(row, 2)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var obj_key: String = str((st.get("locale_keys", {}) as Dictionary).get("objective", ""))
	var title: String = _t(obj_key)
	if is_guardian:
		title = "%s — %s" % [_t("REGION.GUARDIAN"), title]
	var title_lbl: Label = UiKit.label(col, title, 28, PilotTheme.INK, HORIZONTAL_ALIGNMENT_LEFT)
	title_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	# The old template grey was 3.35:1 on white (fails AA); MUTED
	# is 7.53:1.
	var meta: Label = UiKit.label(col, "%s %d" % [_t("REGION.STAGE"), seq], 24, PilotTheme.MUTED, HORIZONTAL_ALIGNMENT_LEFT)
	ArtFactory.stars_row(col, stars, 36)
	var template_lbl: Label = UiKit.label(col, str(st.get("template_id", "")), 20, PilotTheme.MUTED, HORIZONTAL_ALIGNMENT_LEFT)
	var btn: TextureButton = UiKit.button(row, _t("UI.PLAY") if unlocked else _t("HUB.LOCKED"), 26, UiKit.COLOR_PRIMARY if unlocked else UiKit.COLOR_LOCKED)
	btn.custom_minimum_size = Vector2(150, 84)
	if unlocked:
		btn.pressed.connect(func() -> void:
			var router: Node = get_node_or_null("/root/SceneRouter")
			if router != null:
				router.goto_activity(sid))
	else:
		btn.pressed.connect(func() -> void: _msg_label.text = _t("REGION.STAGE_LOCKED"))


func _goto_kingdom() -> void:
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto_kingdom(_kingdom_id)
