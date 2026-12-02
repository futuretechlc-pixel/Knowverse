extends Control
## Main menu (KNV-02): Play -> hub, Settings, Parent area. Shows coins/stars.


func _ready() -> void:
	UiKit.apply_locale(self)
	ArtFactory.background(self, "menu")
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 40)
	margin.add_theme_constant_override("margin_right", 40)
	margin.add_theme_constant_override("margin_top", 32)
	margin.add_theme_constant_override("margin_bottom", 32)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 20)
	UiKit.spacer(root, 40)
	UiKit.label(root, "KNOWVERSE", 56, UiKit.COLOR_GOLD)
	UiKit.label(root, _t("APP.TAGLINE"), 26, UiKit.COLOR_TEXT_LIGHT)

	var save_node: Node = get_node_or_null("/root/SaveService")
	var prog: Node = get_node_or_null("/root/ProgressService")
	var hero_row: HBoxContainer = UiKit.hbox(root, 20)
	var explorer: CharacterArt = CharacterArt.new()
	explorer.custom_minimum_size = Vector2(170, 170)
	explorer.setup("explorer", save_node.avatar_color if save_node != null else 0)
	hero_row.add_child(explorer)
	var nova: CharacterArt = CharacterArt.new()
	nova.custom_minimum_size = Vector2(130, 130)
	nova.setup("nova")
	hero_row.add_child(nova)
	if save_node != null and save_node.display_alias != "":
		UiKit.label(root, save_node.display_alias, 34, UiKit.COLOR_TEXT_LIGHT)

	var stats: HBoxContainer = UiKit.hbox(root, 24)
	var coins: int = save_node.coins if save_node != null else 0
	var stars: int = prog.total_stars() if prog != null else 0
	var coin_img: TextureRect = TextureRect.new()
	coin_img.texture = ArtFactory.coin_texture()
	coin_img.custom_minimum_size = Vector2(44, 44)
	coin_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	coin_img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	stats.add_child(coin_img)
	UiKit.label(stats, "%d" % coins, 28, UiKit.COLOR_GOLD)
	var star_img: TextureRect = TextureRect.new()
	star_img.texture = ArtFactory.star_texture(true)
	star_img.custom_minimum_size = Vector2(44, 44)
	star_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	star_img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	stats.add_child(star_img)
	UiKit.label(stats, "%d" % stars, 28, UiKit.COLOR_GOLD)

	var play_btn: TextureButton = UiKit.button(root, _t("MENU.PLAY"), 38, UiKit.COLOR_PRIMARY)
	play_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	play_btn.custom_minimum_size = Vector2(0, 110)
	play_btn.pressed.connect(func() -> void: _goto("res://scenes/hub/living_hub.tscn"))
	var settings_btn: TextureButton = UiKit.button(root, _t("MENU.SETTINGS"), 30, Color("2b4a7f"))
	settings_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	settings_btn.pressed.connect(func() -> void: _goto("res://scenes/menus/settings_screen.tscn"))
	var parent_btn: TextureButton = UiKit.button(root, _t("MENU.PARENT"), 30, UiKit.COLOR_ACCENT)
	parent_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent_btn.pressed.connect(func() -> void: _goto("res://scenes/parent/parent_gate.tscn"))


func _t(key: String) -> String:
	var loc: Node = get_node_or_null("/root/LocaleService")
	return loc.t(key) if loc != null else key


func _goto(path: String) -> void:
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto(path)
