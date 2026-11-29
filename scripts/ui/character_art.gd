class_name CharacterArt
extends Control
## Original 2D cartoon characters drawn in code (vector shapes only — no
## external art, no copyrighted characters). Used for Explorer, NOVA,
## Professor Quill, the Number Guardian and pets.
## Set `character` then call queue_redraw(); `color_index` picks the
## Explorer's outfit colour; `pet` picks the companion shown beside them.

var character: String = "explorer" # explorer | nova | quill | guardian | pet
var color_index: int = 0
var pet: String = "cat"
var happy: bool = false

const PET_COLORS: Dictionary = {"cat": Color("f4a259"), "owl": Color("9b5de5"), "fox": Color("e07a5f")}


func setup(p_character: String, p_color_index: int = 0, p_pet: String = "cat") -> void:
	character = p_character
	color_index = p_color_index
	pet = p_pet
	queue_redraw()


func _draw() -> void:
	var c: Vector2 = size * 0.5
	var r: float = minf(size.x, size.y) * 0.5
	match character:
		"explorer":
			_draw_explorer(c, r)
		"nova":
			_draw_nova(c, r)
		"quill":
			_draw_quill(c, r)
		"guardian":
			_draw_guardian(c, r)
		"pet":
			_draw_pet(c, r, pet)
		_:
			_draw_explorer(c, r)


func _face(c: Vector2, r: float, skin: Color) -> void:
	draw_circle(c + Vector2(0, -r * 0.25), r * 0.52, skin)
	# Eyes
	draw_circle(c + Vector2(-r * 0.2, -r * 0.3), r * 0.07, Color("16264f"))
	draw_circle(c + Vector2(r * 0.2, -r * 0.3), r * 0.07, Color("16264f"))
	# Smile (bigger when happy)
	var smile: float = r * 0.22 if happy else r * 0.14
	draw_arc(c + Vector2(0, -r * 0.12), smile, 0.15 * PI, 0.85 * PI, 12, Color("16264f"), r * 0.05)


func _draw_explorer(c: Vector2, r: float) -> void:
	var outfit: Color = UiKit.AVATAR_COLORS[color_index % UiKit.AVATAR_COLORS.size()]
	# Body
	draw_circle(c + Vector2(0, r * 0.45), r * 0.55, outfit)
	# Explorer hat
	draw_circle(c + Vector2(0, -r * 0.62), r * 0.42, Color("ffd166"))
	draw_rect(Rect2(c + Vector2(-r * 0.55, -r * 0.68), Vector2(r * 1.1, r * 0.14)), Color("f4a259"))
	_face(c, r, Color("ffdbac"))
	# Backpack straps
	draw_line(c + Vector2(-r * 0.3, r * 0.1), c + Vector2(-r * 0.3, r * 0.8), Color("16264f"), r * 0.08)
	draw_line(c + Vector2(r * 0.3, r * 0.1), c + Vector2(r * 0.3, r * 0.8), Color("16264f"), r * 0.08)


func _draw_nova(c: Vector2, r: float) -> void:
	# Floating star-guide: glowing orb + star + antenna
	draw_circle(c, r * 0.72, Color(1, 0.95, 0.6, 0.35))
	draw_circle(c, r * 0.58, Color("ffd166"))
	# Antenna
	draw_line(c + Vector2(0, -r * 0.55), c + Vector2(0, -r * 0.95), Color("f4a259"), r * 0.07)
	draw_circle(c + Vector2(0, -r * 1.0), r * 0.12, Color("f72585"))
	# Eyes
	draw_circle(c + Vector2(-r * 0.2, -r * 0.08), r * 0.09, Color("16264f"))
	draw_circle(c + Vector2(r * 0.2, -r * 0.08), r * 0.09, Color("16264f"))
	draw_arc(c + Vector2(0, r * 0.05), r * 0.2, 0.15 * PI, 0.85 * PI, 12, Color("16264f"), r * 0.05)
	# Little star sparkles
	_draw_star(c + Vector2(r * 0.75, -r * 0.6), r * 0.16, Color("ffffff"))
	_draw_star(c + Vector2(-r * 0.75, r * 0.3), r * 0.12, Color("ffffff"))


func _draw_star(center: Vector2, r: float, col: Color) -> void:
	var pts: PackedVector2Array = PackedVector2Array()
	for i in 10:
		var ang: float = -PI / 2.0 + float(i) * PI / 5.0
		var rr: float = r if i % 2 == 0 else r * 0.45
		pts.append(center + Vector2(cos(ang), sin(ang)) * rr)
	draw_colored_polygon(pts, col)


func _draw_quill(c: Vector2, r: float) -> void:
	# Professor Quill: old mentor, long white beard, glasses, robe.
	draw_circle(c + Vector2(0, r * 0.5), r * 0.55, Color("5a189a"))
	_face(c, r, Color("ffdbac"))
	# White hair + long beard
	draw_arc(c + Vector2(0, -r * 0.25), r * 0.55, PI, TAU, 16, Color("ffffff"), r * 0.14)
	var beard: PackedVector2Array = PackedVector2Array([
		c + Vector2(-r * 0.4, -r * 0.05), c + Vector2(r * 0.4, -r * 0.05),
		c + Vector2(r * 0.12, r * 0.85), c + Vector2(-r * 0.12, r * 0.85)])
	draw_colored_polygon(beard, Color("ffffff"))
	# Glasses
	draw_arc(c + Vector2(-r * 0.2, -r * 0.3), r * 0.14, 0, TAU, 12, Color("16264f"), r * 0.04)
	draw_arc(c + Vector2(r * 0.2, -r * 0.3), r * 0.14, 0, TAU, 12, Color("16264f"), r * 0.04)
	# Feather quill in hand
	draw_line(c + Vector2(r * 0.5, r * 0.3), c + Vector2(r * 0.75, -r * 0.4), Color("ffffff"), r * 0.06)


func _draw_guardian(c: Vector2, r: float) -> void:
	# Number Guardian: friendly stone golem shaped around a big "7".
	draw_circle(c + Vector2(0, r * 0.15), r * 0.8, Color("7b8aa0"))
	draw_circle(c + Vector2(0, r * 0.15), r * 0.62, Color("9aa8bd"))
	# Crown of numbers
	_draw_star(c + Vector2(0, -r * 0.75), r * 0.2, Color("ffd166"))
	# Eyes (determined but friendly)
	draw_circle(c + Vector2(-r * 0.22, -r * 0.05), r * 0.09, Color("16264f"))
	draw_circle(c + Vector2(r * 0.22, -r * 0.05), r * 0.09, Color("16264f"))
	draw_arc(c + Vector2(0, r * 0.12), r * 0.18, 0.15 * PI, 0.85 * PI, 12, Color("16264f"), r * 0.05)
	# Big 7 on the chest
	var font: Font = ThemeDB.fallback_font
	draw_string(font, c + Vector2(0, r * 0.75), "7", HORIZONTAL_ALIGNMENT_CENTER, r * 0.6, int(r * 1.1), Color("ffd166"))


func _draw_pet(c: Vector2, r: float, which: String) -> void:
	var col: Color = PET_COLORS.get(which, Color("f4a259"))
	# Ears
	var ear_l: PackedVector2Array = PackedVector2Array([
		c + Vector2(-r * 0.45, -r * 0.25), c + Vector2(-r * 0.15, -r * 0.55), c + Vector2(-r * 0.05, -r * 0.2)])
	var ear_r: PackedVector2Array = PackedVector2Array([
		c + Vector2(r * 0.45, -r * 0.25), c + Vector2(r * 0.15, -r * 0.55), c + Vector2(r * 0.05, -r * 0.2)])
	draw_colored_polygon(ear_l, col)
	draw_colored_polygon(ear_r, col)
	# Head + body
	draw_circle(c + Vector2(0, -r * 0.1), r * 0.5, col)
	draw_circle(c + Vector2(0, r * 0.5), r * 0.45, col.darkened(0.08))
	# Eyes + nose
	draw_circle(c + Vector2(-r * 0.18, -r * 0.15), r * 0.07, Color("16264f"))
	draw_circle(c + Vector2(r * 0.18, -r * 0.15), r * 0.07, Color("16264f"))
	draw_circle(c + Vector2(0, r * 0.02), r * 0.06, Color("f72585"))
	if which == "owl":
		draw_circle(c + Vector2(-r * 0.18, -r * 0.15), r * 0.16, Color(1, 1, 1, 0.0))
		draw_arc(c + Vector2(-r * 0.18, -r * 0.15), r * 0.15, 0, TAU, 12, Color("ffffff"), r * 0.05)
		draw_arc(c + Vector2(r * 0.18, -r * 0.15), r * 0.15, 0, TAU, 12, Color("ffffff"), r * 0.05)
