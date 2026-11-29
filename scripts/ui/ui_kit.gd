class_name UiKit
extends RefCounted
## Shared UI helpers (v1.1): big kid-sized touch targets, high contrast,
## locale-aware layout direction. All player-facing text arrives already
## localized via LocaleService.t() — never hard-code a string in a scene
## script. Buttons are DRAWN images (ArtFactory TextureButtons) — the old
## code-styled buttons are gone. Cards use the
## drawn card.png (StyleBoxTexture). Backgrounds are drawn images via
## ArtFactory.background() — UiKit.bg() was removed with the ColorRects.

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


static func label(parent: Control, text: String, size: int = 28, color: Color = COLOR_TEXT_LIGHT, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_CENTER) -> Label:
	var l: Label = Label.new()
	l.text = text
	l.horizontal_alignment = align
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", font_size_for(size))
	l.add_theme_color_override("font_color", color)
	parent.add_child(l)
	return l


## Drawn button (TextureButton). bg_color only picks the drawn style:
## primary teal, accent orange, secondary dark blue, soft-bad red, locked grey.
static func button(parent: Control, text: String, size: int = 30, bg_color: Color = COLOR_PRIMARY) -> TextureButton:
	var kind: String = "primary"
	if bg_color == COLOR_ACCENT:
		kind = "accent"
	elif bg_color == COLOR_LOCKED:
		kind = "locked"
	elif bg_color == COLOR_SOFT_BAD:
		kind = "wrong"
	elif bg_color == Color("2b4a7f"):
		kind = "secondary"
	return ArtFactory.texture_button(parent, kind, text, size)


static func card(parent: Control) -> PanelContainer:
	var p: PanelContainer = PanelContainer.new()
	p.add_theme_stylebox_override("panel", ArtFactory.card_stylebox())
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
	var back: TextureButton = ArtFactory.icon_button(bar, "back", Vector2(84, 84))
	back.pressed.connect(func() -> void: on_back.call())
	var title: Label = label(bar, text, 36, COLOR_TEXT_LIGHT, HORIZONTAL_ALIGNMENT_CENTER)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return bar
