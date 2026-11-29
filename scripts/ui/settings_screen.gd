extends Control
## Settings (KNV-08 + doc §8.2 accessibility): language, sound, music,
## reduced motion, larger text, reset progress (two-tap confirm).

var _reset_armed: bool = false
var _reset_btn: TextureButton
var _msg_label: Label


func _ready() -> void:
	UiKit.apply_locale(self)
	ArtFactory.background(self, "menu")
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", 36)
	margin.add_theme_constant_override("margin_right", 36)
	margin.add_theme_constant_override("margin_top", 28)
	margin.add_theme_constant_override("margin_bottom", 28)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 16)
	UiKit.title_bar(root, _t("SETTINGS.TITLE"), func() -> void: _goto("res://scenes/menus/main_menu.tscn"))

	UiKit.label(root, _t("UI.LANGUAGE"), 28, UiKit.COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_LEFT)
	var lang_row: HBoxContainer = UiKit.hbox(root, 12)
	var ar_btn: TextureButton = UiKit.button(lang_row, "العربية", 28, UiKit.COLOR_PRIMARY)
	ar_btn.pressed.connect(func() -> void: _set_language("ar"))
	var en_btn: TextureButton = UiKit.button(lang_row, "English", 28, Color("2b4a7f"))
	en_btn.pressed.connect(func() -> void: _set_language("en"))

	_add_toggle(root, _t("UI.SOUND"), _get_save_bool("sound_enabled"), func(v: bool) -> void: _set_save_bool("sound_enabled", v))
	_add_toggle(root, _t("UI.MUSIC"), _get_save_bool("music_enabled"), func(v: bool) -> void: _set_save_bool("music_enabled", v))
	_add_toggle(root, _t("SETTINGS.REDUCED_MOTION"), _get_save_bool("reduced_motion"), func(v: bool) -> void: _set_save_bool("reduced_motion", v))
	_add_toggle(root, _t("SETTINGS.LARGE_TEXT"), _get_save_bool("large_text"), func(v: bool) -> void: _set_save_bool("large_text", v))

	_reset_btn = UiKit.button(root, _t("SETTINGS.RESET_PROGRESS"), 28, UiKit.COLOR_SOFT_BAD)
	_reset_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_reset_btn.pressed.connect(_on_reset)
	_msg_label = UiKit.label(root, "", 26, UiKit.COLOR_GOLD)
	_msg_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART


func _t(key: String) -> String:
	var loc: Node = get_node_or_null("/root/LocaleService")
	return loc.t(key) if loc != null else key


func _get_save_bool(field: String) -> bool:
	var save_node: Node = get_node_or_null("/root/SaveService")
	return bool(save_node.get(field)) if save_node != null else true


func _set_save_bool(field: String, value: bool) -> void:
	var save_node: Node = get_node_or_null("/root/SaveService")
	if save_node == null:
		return
	save_node.set(field, value)
	save_node.save()
	var audio: Node = get_node_or_null("/root/AudioService")
	if audio != null:
		audio.refresh_settings()


func _add_toggle(parent: Control, text: String, initial: bool, on_change: Callable) -> void:
	var row: HBoxContainer = UiKit.hbox(parent, 12)
	row.alignment = BoxContainer.ALIGNMENT_BEGIN
	var lbl: Label = UiKit.label(row, text, 28, UiKit.COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_LEFT)
	lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var btn: TextureButton = UiKit.button(row, _t("UI.ON") if initial else _t("UI.OFF"), 26, UiKit.COLOR_PRIMARY if initial else Color("2b4a7f"))
	btn.custom_minimum_size = Vector2(160, 76)
	btn.pressed.connect(func() -> void:
		var new_val: bool = not bool(btn.get_meta("value", initial))
		btn.set_meta("value", new_val)
		ArtFactory.set_button_text(btn, _t("UI.ON") if new_val else _t("UI.OFF"))
		on_change.call(new_val))
	btn.set_meta("value", initial)


func _set_language(code: String) -> void:
	var loc: Node = get_node_or_null("/root/LocaleService")
	if loc != null:
		loc.set_language(code)
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto("res://scenes/menus/settings_screen.tscn")


func _on_reset() -> void:
	if not _reset_armed:
		_reset_armed = true
		_msg_label.text = _t("SETTINGS.RESET_CONFIRM")
		return
	var save_node: Node = get_node_or_null("/root/SaveService")
	if save_node != null:
		save_node.reset_progress()
	_msg_label.text = _t("SETTINGS.RESET_DONE")
	_reset_armed = false


func _goto(path: String) -> void:
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto(path)
