class_name UiKit
extends RefCounted
## Shared UI helpers: big kid-sized touch targets, high contrast, locale-aware
## layout direction. All player-facing text arrives already localized via
## LocaleService.t() — never hard-code a string in a scene script.

const COLOR_BG: Color = Color("16264f")
const COLOR_BG2: Color = Color("1f3a6e")
const COLOR_CARD: Color = Color("ffffff")
const COLOR_CARD_DARK: Color = Color("e8eefc")
const COLOR_PRIMARY: Color = Color("2a9d8f")
const COLOR_ACCENT: Color = Color("f4a259")
const COLOR_GOLD: Color = Color("ffd166")
const COLOR_TEXT_DARK: Color = Color("16264f")
const COLOR_TEXT_LIGHT: Color = Color("ffffff")
const COLOR_GOOD: Color = Color("2a9d8f")
const COLOR_SOFT_BAD: Color = Color("e07a5f")
const COLOR_LOCKED: Color = Color("8a94a6")

const AVATAR_COLORS: Array = [
	Color("f4a259"), Color("2a9d8f"), Color("4cc9f0"),
	Color("f72585"), Color("7bd389"), Color("9b5de5"),
]
const AVATAR_COLOR_NAMES: Array = ["orange", "teal", "blue", "pink", "green", "purple"]

const PETS: Array = ["cat", "owl", "fox"]


static func apply_locale(root: Control) -> void:
	var loc: Node = root.get_node_or_null("/root/LocaleService")
	if loc != null and loc.is_ar():
		root.layout_direction = Control.LAYOUT_DIRECTION_RTL
	else:
		root.layout_direction = Control.LAYOUT_DIRECTION_LTR


static func font_size_for(base: int) -> int:
	var save_node: Node = Engine.get_main_loop().root.get_node_or_null("/root/SaveService") if Engine.get_main_loop() is SceneTree else null
	if save_node != null and save_node.large_text:
		return int(base * 1.25)
	return base


static func bg(parent: Control, color: Color = COLOR_BG) -> ColorRect:
	var r: ColorRect = ColorRect.new()
	r.color = color
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	parent.add_child(r)
	return r


static func label(parent: Control, text: String, size: int = 28, color: Color = COLOR_TEXT_LIGHT, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_CENTER) -> Label:
	var l: Label = Label.new()
	l.text = text
	l.horizontal_alignment = align
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", font_size_for(size))
	l.add_theme_color_override("font_color", color)
	parent.add_child(l)
	return l


static func button(parent: Control, text: String, size: int = 30, bg_color: Color = COLOR_PRIMARY) -> Button:
	var b: Button = Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(280, 84)
	b.add_theme_font_size_override("font_size", font_size_for(size))
	b.add_theme_color_override("font_color", COLOR_TEXT_LIGHT)
	b.add_theme_color_override("font_hover_color", COLOR_TEXT_LIGHT)
	b.add_theme_color_override("font_pressed_color", COLOR_TEXT_LIGHT)
	var normal: StyleBoxFlat = StyleBoxFlat.new()
	normal.bg_color = bg_color
	normal.set_corner_radius_all(20)
	normal.content_margin_left = 24
	normal.content_margin_right = 24
	normal.content_margin_top = 10
	normal.content_margin_bottom = 10
	var hover: StyleBoxFlat = normal.duplicate()
	hover.bg_color = bg_color.lightened(0.12)
	var pressed: StyleBoxFlat = normal.duplicate()
	pressed.bg_color = bg_color.darkened(0.12)
	var disabled: StyleBoxFlat = normal.duplicate()
	disabled.bg_color = COLOR_LOCKED
	b.add_theme_stylebox_override("normal", normal)
	b.add_theme_stylebox_override("hover", hover)
	b.add_theme_stylebox_override("pressed", pressed)
	b.add_theme_stylebox_override("disabled", disabled)
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	parent.add_child(b)
	return b


static func card(parent: Control) -> PanelContainer:
	var p: PanelContainer = PanelContainer.new()
	var sb: StyleBoxFlat = StyleBoxFlat.new()
	sb.bg_color = COLOR_CARD
	sb.set_corner_radius_all(24)
	sb.content_margin_left = 20
	sb.content_margin_right = 20
	sb.content_margin_top = 16
	sb.content_margin_bottom = 16
	p.add_theme_stylebox_override("panel", sb)
	parent.add_child(p)
	return p


static func vbox(parent: Control, separation: int = 16) -> VBoxContainer:
	var v: VBoxContainer = VBoxContainer.new()
	v.add_theme_constant_override("separation", separation)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	parent.add_child(v)
	return v


static func hbox(parent: Control, separation: int = 12) -> HBoxContainer:
	var h: HBoxContainer = HBoxContainer.new()
	h.add_theme_constant_override("separation", separation)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	parent.add_child(h)
	return h


static func spacer(parent: Control, height: int = 12) -> Control:
	var c: Control = Control.new()
	c.custom_minimum_size = Vector2(1, height)
	parent.add_child(c)
	return c


static func title_bar(parent: Control, text: String, on_back: Callable) -> HBoxContainer:
	var bar: HBoxContainer = HBoxContainer.new()
	bar.add_theme_constant_override("separation", 12)
	parent.add_child(bar)
	var back: Button = button(bar, "‹", 40, COLOR_ACCENT)
	back.custom_minimum_size = Vector2(84, 84)
	back.pressed.connect(func() -> void: on_back.call())
	var title: Label = label(bar, text, 36, COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_CENTER)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return bar


static func stars_text(n: int) -> String:
	var s: String = ""
	for i in 3:
		s += "★" if i < n else "☆"
	return s
