class_name PilotTheme
extends RefCounted
## Pilot light calm theme (Ahmed-approved direction): one base + one
## accent per kingdom, max 3 flat chrome colors per screen. All pilot UI
## must read colors ONLY from these constants — never hard-code a hex
## elsewhere. Feedback green/red are the only functional exceptions
## (muted). Text that sits directly on drawn art (hub sky, kingdom
## backgrounds) stays white with a shadow — see add_text_shadow() — the
## art stays, so the text treatment over it stays too.
## PUBLIC API IS FROZEN for the pilot: do not rename/remove constants or
## functions; the question-type activities depend on them.

# Chrome (3 colors): light warm base, dark slate ink, one accent/kingdom.
const BASE: Color = Color("f7f5f0")
const CARD_BG: Color = Color("ffffff")
const INK: Color = Color("2e3440")
# Language accent: calm muted slate-teal. Finalized for the pilot:
# white text on it is 5.71:1, and it on white is 5.71:1 (AA >= 4.5).
const ACCENT_LANGUAGE: Color = Color("3f6d7a")
# Secondary text on light surfaces (7.53:1 on white, 6.91:1 on BASE).
const MUTED: Color = Color("4a5568")

# Feedback only (muted). White text on either passes AA (SUCCESS 5.13:1,
# ERROR 5.62:1); the same colors as text on white also pass (5.13 / 5.62).
const SUCCESS: Color = Color("2e7d32")
const ERROR: Color = Color("c62828")

const ACCENTS: Dictionary = {
	"language": ACCENT_LANGUAGE,
}


static func accent_for(kingdom_id: String) -> Color:
	return ACCENTS.get(kingdom_id, ACCENT_LANGUAGE)


## WCAG 2.x contrast ratio between two colors. Must be >= 4.5 for AA
## normal text (the question card requirement).
static func contrast_ratio(fg: Color, bg: Color) -> float:
	var l1: float = _luminance(fg)
	var l2: float = _luminance(bg)
	var hi: float = maxf(l1, l2)
	var lo: float = minf(l1, l2)
	return (hi + 0.05) / (lo + 0.05)


static func _luminance(c: Color) -> float:
	var r: float = _linear(c.r)
	var g: float = _linear(c.g)
	var b: float = _linear(c.b)
	return 0.2126 * r + 0.7152 * g + 0.0722 * b


static func _linear(v: float) -> float:
	if v <= 0.03928:
		return v / 12.92
	return pow((v + 0.055) / 1.055, 2.4)


## Flat muted full-screen background for the pilot flow (splash, home):
## a plain BASE panel, no picture behind the text. The drawn art that
## belongs on the screen (NOVA, Explorer) is added on top of it.
static func flat_background(parent: Control) -> ColorRect:
	var bg: ColorRect = ColorRect.new()
	bg.color = BASE
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(bg)
	return bg


## Soft dark shadow that keeps white text readable where it sits directly
## on drawn art (hub sky, kingdom backgrounds). Same values the living
## hub used before the pilot theme existed.
static func add_text_shadow(l: Label) -> void:
	l.add_theme_color_override("font_shadow_color", Color(0.09, 0.15, 0.31, 0.55))
	l.add_theme_constant_override("shadow_offset_x", 2)
	l.add_theme_constant_override("shadow_offset_y", 2)
