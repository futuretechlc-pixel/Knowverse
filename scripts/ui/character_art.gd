class_name CharacterArt
extends Control
## Drawn character art (v1.1): PNG files under art/characters/ loaded as
## TextureRects — no more code-drawn vector shapes. The old _draw()
## implementation is gone; this class keeps the same public API
## (setup(character, color_index, pet), `happy`) so every call site works
## unchanged. For the Explorer, the chosen outfit colour tints the badge
## disc behind the drawn character.

var character: String = "explorer" # explorer | nova | quill | guardian | pet
var color_index: int = 0
var pet: String = "cat"
var happy: bool = false

var _disc: TextureRect = null
var _img: TextureRect = null


func _ready() -> void:
	_disc = TextureRect.new()
	_disc.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_disc.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_disc.set_anchors_preset(Control.PRESET_FULL_RECT)
	_disc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_disc)
	_img = TextureRect.new()
	_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_img.set_anchors_preset(Control.PRESET_FULL_RECT)
	_img.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_img)
	_apply()


func setup(p_character: String, p_color_index: int = 0, p_pet: String = "cat") -> void:
	character = p_character
	color_index = p_color_index
	pet = p_pet
	if _img != null:
		_apply()


func _apply() -> void:
	if _img == null:
		return
	_img.texture = ArtFactory.character_texture(character, pet)
	if character == "explorer":
		_disc.texture = ArtFactory.dot_texture()
		_disc.modulate = UiKit.AVATAR_COLORS[color_index % UiKit.AVATAR_COLORS.size()]
		_disc.visible = true
	else:
		_disc.visible = false
	_apply_happy()


func _apply_happy() -> void:
	if _img == null:
		return
	_img.pivot_offset = size * 0.5
	_img.scale = Vector2(1.07, 1.07) if happy else Vector2.ONE


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED and _img != null:
		_img.pivot_offset = size * 0.5


## True when the drawn character texture loaded (used by the verify suite).
func has_texture() -> bool:
	return _img != null and _img.texture != null
