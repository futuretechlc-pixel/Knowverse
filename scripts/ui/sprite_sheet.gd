class_name SpriteSheet
extends RefCounted
## SpriteSheet (Redesign Slice 1): slices the ChatGPT hero/NOVA sheets
## into per-cell AtlasTextures. Sheet spec (user-verified):
## 1448x1086, grid 5 rows x 4 cols, every cell 362x217.
## Rows: 0 idle (2 valid frames), 1 run (4), 2 jump (2), 3 happy (2),
## 4 sad (2). Cols 2-3 of rows 0, 2, 3, 4 are EMPTY — never played.
## Cell size is computed from the actual texture so a slightly different
## export still slices evenly; the verify suite asserts 1448x1086.

const SHEET_COLS: int = 4
const SHEET_ROWS: int = 5
const EXPECTED_SIZE: Vector2 = Vector2(1448, 1086)

## 2 px guard around every cell: the ChatGPT sheets carry a 1 px dark
## grid line on each cell edge (outer sheet border + vertical dividers
## between frame columns). A 1 px inset still left a faint sub-pixel
## bleed from the sheet's y=0 grid line at the region's top edge
## (texture filtering samples a half-texel outside the region) — measured
## on 2026-12-02 as ~17% purple tint on the sky behind the Explorer.
## A 2 px inset keeps the sampler clear of every grid line. Character art
## stays at least 3 px clear of the cell edges, so a 2 px inset clips
## nothing.
const EDGE_GUARD: float = 2.0

## pose -> [row, valid frame count, frames per second]
const POSES: Dictionary = {
	"idle": [0, 2, 2.0],
	"run": [1, 4, 8.0],
	"jump": [2, 2, 6.0],
	"happy": [3, 2, 4.0],
	"sad": [4, 2, 2.0],
}


static func pose_row(pose: String) -> int:
	var spec: Array = POSES.get(pose, POSES["idle"])
	return int(spec[0])


static func pose_frame_count(pose: String) -> int:
	var spec: Array = POSES.get(pose, POSES["idle"])
	return int(spec[1])


static func pose_fps(pose: String) -> float:
	var spec: Array = POSES.get(pose, POSES["idle"])
	return float(spec[2])


static func cell_size(sheet: Texture2D) -> Vector2:
	return Vector2(sheet.get_width() / SHEET_COLS, sheet.get_height() / SHEET_ROWS)


## The valid AtlasTexture frames for one pose row. Only `count` cells
## are returned — the empty trailing cells of a row are never included.
## Each region is inset by EDGE_GUARD so the sheet's 1 px dark cell
## grid lines never render (see EDGE_GUARD above).
static func frames_for(sheet: Texture2D, pose: String) -> Array:
	var out: Array = []
	if sheet == null:
		return out
	var row: int = pose_row(pose)
	var count: int = pose_frame_count(pose)
	var cell: Vector2 = cell_size(sheet)
	for col in count:
		var at: AtlasTexture = AtlasTexture.new()
		at.atlas = sheet
		at.region = Rect2(
			col * cell.x + EDGE_GUARD,
			row * cell.y + EDGE_GUARD,
			cell.x - 2.0 * EDGE_GUARD,
			cell.y - 2.0 * EDGE_GUARD)
		out.append(at)
	return out


## True when every frame rect of every pose lies inside the sheet.
static func validate_sheet(sheet: Texture2D) -> bool:
	if sheet == null:
		return false
	if Vector2(sheet.get_width(), sheet.get_height()) != EXPECTED_SIZE:
		return false
	for pose in POSES.keys():
		for f in frames_for(sheet, pose):
			var r: Rect2 = (f as AtlasTexture).region
			if r.position.x < 0 or r.position.y < 0:
				return false
			if r.end.x > sheet.get_width() or r.end.y > sheet.get_height():
				return false
	return true
