class_name ArtFactory
extends RefCounted
## ArtFactory (v1.1): every visual in the game is a DRAWN image (PNG files
## under art/), never code-drawn shapes. Buttons are TextureButtons with a
## drawn pill/circle + a dynamic text Label on top (so AR/EN both work —
## no text is ever baked into an image). Characters, portals, pies, stars,
## coins, hearts and backgrounds are TextureRects loading drawn PNGs.
## If a drawn file is missing, a small procedural fallback texture is used
## so the game never hard-fails — but the verify suite asserts all drawn
## files exist, so a missing file is a hard failure in CI/dev.

const ART_UI: String = "res://art/ui/"
const ART_CHARACTERS: String = "res://art/characters/"
const ART_KINGDOMS: String = "res://art/kingdoms/"
const ART_ITEMS: String = "res://art/items/"
const ART_BACKGROUNDS: String = "res://art/backgrounds/"

## Wide pill buttons: kind -> [normal, pressed]
const WIDE: Dictionary = {
	"primary": ["btn_primary.png", "btn_primary_pressed.png"],
	"secondary": ["btn_secondary.png", "btn_secondary_pressed.png"],
	"accent": ["btn_accent.png", "btn_accent_pressed.png"],
	"correct": ["btn_correct.png", "btn_correct_pressed.png"],
	"wrong": ["btn_wrong.png", "btn_wrong_pressed.png"],
	"locked": ["btn_secondary.png", "btn_secondary_pressed.png"],
	# Redesign Slice 1: the drawn button frame (btn_frame.png, 2172x724).
	# Normal and pressed share the file; press feedback is a scale
	# squash tween (see living_hub.gd _add_squash), not a second image.
	"frame": ["btn_frame.png", "btn_frame.png"],
}
## Round icon buttons: kind -> [normal, pressed]
const ICON: Dictionary = {
	"back": ["btn_back.png", "btn_back_pressed.png"],
	"pause": ["btn_pause.png", "btn_pause_pressed.png"],
	"hint": ["btn_hint.png", "btn_hint_pressed.png"],
	"settings": ["btn_settings.png", "btn_settings_pressed.png"],
	"close": ["btn_close.png", "btn_close_pressed.png"],
	"left": ["btn_left.png", "btn_left_pressed.png"],
	"right": ["btn_right.png", "btn_right_pressed.png"],
}

const KIND_COLORS: Dictionary = {
	"primary": Color("2a9d8f"),
	"secondary": Color("2b4a7f"),
	"accent": Color("f4a259"),
	"correct": Color("43aa5b"),
	"wrong": Color("e07a5f"),
	"locked": Color("8a94a6"),
}
const LOCKED_MODULATE: Color = Color(0.62, 0.64, 0.7)

## Shared bold UI font with Latin coverage (font fix, 2026-12-03):
## the shipped NotoSansArabic-Bold.ttf contains ZERO Latin A–z glyphs
## (fontTools cmap: 0/58), so a label with that font override renders
## every Latin word as tofu symbols. This FontVariation keeps
## NotoSansArabic-Bold as the base — Arabic shaping/rendering is
## identical, the fallback only supplies glyphs the base font lacks —
## and adds a system sans fallback for Latin (bold weight, to match).
## No new binary font files: the fallback resolves through the OS font
## stack (Noto Sans / DejaVu Sans / Liberation Sans on Linux, Roboto on
## Android). Use it for EVERY label that can carry Latin text instead of
## loading NotoSansArabic-Bold.ttf directly.
static var _bold_font_with_latin: Font = null


static func ui_font_bold() -> Font:
	if _bold_font_with_latin == null:
		var fv := FontVariation.new()
		fv.base_font = load("res://fonts/NotoSansArabic-Bold.ttf") as Font
		var latin := SystemFont.new()
		latin.font_names = PackedStringArray(["Noto Sans", "DejaVu Sans", "Liberation Sans", "sans-serif"])
		latin.font_weight = 700
		var fallbacks: Array[Font] = []
		fallbacks.append(latin)
		fv.fallbacks = fallbacks
		_bold_font_with_latin = fv
	return _bold_font_with_latin


static func texture(path: String) -> Texture2D:
	if ResourceLoader.exists(path):
		var t: Texture2D = load(path) as Texture2D
		if t != null:
			return t
	return null


static func _fallback_texture(col: Color) -> ImageTexture:
	var img: Image = Image.create(64, 64, false, Image.FORMAT_RGBA8)
	img.fill(col)
	return ImageTexture.create_from_image(img)


static func _font_size_for(base: int) -> int:
	var save_node: Node = Engine.get_main_loop().root.get_node_or_null("/root/SaveService") if Engine.get_main_loop() is SceneTree else null
	if save_node != null and save_node.large_text:
		return int(base * 1.25)
	return base


static func _tex_or_fallback(path: String, col: Color) -> Texture2D:
	var t: Texture2D = texture(path)
	if t != null:
		return t
	return _fallback_texture(col)


static func _apply_textures(b: TextureButton, normal_path: String, pressed_path: String, col: Color) -> void:
	var normal: Texture2D = _tex_or_fallback(normal_path, col)
	var pressed: Texture2D = _tex_or_fallback(pressed_path, col.darkened(0.15))
	b.texture_normal = normal
	b.texture_pressed = pressed
	b.texture_hover = normal
	b.texture_focused = normal
	b.texture_disabled = normal


## Drawn wide button with a dynamic label on top. `kind` is one of the
## WIDE keys. The label is a child Label (mouse ignored) so the text can
## change at runtime (ON/OFF toggles, NEXT -> BACK TO HUB) in any language.
static func texture_button(parent: Control, kind: String, text: String, font_size: int = 30, min_size: Vector2 = Vector2(280, 84)) -> TextureButton:
	var k: String = kind if WIDE.has(kind) else "primary"
	var pair: Array = WIDE[k]
	var b: TextureButton = TextureButton.new()
	_apply_textures(b, ART_UI + pair[0], ART_UI + pair[1], KIND_COLORS.get(k, Color("2a9d8f")))
	b.custom_minimum_size = min_size
	b.stretch_mode = TextureButton.STRETCH_SCALE
	b.ignore_texture_size = true
	b.focus_mode = Control.FOCUS_NONE
	b.set_meta("art_kind", k)
	if k == "locked":
		b.modulate = LOCKED_MODULATE
	if text != "":
		_add_button_label(b, text, font_size)
	parent.add_child(b)
	# VFX: small press squash on every pilot button (central hook —
	# UiKit.button, the question card options and the overlay buttons
	# all come through here). Sizes, positions and press targets are
	# untouched; only the scale transform animates.
	PilotFx.attach_press_squash(b)
	return b


static func _add_button_label(b: TextureButton, text: String, font_size: int) -> void:
	var l: Label = Label.new()
	l.name = "ButtonLabel"
	l.text = text
	l.add_theme_font_override("font", ui_font_bold())
	l.add_theme_font_size_override("font_size", _font_size_for(font_size))
	l.add_theme_color_override("font_color", Color("ffffff"))
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.35))
	l.add_theme_constant_override("shadow_offset_x", 2)
	l.add_theme_constant_override("shadow_offset_y", 2)
	l.set_anchors_preset(Control.PRESET_FULL_RECT)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(l)


static func set_button_text(b: TextureButton, text: String) -> void:
	var l: Label = b.get_node_or_null("ButtonLabel") as Label
	if l != null:
		l.text = text


static func get_button_text(b: TextureButton) -> String:
	var l: Label = b.get_node_or_null("ButtonLabel") as Label
	return l.text if l != null else ""


## Recolor a drawn control's label (pilot question card: black label on
## the bright drawn green/red feedback art, where white fails AA).
static func set_button_label_color(b: TextureButton, col: Color) -> void:
	var l: Label = b.get_node_or_null("ButtonLabel") as Label
	if l != null:
		l.add_theme_color_override("font_color", col)


## Round drawn icon button (no text): back, pause, hint, settings, close,
## left, right.
static func icon_button(parent: Control, kind: String, min_size: Vector2 = Vector2(84, 84)) -> TextureButton:
	var k: String = kind if ICON.has(kind) else "back"
	var pair: Array = ICON[k]
	var b: TextureButton = TextureButton.new()
	_apply_textures(b, ART_UI + pair[0], ART_UI + pair[1], KIND_COLORS.get("primary", Color("2a9d8f")))
	b.custom_minimum_size = min_size
	b.stretch_mode = TextureButton.STRETCH_SCALE
	b.ignore_texture_size = true
	b.focus_mode = Control.FOCUS_NONE
	b.set_meta("art_kind", k)
	parent.add_child(b)
	# VFX: same press squash as the wide buttons.
	PilotFx.attach_press_squash(b)
	return b


## Swap a wide button's look: "normal" (its own kind), "correct" (green),
## "wrong" (red), "selected" (orange accent), "locked" (greyed secondary).
static func set_button_state(b: TextureButton, state: String) -> void:
	var kind: String = str(b.get_meta("art_kind", "primary"))
	match state:
		"correct":
			_apply_textures(b, ART_UI + WIDE["correct"][0], ART_UI + WIDE["correct"][1], KIND_COLORS["correct"])
			b.modulate = Color.WHITE
		"wrong":
			_apply_textures(b, ART_UI + WIDE["wrong"][0], ART_UI + WIDE["wrong"][1], KIND_COLORS["wrong"])
			b.modulate = Color.WHITE
		"selected":
			_apply_textures(b, ART_UI + WIDE["accent"][0], ART_UI + WIDE["accent"][1], KIND_COLORS["accent"])
			b.modulate = Color.WHITE
		"locked":
			_apply_textures(b, ART_UI + WIDE["locked"][0], ART_UI + WIDE["locked"][1], KIND_COLORS["locked"])
			b.modulate = LOCKED_MODULATE
		_:
			var pair: Array = WIDE.get(kind, WIDE["primary"])
			_apply_textures(b, ART_UI + pair[0], ART_UI + pair[1], KIND_COLORS.get(kind, Color("2a9d8f")))
			b.modulate = LOCKED_MODULATE if kind == "locked" else Color.WHITE


static func character_texture(character: String, pet: String = "cat") -> Texture2D:
	match character:
		"explorer":
			return _tex_or_fallback(ART_CHARACTERS + "explorer.png", Color("2a9d8f"))
		"nova":
			return _tex_or_fallback(ART_CHARACTERS + "nova.png", Color("ffd166"))
		"quill":
			return _tex_or_fallback(ART_CHARACTERS + "quill.png", Color("5a189a"))
		"guardian":
			return _tex_or_fallback(ART_CHARACTERS + "guardian.png", Color("7b8aa0"))
		"pet":
			return _tex_or_fallback(ART_CHARACTERS + "pet_%s.png" % pet, Color("f4a259"))
	return _tex_or_fallback(ART_CHARACTERS + "explorer.png", Color("2a9d8f"))


static func portal_texture(kingdom_id: String) -> Texture2D:
	return _tex_or_fallback(ART_KINGDOMS + "portal_%s.png" % kingdom_id, Color("2a9d8f"))


## Drawn region medallion for a kingdom region-select screen:
## art/kingdoms/region_<region_id>.png (R1 reuses its forest medallion).
static func region_medallion(region_id: String) -> Texture2D:
	return _tex_or_fallback(ART_KINGDOMS + "region_%s.png" % region_id, Color("2a9d8f"))


static func pie_texture(filled: int, total: int) -> Texture2D:
	var path: String = ART_ITEMS + "pie_%d_%d.png" % [filled, total]
	if ResourceLoader.exists(path):
		return load(path) as Texture2D
	return _tex_or_fallback(ART_ITEMS + "pie_1_2.png", Color("f4a259"))


static func star_texture(full: bool) -> Texture2D:
	return _tex_or_fallback(ART_ITEMS + ("star_full.png" if full else "star_empty.png"), Color("ffd166") if full else Color("8a94a6"))


static func heart_texture(full: bool) -> Texture2D:
	return _tex_or_fallback(ART_ITEMS + ("heart_full.png" if full else "heart_empty.png"), Color("ef476f") if full else Color("8a94a6"))


static func coin_texture() -> Texture2D:
	return _tex_or_fallback(ART_ITEMS + "coin.png", Color("ffd166"))


## Redesign Slice 1: hub art (ChatGPT, 2026-12-02). Sheets are
## 1448x1086, 5 rows x 4 cols, but NOT a uniform grid: the strips
## are 199-229 px tall with dark separator lines (see SpriteSheet
## for the measured bounds — slicing on a uniform grid rendered
## the separators as 1px lines in the proof captures).
static func hub_layer_texture(layer: String) -> Texture2D:
	return _tex_or_fallback(ART_BACKGROUNDS + "hub_%s.png" % layer, Color("16264f"))


static func hero_sheet_texture() -> Texture2D:
	return _tex_or_fallback(ART_CHARACTERS + "hero_explorer_sheet.png", Color("2a9d8f"))


static func nova_sheet_texture() -> Texture2D:
	return _tex_or_fallback(ART_CHARACTERS + "nova_sheet.png", Color("ffd166"))


static func gold_coin_texture() -> Texture2D:
	return _tex_or_fallback(ART_ITEMS + "coin_gold.png", Color("ffd166"))


static func gold_star_texture() -> Texture2D:
	return _tex_or_fallback(ART_ITEMS + "star_gold.png", Color("ffd166"))


static func chest_texture(open: bool) -> Texture2D:
	return _tex_or_fallback(ART_ITEMS + ("chest_open.png" if open else "chest_closed.png"), Color("8b5a2b"))


static func gem_texture() -> Texture2D:
	return _tex_or_fallback(ART_ITEMS + "gem.png", Color("4cc9f0"))


static func lock_texture() -> Texture2D:
	return _tex_or_fallback(ART_UI + "icon_lock.png", Color("ffd166"))


static func dot_texture() -> Texture2D:
	return _tex_or_fallback(ART_UI + "btn_dot.png", Color("ffffff"))


## Row of 3 drawn stars (n filled). Returns the HBoxContainer.
static func stars_row(parent: Control, n: int, size: int = 56) -> HBoxContainer:
	var row: HBoxContainer = HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 8)
	for i in 3:
		var img: TextureRect = TextureRect.new()
		img.texture = star_texture(i < n)
		img.custom_minimum_size = Vector2(size, size)
		img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		row.add_child(img)
	parent.add_child(row)
	return row


## Row of 3 drawn hearts (n filled). Update later with set_hearts().
static func hearts_row(parent: Control, n: int, size: int = 48) -> HBoxContainer:
	var row: HBoxContainer = HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 6)
	for i in 3:
		var img: TextureRect = TextureRect.new()
		img.texture = heart_texture(i < n)
		img.custom_minimum_size = Vector2(size, size)
		img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		row.add_child(img)
	parent.add_child(row)
	return row


static func set_hearts(row: HBoxContainer, n: int) -> void:
	var i: int = 0
	for child in row.get_children():
		if child is TextureRect:
			(child as TextureRect).texture = heart_texture(i < n)
			i += 1


## Full-screen drawn background: "menu", "hub", "forest", or a region id
## ("number_forest" -> bg_forest.png, "addition_valley" ->
## bg_addition_valley.png, ...). "bg_<name>" keys are accepted as-is.
static func background(parent: Control, key: String) -> TextureRect:
	var path: String = ART_BACKGROUNDS + "bg_menu.png"
	match key:
		"hub":
			path = ART_BACKGROUNDS + "bg_hub.png"
		"forest", "number_forest":
			path = ART_BACKGROUNDS + "bg_forest.png"
		_:
			if key.begins_with("bg_"):
				path = ART_BACKGROUNDS + key + ".png"
			elif ResourceLoader.exists(ART_BACKGROUNDS + "bg_%s.png" % key):
				path = ART_BACKGROUNDS + "bg_%s.png" % key
	var bg: TextureRect = TextureRect.new()
	bg.texture = _tex_or_fallback(path, Color("16264f"))
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_SCALE
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(bg)
	return bg


## Drawn white card panel (9-slice). Falls back to a plain white rounded
## panel only if card.png is missing.
static func card_stylebox() -> StyleBox:
	var t: Texture2D = texture(ART_UI + "card.png")
	if t != null:
		var sb: StyleBoxTexture = StyleBoxTexture.new()
		sb.texture = t
		sb.texture_margin_left = 36
		sb.texture_margin_right = 36
		sb.texture_margin_top = 36
		sb.texture_margin_bottom = 36
		sb.content_margin_left = 20
		sb.content_margin_right = 20
		sb.content_margin_top = 16
		sb.content_margin_bottom = 16
		return sb
	var flat: StyleBoxFlat = StyleBoxFlat.new()
	flat.bg_color = PilotTheme.CARD_BG
	flat.set_corner_radius_all(24)
	flat.content_margin_left = 20
	flat.content_margin_right = 20
	flat.content_margin_top = 16
	flat.content_margin_bottom = 16
	return flat


## Floating drag ghost: drawn white disc + label, used by the puzzle chips.
static func chip_ghost(parent: Control, text: String) -> Control:
	var ghost: Control = Control.new()
	ghost.custom_minimum_size = Vector2(140, 90)
	ghost.size = Vector2(140, 90)
	ghost.visible = false
	var disc: TextureRect = TextureRect.new()
	disc.texture = dot_texture()
	disc.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	disc.stretch_mode = TextureRect.STRETCH_SCALE
	disc.set_anchors_preset(Control.PRESET_FULL_RECT)
	disc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ghost.add_child(disc)
	var l: Label = Label.new()
	l.name = "GhostLabel"
	l.text = text
	l.add_theme_font_override("font", ui_font_bold())
	l.add_theme_font_size_override("font_size", 40)
	l.add_theme_color_override("font_color", PilotTheme.INK)
	l.set_anchors_preset(Control.PRESET_FULL_RECT)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ghost.add_child(l)
	parent.add_child(ghost)
	return ghost


static func set_ghost_text(ghost: Control, text: String) -> void:
	var l: Label = ghost.get_node_or_null("GhostLabel") as Label
	if l != null:
		l.text = text
