extends Control
## Kingdom screen — region list for the selected kingdom (KNV-09,
## extended to all 10 Math regions, then generalized to any kingdom).
## The kingdom comes from AppState.selected_kingdom_id, set by
## SceneRouter.goto_kingdom() (default "math"). Unlock chain: region N+1
## opens only when every stage of region N of the SAME kingdom is
## completed (same chain rule as stages, KNV-06). Region 1 is always open.
## Each card shows the region's drawn medallion, name, description and
## stars earned (x/30). Back goes to the hub.

var _msg_label: Label
var _kingdom_id: String = "math"


func _ready() -> void:
	UiKit.apply_locale(self)
	var app: Node = get_node_or_null("/root/AppState")
	if app != null and str(app.selected_kingdom_id) != "":
		_kingdom_id = str(app.selected_kingdom_id)
	var content: Node = get_node_or_null("/root/ContentService")
	var kingdom: Dictionary = content.get_kingdom(_kingdom_id) if content != null else {}
	var entries: Array = content.get_kingdom_regions(_kingdom_id) if content != null else []
	# Background: the first region's drawn background ("bg_..." keys are
	# accepted as-is by ArtFactory.background).
	var bg_key: String = "forest"
	if not entries.is_empty():
		bg_key = str((entries[0] as Dictionary).get("background", "forest"))
	ArtFactory.background(self, bg_key)
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 28)
	margin.add_theme_constant_override("margin_right", 28)
	margin.add_theme_constant_override("margin_top", 24)
	margin.add_theme_constant_override("margin_bottom", 24)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 14)
	# The title sits directly on the drawn region background, so it
	# stays white with the pilot shadow (the art stays; the chrome on
	# the cards below uses the pilot palette).
	var bar: HBoxContainer = UiKit.title_bar(root, _t(str(kingdom.get("name_key", "MATH.KINGDOM.TITLE"))), func() -> void: _goto("res://scenes/hub/living_hub.tscn"))
	for child in bar.get_children():
		if child is Label:
			PilotTheme.add_text_shadow(child)

	var scroll: ScrollContainer = ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	root.add_child(scroll)
	var list: VBoxContainer = UiKit.vbox(scroll, 12)
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL

	var prog: Node = get_node_or_null("/root/ProgressService")
	if content != null:
		for entry in entries:
			_add_region_row(list, entry, prog)

	_msg_label = UiKit.label(root, "", 26, Color("ffffff"))
	PilotTheme.add_text_shadow(_msg_label)
	_msg_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART


func _t(key: String) -> String:
	var loc: Node = get_node_or_null("/root/LocaleService")
	return loc.t(key) if loc != null else key


func _add_region_row(list: VBoxContainer, entry: Dictionary, prog: Node) -> void:
	var rid: String = str(entry.get("region_id", ""))
	var num: int = 0
	var content: Node = get_node_or_null("/root/ContentService")
	if content != null:
		num = content.get_region_number(rid)
	var unlocked: bool = prog.is_region_unlocked(rid) if prog != null else num <= 1
	var stars: int = prog.region_stars(rid) if prog != null else 0
	var complete: bool = prog.is_region_complete(rid) if prog != null else false
	var card: PanelContainer = UiKit.card(list)
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var row: HBoxContainer = UiKit.hbox(card, 12)
	row.alignment = BoxContainer.ALIGNMENT_BEGIN
	var med: TextureRect = TextureRect.new()
	med.texture = ArtFactory.region_medallion(rid)
	med.custom_minimum_size = Vector2(96, 96)
	med.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	med.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	if not unlocked:
		med.modulate = Color(0.65, 0.65, 0.7)
	row.add_child(med)
	var col: VBoxContainer = UiKit.vbox(row, 2)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var title: String = _t(str(entry.get("name_key", "")))
	if complete:
		title = "%s ✓" % title
	var title_lbl: Label = UiKit.label(col, title, 28, PilotTheme.INK, HORIZONTAL_ALIGNMENT_LEFT)
	title_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var desc_key: String = str(entry.get("desc_key", ""))
	if desc_key != "":
		var desc_lbl: Label = UiKit.label(col, _t(desc_key), 24, PilotTheme.MUTED, HORIZONTAL_ALIGNMENT_LEFT)
		desc_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var meta: Label = UiKit.label(col, "%s %d  •  %s: %d/30" % [_t("REGION.STAGE"), num, _t("REGION.STARS"), stars], 24, PilotTheme.MUTED, HORIZONTAL_ALIGNMENT_LEFT)
	var btn: TextureButton = UiKit.button(row, _t("UI.PLAY") if unlocked else _t("HUB.LOCKED"), 26, UiKit.COLOR_PRIMARY if unlocked else UiKit.COLOR_LOCKED)
	btn.custom_minimum_size = Vector2(150, 84)
	if unlocked:
		btn.pressed.connect(func() -> void:
			var router: Node = get_node_or_null("/root/SceneRouter")
			if router != null:
				router.goto_region(rid))
	else:
		btn.pressed.connect(func() -> void: _msg_label.text = _t("REGION.REGION_LOCKED"))


func _goto(path: String) -> void:
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto(path)
