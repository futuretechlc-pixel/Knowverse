extends Control
## Age band select (KNV-02, doc §2.1): 7-9 / 10-12 / 13-14. Drives content
## difficulty (e.g. Number Run fall speed) and UX tone.


func _ready() -> void:
	UiKit.apply_locale(self)
	ArtFactory.background(self, "menu")
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 40)
	margin.add_theme_constant_override("margin_right", 40)
	margin.add_theme_constant_override("margin_top", 40)
	margin.add_theme_constant_override("margin_bottom", 40)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 20)
	UiKit.spacer(root, 60)
	UiKit.label(root, _t("AGE.SELECT_TITLE"), 40, UiKit.COLOR_TEXT_LIGHT)
	for band in ["7_9", "10_12", "13_14"]:
		var card: PanelContainer = UiKit.card(root)
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var col: VBoxContainer = UiKit.vbox(card, 6)
		var title: Label = UiKit.label(col, _t("AGE." + band.to_upper()), 34, UiKit.COLOR_TEXT_DARK)
		var desc: Label = UiKit.label(col, _t("AGE." + band.to_upper() + "_DESC"), 24, Color("4a5568"))
		desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		var btn: TextureButton = UiKit.button(col, _t("UI.CONTINUE"), 26, UiKit.COLOR_PRIMARY)
		var b: String = band
		btn.pressed.connect(func() -> void: _choose(b))


func _t(key: String) -> String:
	var loc: Node = get_node_or_null("/root/LocaleService")
	return loc.t(key) if loc != null else key


func _choose(band: String) -> void:
	var save_node: Node = get_node_or_null("/root/SaveService")
	if save_node != null:
		save_node.age_band = band
		save_node.save()
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto("res://scenes/menus/profile_setup.tscn")
