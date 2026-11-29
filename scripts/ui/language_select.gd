extends Control
## Language select (KNV-02/08): first onboarding step. Arabic default
## (Meso's audience), English alongside. Choice is stored, not reset.


func _ready() -> void:
	ArtFactory.background(self, "menu")
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 40)
	margin.add_theme_constant_override("margin_right", 40)
	margin.add_theme_constant_override("margin_top", 40)
	margin.add_theme_constant_override("margin_bottom", 40)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 24)
	UiKit.spacer(root, 120)
	var nova: CharacterArt = CharacterArt.new()
	nova.custom_minimum_size = Vector2(200, 200)
	nova.setup("nova")
	nova.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	root.add_child(nova)
	UiKit.label(root, "KNOWVERSE", 56, UiKit.COLOR_GOLD)
	var title: Label = UiKit.label(root, "Choose your language / اختر لغتك", 32, UiKit.COLOR_TEXT_LIGHT)
	title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var ar_btn: TextureButton = UiKit.button(root, "العربية", 40, UiKit.COLOR_PRIMARY)
	ar_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ar_btn.pressed.connect(func() -> void: _choose("ar"))
	var en_btn: TextureButton = UiKit.button(root, "English", 40, Color("2b4a7f"))
	en_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	en_btn.pressed.connect(func() -> void: _choose("en"))


func _choose(code: String) -> void:
	var loc: Node = get_node_or_null("/root/LocaleService")
	if loc != null:
		loc.set_language(code)
	var audio: Node = get_node_or_null("/root/AudioService")
	if audio != null:
		audio.play_click()
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto("res://scenes/menus/age_select.tscn")
