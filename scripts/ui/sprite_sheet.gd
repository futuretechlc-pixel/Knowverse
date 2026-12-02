class_name SpriteSheet
extends RefCounted
## SpriteSheet (Redesign Slice 1): slices the ChatGPT hero/NOVA sheets
## into per-cell AtlasTextures.
##
## THE SHEETS DO NOT USE A UNIFORM GRID. Measured from the PNGs
## (2026-12-02, full-width dark-pixel scan incl. semi-transparent
## pixels): the strips are 199-229 px tall and the 1-2 px dark
## separator lines sit at y=228/458/658/860 (hero) and
## y=228-229/457-459/674-675/873-874 (nova) — up to 24 px off the
## assumed uniform 217.2 grid — with 2 px vertical separators at
## x=361-362/723-724/1085-1086 and a 1 px dark border at x=0,
## y=0, y=1085 (x=1447 on nova). Slicing on the assumed grid put
## the separators INSIDE the regions: the run row showed the y=228
## line, the jump row the y=458 line, and the happy row y=658 (a
## semi-transparent line, alpha ~80 — invisible to opaque-only
## scans, which is why the first "clean" claim was wrong) and
## y=860. Those two happy-row lines are the 1px lines in proof
## 02_run.png (screen y=263 and y=432; the capture's strip tap
## hits the Explorer — RTL mirroring puts him on the right — so
## 02_run shows the happy pose, not the run).
## Regions are therefore sliced from the MEASURED strip bounds
## below, not from a computed grid. If the sheets are ever
## re-exported, re-measure the separators and update these tables.
## Columns are the same on both sheets: 360 px cells.
## Rows: idle 2 / run 4 / jump 2 / happy 2 / sad 2 valid frames.
## Cols 2-3 of rows 0, 2, 3, 4 are EMPTY — never played.

const SHEET_COLS: int = 4
const SHEET_ROWS: int = 5
const EXPECTED_SIZE: Vector2 = Vector2(1448, 1086)

## 2 px guard around every cell: texture filtering samples the edge
## texel and the one just outside it, so a region edge must sit at
## least 2 px from every separator line. The measured bounds below
## already exclude the separators; the guard keeps the sampler clear
## of them. Character art stays clear of the strip edges, so a 2 px
## inset clips nothing but a few pixels of decorative starburst tip.
const EDGE_GUARD: float = 2.0

## Measured strip bounds, half-open [start, end) in sheet pixels.
## "safe" is the intersection of both tables: separator-free on
## either sheet, used when the sheet cannot be identified.
const ROWS: Dictionary = {
	"hero": [[1, 228], [229, 458], [459, 658], [659, 860], [861, 1085]],
	"nova": [[1, 228], [230, 457], [460, 674], [676, 873], [875, 1085]],
	"safe": [[1, 228], [230, 457], [460, 658], [676, 860], [875, 1085]],
}
const COLS: Array = [[1, 361], [363, 723], [725, 1085], [1087, 1447]]

## Every dark separator coordinate that must not fall inside (or
## within one texel of) a frame region. "safe" is the union of both
## sheets' separators.
const ROW_SEPARATORS: Dictionary = {
	"hero": [0, 228, 458, 658, 860, 1085],
	"nova": [0, 228, 229, 457, 458, 459, 674, 675, 873, 874, 1085],
	"safe": [0, 228, 229, 457, 458, 459, 658, 674, 675, 860, 873, 874, 1085],
}
const COL_SEPARATORS: Array = [0, 361, 362, 723, 724, 1085, 1086, 1447]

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


## Which measured row table applies to this sheet, from its
## resource path ("hero_explorer_sheet" / "nova_sheet"). Unknown
## sheets use the "safe" intersection table.
static func kind_for(sheet: Texture2D) -> String:
	if sheet == null:
		return "safe"
	var p: String = str(sheet.resource_path)
	if p.contains("hero_explorer_sheet"):
		return "hero"
	if p.contains("nova_sheet"):
		return "nova"
	return "safe"


## The valid AtlasTexture frames for one pose row. Only `count` cells
## are returned — the empty trailing cells of a row are never included.
## Each region is the measured strip cell inset by EDGE_GUARD, so no
## separator line (and no filtering bleed from one) ever renders.
static func frames_for(sheet: Texture2D, pose: String) -> Array:
	var out: Array = []
	if sheet == null:
		return out
	var kind: String = kind_for(sheet)
	var rows: Array = ROWS[kind]
	var row: int = pose_row(pose)
	var count: int = pose_frame_count(pose)
	var rb: Array = rows[row]
	for col in count:
		var cb: Array = COLS[col]
		var at: AtlasTexture = AtlasTexture.new()
		at.atlas = sheet
		at.region = Rect2(
			cb[0] + EDGE_GUARD,
			rb[0] + EDGE_GUARD,
			(cb[1] - cb[0]) - 2.0 * EDGE_GUARD,
			(rb[1] - rb[0]) - 2.0 * EDGE_GUARD)
		out.append(at)
	return out


## True when no frame region contains, or sits within one texel of,
## a separator line: texture filtering samples the edge texel and
## the one just outside it, so a region edge must be at least 2 px
## from every separator.
static func regions_separator_free(sheet: Texture2D) -> bool:
	var kind: String = kind_for(sheet)
	var row_seps: Array = ROW_SEPARATORS[kind]
	for pose in POSES.keys():
		for f in frames_for(sheet, pose):
			var r: Rect2 = (f as AtlasTexture).region
			# Region covers [r.position, r.end); filtering reaches
			# one texel outside on each side.
			for y in row_seps:
				if y >= r.position.y - 1.0 and y < r.end.y + 1.0:
					return false
			for x in COL_SEPARATORS:
				if x >= r.position.x - 1.0 and x < r.end.x + 1.0:
					return false
	return true


## True when every frame rect of every pose lies inside the sheet
## and no region touches a separator line.
static func validate_sheet(sheet: Texture2D) -> bool:
	if sheet == null:
		return false
	if Vector2(sheet.get_width(), sheet.get_height()) != EXPECTED_SIZE:
		return false
	if not regions_separator_free(sheet):
		return false
	for pose in POSES.keys():
		for f in frames_for(sheet, pose):
			var r: Rect2 = (f as AtlasTexture).region
			if r.position.x < 0 or r.position.y < 0:
				return false
			if r.end.x > sheet.get_width() or r.end.y > sheet.get_height():
				return false
	return true
