extends Control
## Parent gate (doc §11.3, Phase F later): PIN entry, then a local-only
## dashboard — daily time limit, quiet hours, PIN change. No backend,
## no purchases in this slice. Default PIN is 1234 (placeholder, see README).

var _pin_buffer: String = ""
var _unlocked: bool = false
var _pin_display: Label
var _msg_label: Label
var _pin_section: VBoxContainer
var _dash_section: VBoxContainer
var _limit_slider: HSlider
var _limit_label: Label
var _quiet_btn: TextureButton
var _quiet_on: bool = false
var _dash_msg: Label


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
	UiKit.title_bar(root, _t("PARENT.TITLE"), func() -> void: _goto("res://scenes/menus/main_menu.tscn"))

	_pin_section = UiKit.vbox(root, 14)
	UiKit.label(_pin_section, _t("PARENT.ENTER_PIN"), 30, UiKit.COLOR_TEXT_LIGHT)
	_pin_display = UiKit.label(_pin_section, "____", 44, UiKit.COLOR_GOLD)
	var pad: GridContainer = GridContainer.new()
	pad.columns = 3
	pad.add_theme_constant_override("h_separation", 10)
	pad.add_theme_constant_override("v_separation", 10)
	_pin_section.add_child(pad)
	for d in ["1", "2", "3", "4", "5", "6", "7", "8", "9", "C", "0", "OK"]:
		var b: TextureButton = UiKit.button(pad, d, 32, Color("2b4a7f") if d != "OK" else UiKit.COLOR_PRIMARY)
		b.custom_minimum_size = Vector2(140, 84)
		var digit: String = d
		b.pressed.connect(func() -> void: _on_pad(digit))
	_msg_label = UiKit.label(_pin_section, "", 26, Color("ff8fa3"))
	_msg_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART

	_dash_section = UiKit.vbox(root, 16)
	_dash_section.visible = false
	UiKit.label(_dash_section, _t("PARENT.DASHBOARD"), 34, UiKit.COLOR_TEXT_LIGHT)
	_limit_label = UiKit.label(_dash_section, "", 28, UiKit.COLOR_TEXT_LIGHT)
	_limit_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_limit_slider = HSlider.new()
	_limit_slider.min_value = 30
	_limit_slider.max_value = 180
	_limit_slider.step = 15
	_limit_slider.custom_minimum_size = Vector2(0, 64)
	_limit_slider.value_changed.connect(func(v: float) -> void: _update_limit_label(int(v)))
	_dash_section.add_child(_limit_slider)
	_quiet_btn = UiKit.button(_dash_section, "", 28, Color("2b4a7f"))
	_quiet_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_quiet_btn.pressed.connect(_on_quiet_toggle)
	var save_btn: TextureButton = UiKit.button(_dash_section, _t("UI.SAVE"), 30, UiKit.COLOR_PRIMARY)
	save_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	save_btn.pressed.connect(_on_save_dashboard)
	_dash_msg = UiKit.label(_dash_section, "", 26, UiKit.COLOR_GOLD)
	_dash_msg.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiKit.label(_dash_section, _t("PARENT.NOTE"), 24, UiKit.COLOR_GOLD)


func _t(key: String) -> String:
	var loc: Node = get_node_or_null("/root/LocaleService")
	return loc.t(key) if loc != null else key


func _on_pad(d: String) -> void:
	if _unlocked:
		return
	if d == "C":
		_pin_buffer = ""
	elif d == "OK":
		_check_pin()
		return
	elif _pin_buffer.length() < 4:
		_pin_buffer += d
	_pin_display.text = _mask_pin()
	_msg_label.text = ""


func _mask_pin() -> String:
	var s: String = ""
	for i in 4:
		s += "•" if i < _pin_buffer.length() else "_"
	return s


func _check_pin() -> void:
	var save_node: Node = get_node_or_null("/root/SaveService")
	if save_node != null and _pin_buffer == save_node.parent_pin:
		_unlocked = true
		_pin_section.visible = false
		_dash_section.visible = true
		_limit_slider.value = save_node.daily_limit_minutes
		_quiet_on = save_node.quiet_hours_enabled
		_update_limit_label(save_node.daily_limit_minutes)
		_refresh_quiet_btn()
	else:
		_msg_label.text = _t("PARENT.WRONG_PIN")
		_pin_buffer = ""
		_pin_display.text = _mask_pin()


func _update_limit_label(v: int) -> void:
	_limit_label.text = "%s: %d" % [_t("PARENT.TIME_LIMIT"), v]


func _refresh_quiet_btn() -> void:
	ArtFactory.set_button_text(_quiet_btn, "%s: %s" % [_t("PARENT.QUIET_HOURS"), _t("UI.ON") if _quiet_on else _t("UI.OFF")])


func _on_quiet_toggle() -> void:
	_quiet_on = not _quiet_on
	_refresh_quiet_btn()


func _on_save_dashboard() -> void:
	var save_node: Node = get_node_or_null("/root/SaveService")
	if save_node == null:
		return
	save_node.daily_limit_minutes = int(_limit_slider.value)
	save_node.quiet_hours_enabled = _quiet_on
	save_node.save()
	_dash_msg.text = _t("PARENT.SAVED")


func _goto(path: String) -> void:
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto(path)
