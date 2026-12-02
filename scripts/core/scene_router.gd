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
	get_tree().change_scene_to_file(scene_path)
	# change_scene_to_file is deferred; clear the guard next frame.
	await get_tree().process_frame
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
