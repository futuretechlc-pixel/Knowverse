extends Node
## Autoload SceneRouter (KNV-02, doc §12.3): safe scene transitions.
## Guards against double-taps firing two changes in the same frame.

var _transitioning: bool = false


func goto(scene_path: String) -> void:
	if _transitioning:
		return
	if not ResourceLoader.exists(scene_path):
		push_error("SceneRouter: scene does not exist: %s" % scene_path)
		return
	_transitioning = true
	# VFX: short fade (overlay tween, 0.25s each way) on every pilot
	# scene change. The overlay lives on the tree root, so it survives
	# the swap; input is never blocked longer than the fade itself —
	# the overlay ignores mouse input and the _transitioning guard only
	# drops duplicate navigation taps.
	var overlay: ColorRect = PilotFx.fade_overlay(get_tree())
	var tw: Tween = overlay.create_tween()
	tw.tween_property(overlay, "modulate:a", 1.0, PilotFx.FADE_TIME)
	await tw.finished
	get_tree().change_scene_to_file(scene_path)
	# change_scene_to_file is deferred; wait until the new scene is in
	# the tree, bring the overlay back to the front, then fade it out.
	await get_tree().process_frame
	await get_tree().process_frame
	get_tree().root.move_child(overlay, get_tree().root.get_child_count() - 1)
	var tw2: Tween = overlay.create_tween()
	tw2.tween_property(overlay, "modulate:a", 0.0, PilotFx.FADE_TIME)
	await tw2.finished
	overlay.queue_free()
	_transitioning = false


func goto_activity(stage_id: String) -> void:
	var app: Node = get_node_or_null("/root/AppState")
	if app != null:
		app.pending_stage_id = stage_id
	goto("res://scenes/minigames/activity_host.tscn")


func goto_region(region_id: String) -> void:
	var app: Node = get_node_or_null("/root/AppState")
	if app != null:
		app.selected_region_id = region_id
	goto("res://scenes/kingdoms/math_region.tscn")


func goto_kingdom(kingdom_id: String) -> void:
	var app: Node = get_node_or_null("/root/AppState")
	if app != null:
		app.selected_kingdom_id = kingdom_id
	goto("res://scenes/kingdoms/math_kingdom.tscn")


func goto_math_kingdom() -> void:
	goto_kingdom("math")


func goto_hub() -> void:
	# Redesign Slice 1: the living hub is the entry hub now. The classic
	# hub (scenes/hub/hub.tscn) is kept intact, just no longer routed to.
	goto("res://scenes/hub/living_hub.tscn")


func goto_main_menu() -> void:
	goto("res://scenes/menus/main_menu.tscn")


func is_transitioning() -> bool:
	return _transitioning
