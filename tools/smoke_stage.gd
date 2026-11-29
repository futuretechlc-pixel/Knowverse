extends SceneTree
## tools/smoke_stage.gd — headless smoke boot of one activity stage.
## Run: godot --headless --path . -s tools/smoke_stage.gd -- stage=math_r1_s01
## Instantiates the activity host for the stage, lets it run ~3 seconds,
## and reports the activity state. Exits 0 on clean run.

var _stage_id: String = "math_r1_s01"


func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("stage="):
			_stage_id = arg.trim_prefix("stage=")
	# Autoloads are normally present; create them if this run lacks them.
	var order: Array = [
		["SaveService", "res://scripts/core/save_service.gd"],
		["LocaleService", "res://scripts/core/locale_service.gd"],
		["AudioService", "res://scripts/core/audio_service.gd"],
		["ContentService", "res://scripts/core/content_service.gd"],
		["ProgressService", "res://scripts/core/progress_service.gd"],
		["AppState", "res://scripts/core/app_state.gd"],
		["SceneRouter", "res://scripts/core/scene_router.gd"],
	]
	for entry in order:
		if root.get_node_or_null(entry[0]) == null:
			var node: Node = load(entry[1]).new()
			node.name = entry[0]
			root.add_child(node)
	await process_frame
	root.get_node("AppState").pending_stage_id = _stage_id
	var host: Node = load("res://scenes/minigames/activity_host.tscn").instantiate()
	root.add_child(host)
	for i in 180:
		await process_frame
	var act: Node = null
	for child in host.get_children():
		if child is BaseActivity:
			act = child
	if act == null:
		print("SMOKE FAIL: no activity instantiated for %s" % _stage_id)
		quit(1)
		return
	print("SMOKE OK: stage=%s template=%s state=%s children=%d" % [_stage_id, str(act.config.get("template_id", "?")), act.state, act.get_child_count()])
	quit(0)
