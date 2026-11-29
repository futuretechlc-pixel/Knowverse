extends Control
## Profile setup (KNV-02): Explorer avatar — name, outfit colour, pet.
## Professor Quill introduces the story. No accounts, no personal data
## beyond a display alias stored locally.

var _name_edit: LineEdit
var _color_index: int = 0
var _pet: String = "cat"
var _explorer_art: CharacterArt
var _pet_art: CharacterArt
var _color_buttons: Array = []
var _pet_buttons: Dictionary = {}


func _ready() -> void:
	UiKit.apply_locale(self)
	UiKit.bg(self, UiKit.COLOR_BG)
	var scroll: ScrollContainer = ScrollContainer.new()
	scroll.set_anchors_preset(Control.PRESET_FULL_RECT)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(scroll)
	var margin: MarginContainer = MarginContainer.new()
	margin.add_theme_constant_override("margin_left", 40)
	margin.add_theme_constant_override("margin_right", 40)
	margin.add_theme_constant_override("margin_top", 32)
	margin.add_theme_constant_override("margin_bottom", 32)
	margin.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 18)

	# Professor Quill intro
	var quill_row: HBoxContainer = UiKit.hbox(root, 12)
	var quill: CharacterArt = CharacterArt.new()
	quill.custom_minimum_size = Vector2(130, 130)
	quill.setup("quill")
	quill_row.add_child(quill)
	var intro: Label = UiKit.label(quill_row, _t("PROFILE.QUILL_INTRO"), 26, UiKit.COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_LEFT)
	intro.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	intro.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART

	UiKit.label(root, _t("PROFILE.TITLE"), 38, UiKit.COLOR_TEXT_LIGHT)

	# Explorer preview + pet preview
	var preview_row: HBoxContainer = UiKit.hbox(root, 24)
	_explorer_art = CharacterArt.new()
	_explorer_art.custom_minimum_size = Vector2(170, 170)
	_explorer_art.setup("explorer", _color_index)
	preview_row.add_child(_explorer_art)
	_pet_art = CharacterArt.new()
	_pet_art.custom_minimum_size = Vector2(130, 130)
	_pet_art.setup("pet", 0, _pet)
	preview_row.add_child(_pet_art)

	UiKit.label(root, _t("PROFILE.NAME_LABEL"), 28, UiKit.COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_LEFT)
	_name_edit = LineEdit.new()
	_name_edit.placeholder_text = _t("PROFILE.NAME_HINT")
	_name_edit.custom_minimum_size = Vector2(0, 84)
	_name_edit.add_theme_font_size_override("font_size", 30)
	root.add_child(_name_edit)

	UiKit.label(root, _t("PROFILE.COLOR_LABEL"), 28, UiKit.COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_LEFT)
	var colors_row: HBoxContainer = UiKit.hbox(root, 10)
	for i in UiKit.AVATAR_COLORS.size():
		var b: Button = Button.new()
		b.custom_minimum_size = Vector2(84, 84)
		var sb: StyleBoxFlat = StyleBoxFlat.new()
		sb.bg_color = UiKit.AVATAR_COLORS[i]
		sb.set_corner_radius_all(42)
		b.add_theme_stylebox_override("normal", sb)
		b.add_theme_stylebox_override("hover", sb)
		b.add_theme_stylebox_override("pressed", sb)
		b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
		var idx: int = i
		b.pressed.connect(func() -> void: _choose_color(idx))
		colors_row.add_child(b)
		_color_buttons.append(b)

	UiKit.label(root, _t("PROFILE.PET_LABEL"), 28, UiKit.COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_LEFT)
	var pets_row: HBoxContainer = UiKit.hbox(root, 10)
	for p in UiKit.PETS:
		var key: String = "PROFILE.PET." + p.to_upper()
		var b2: Button = UiKit.button(pets_row, _t(key), 26, Color("2b4a7f"))
		var pet_name: String = p
		b2.pressed.connect(func() -> void: _choose_pet(pet_name))
		_pet_buttons[p] = b2

	var start_btn: Button = UiKit.button(root, _t("PROFILE.START"), 34, UiKit.COLOR_PRIMARY)
	start_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	start_btn.pressed.connect(_on_start)
	_refresh_selection()


func _t(key: String) -> String:
	var loc: Node = get_node_or_null("/root/LocaleService")
	return loc.t(key) if loc != null else key


func _choose_color(idx: int) -> void:
	_color_index = idx
	_explorer_art.setup("explorer", _color_index)
	_refresh_selection()


func _choose_pet(p: String) -> void:
	_pet = p
	_pet_art.setup("pet", 0, _pet)
	_refresh_selection()


func _refresh_selection() -> void:
	for i in _color_buttons.size():
		var b: Button = _color_buttons[i]
		var sb: StyleBoxFlat = StyleBoxFlat.new()
		sb.bg_color = UiKit.AVATAR_COLORS[i]
		sb.set_corner_radius_all(42)
		sb.border_color = UiKit.COLOR_GOLD if i == _color_index else Color(0, 0, 0, 0)
		sb.set_border_width_all(6 if i == _color_index else 0)
		b.add_theme_stylebox_override("normal", sb)
	for p in _pet_buttons.keys():
		var b2: Button = _pet_buttons[p]
		b2.add_theme_stylebox_override("normal", _style_for(p == _pet))


func _style_for(selected: bool) -> StyleBoxFlat:
	var sb: StyleBoxFlat = StyleBoxFlat.new()
	sb.bg_color = UiKit.COLOR_GOLD if selected else Color("2b4a7f")
	sb.set_corner_radius_all(20)
	sb.content_margin_left = 24
	sb.content_margin_right = 24
	sb.content_margin_top = 10
	sb.content_margin_bottom = 10
	return sb


func _on_start() -> void:
	var save_node: Node = get_node_or_null("/root/SaveService")
	if save_node == null:
		return
	var alias: String = _name_edit.text.strip_edges()
	if alias == "":
		var loc: Node = get_node_or_null("/root/LocaleService")
		alias = "Explorer" if loc == null or not loc.is_ar() else "مستكشف"
	save_node.display_alias = alias
	save_node.avatar_color = _color_index
	save_node.avatar_pet = _pet
	save_node.profile_complete = true
	save_node.save()
	var audio: Node = get_node_or_null("/root/AudioService")
	if audio != null:
		audio.play_reward()
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto_main_menu()
