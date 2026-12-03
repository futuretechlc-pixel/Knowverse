class_name PilotFx
extends RefCounted
## Shared pilot VFX helper (Workstream VFX): real-art particle bursts,
## gentle card shake / scale pop, press squash, and scene fades.
##
## Every particle burst uses CPUParticles2D with an existing drawn art
## texture (gold star, gold coin, gem) — never a code-drawn shape.
## Caps (performance requirement): at most 40 particles per burst,
## lifetime at most 1.0s. Bursts are one_shot, emit once, and free
## themselves on `finished`; no nodes are created per frame while an
## effect animates. Tweens are created once per effect, never per frame.
## If a texture file is missing the burst is skipped silently — nothing
## procedural is drawn in its place.

const STAR_TEXTURE: String = "res://art/items/star_gold.png"
const COIN_TEXTURE: String = "res://art/items/coin_gold.png"
const GEM_TEXTURE: String = "res://art/items/gem.png"

## Hard caps: never more than this many particles in one burst, never a
## longer lifetime. Callers pass smaller counts; the helper clamps.
const MAX_PARTICLES_PER_BURST: int = 40
const MAX_LIFETIME: float = 1.0
const BURST_LIFETIME: float = 0.8

## Scene fade (SceneRouter): fade out, swap scene, fade back in.
const FADE_TIME: float = 0.25

## Press squash (TextureButton): same feel as the hub's earlier squash.
const SQUASH_SCALE: Vector2 = Vector2(0.93, 0.93)
const SQUASH_DOWN_TIME: float = 0.08
const SQUASH_UP_TIME: float = 0.18

## Card pop (correct answer): gentle, never more than 7% overshoot.
const POP_SCALE: Vector2 = Vector2(1.07, 1.07)
const POP_UP_TIME: float = 0.12
const POP_DOWN_TIME: float = 0.18

## Card shake (wrong answer): short, gentle, 7px max offset, 0.25s total.
const SHAKE_OFFSET: float = 7.0
const SHAKE_STEP_TIME: float = 0.05


## One burst of real-art particles at `origin` (in `parent` local
## coords). `spread_radius` is the emission sphere radius in px,
## `particle_scale` scales the (large) art texture down to a
## particle-sized sprite. Returns the emitter, or null when the art
## texture is missing (blocked on art — nothing is drawn instead).
static func burst_at(parent: Node, texture_path: String, count: int, origin: Vector2, spread_radius: float = 90.0, particle_scale: float = 0.07) -> CPUParticles2D:
	var tex: Texture2D = ArtFactory.texture(texture_path)
	if tex == null:
		return null
	var p: CPUParticles2D = CPUParticles2D.new()
	p.amount = clampi(count, 1, MAX_PARTICLES_PER_BURST)
	p.lifetime = BURST_LIFETIME
	p.one_shot = true
	p.explosiveness = 0.9
	p.direction = Vector2(0, -1)
	p.spread = 180.0
	p.gravity = Vector2(0, 600)
	p.initial_velocity_min = 140.0
	p.initial_velocity_max = 300.0
	p.damping_min = 20.0
	p.damping_max = 60.0
	p.angular_velocity_min = -180.0
	p.angular_velocity_max = 180.0
	p.scale_amount_min = particle_scale * 0.7
	p.scale_amount_max = particle_scale * 1.2
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = spread_radius
	p.texture = tex
	p.position = origin
	p.finished.connect(p.queue_free)
	parent.add_child(p)
	p.emitting = true
	return p


## Burst centred on `target` (a descendant of `parent`). Falls back to
## the parent centre when the target is not in the tree yet.
static func burst_over(parent: Control, target: Control, texture_path: String, count: int, spread_radius: float = 90.0, particle_scale: float = 0.07) -> CPUParticles2D:
	var origin: Vector2 = parent.size * 0.5
	if target.is_inside_tree() and parent.is_inside_tree():
		origin = parent.make_canvas_position_local(target.get_global_rect().get_center())
	return burst_at(parent, texture_path, count, origin, spread_radius, particle_scale)


## Gentle scale pop on a control (correct answer on the question card).
## Pivot is the control centre; size/position/layout are untouched.
static func pop(control: Control) -> void:
	_kill_tween(control, "pilotfx_tween")
	control.pivot_offset = control.size * 0.5
	var tw: Tween = control.create_tween()
	tw.tween_property(control, "scale", POP_SCALE, POP_UP_TIME).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(control, "scale", Vector2.ONE, POP_DOWN_TIME).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	control.set_meta("pilotfx_tween", tw)


## Short gentle horizontal shake on a control (wrong answer on the
## question card). Absolute position targets, so a container re-sort
## mid-shake cannot leave the control offset; it always ends exactly
## where it started.
static func shake(control: Control) -> void:
	_kill_tween(control, "pilotfx_shake_tween")
	var orig: Vector2 = control.position
	var tw: Tween = control.create_tween()
	var d: float = SHAKE_OFFSET
	tw.tween_property(control, "position:x", orig.x - d, SHAKE_STEP_TIME)
	tw.tween_property(control, "position:x", orig.x + d * 0.85, SHAKE_STEP_TIME)
	tw.tween_property(control, "position:x", orig.x - d * 0.55, SHAKE_STEP_TIME)
	tw.tween_property(control, "position:x", orig.x + d * 0.4, SHAKE_STEP_TIME)
	tw.tween_property(control, "position:x", orig.x, SHAKE_STEP_TIME)
	control.set_meta("pilotfx_shake_tween", tw)


## Small press squash on a TextureButton: squash on press, spring back
## on release. Connects once per button (guarded by metadata), so it is
## safe to call from the shared button factories. Sizes, positions and
## press targets are untouched — only the scale transform animates.
static func attach_press_squash(button: TextureButton) -> void:
	if button.has_meta("pilotfx_squash"):
		return
	button.set_meta("pilotfx_squash", true)
	button.button_down.connect(func() -> void:
		_kill_tween(button, "pilotfx_squash_tween")
		button.pivot_offset = button.size * 0.5
		var tw: Tween = button.create_tween()
		tw.tween_property(button, "scale", SQUASH_SCALE, SQUASH_DOWN_TIME)
		button.set_meta("pilotfx_squash_tween", tw))
	button.button_up.connect(func() -> void:
		_kill_tween(button, "pilotfx_squash_tween")
		button.pivot_offset = button.size * 0.5
		var tw: Tween = button.create_tween()
		tw.tween_property(button, "scale", Vector2.ONE, SQUASH_UP_TIME).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		button.set_meta("pilotfx_squash_tween", tw))


## Stage-complete celebration across the overlay: star bursts fanned
## across the top plus a gem burst in the middle. Bigger for more
## stars — 3 stars gets the biggest celebration. Every burst stays
## inside the per-burst cap; bursts are staggered across the overlay
## instead of one giant emitter.
static func celebrate(parent: Control, stars: int) -> void:
	var top: float = parent.size.y * 0.28
	var mid: float = parent.size.y * 0.45
	var w: float = parent.size.x
	if stars >= 3:
		burst_at(parent, STAR_TEXTURE, 24, Vector2(w * 0.2, top), 70.0, 0.07)
		burst_at(parent, STAR_TEXTURE, 24, Vector2(w * 0.5, top * 0.8), 70.0, 0.07)
		burst_at(parent, STAR_TEXTURE, 24, Vector2(w * 0.8, top), 70.0, 0.07)
		burst_at(parent, GEM_TEXTURE, 16, Vector2(w * 0.5, mid), 110.0, 0.18)
	elif stars == 2:
		burst_at(parent, STAR_TEXTURE, 18, Vector2(w * 0.3, top), 70.0, 0.07)
		burst_at(parent, STAR_TEXTURE, 18, Vector2(w * 0.7, top), 70.0, 0.07)
		burst_at(parent, GEM_TEXTURE, 10, Vector2(w * 0.5, mid), 90.0, 0.18)
	elif stars == 1:
		burst_at(parent, STAR_TEXTURE, 16, Vector2(w * 0.5, top), 80.0, 0.07)
	# 0 stars: no celebration burst (the overlay still shows the result).


## Full-screen fade overlay for scene transitions, in the pilot base
## colour. Added to the tree root (not the scene) so it survives the
## scene swap; the caller fades it in, swaps the scene, moves it to the
## front, fades it out, and frees it.
static func fade_overlay(tree: SceneTree) -> ColorRect:
	var overlay: ColorRect = ColorRect.new()
	overlay.color = PilotTheme.BASE
	overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	overlay.modulate.a = 0.0
	tree.root.add_child(overlay)
	return overlay


static func _kill_tween(control: Control, meta_key: String) -> void:
	if control.has_meta(meta_key):
		var old: Tween = control.get_meta(meta_key) as Tween
		if old != null and old.is_valid():
			old.kill()
