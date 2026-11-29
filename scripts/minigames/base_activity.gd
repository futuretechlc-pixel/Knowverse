class_name BaseActivity
extends Control
## Shared mini-game contract (KNV-05, doc §5.3). Every template extends this
## and implements the lifecycle; the host only talks to this interface.
##   initialize(config) -> start_game() -> pause_game()/resume_game()
##   -> finish_game(result) -> reset_game() -> cleanup()
## Emits activity_finished(result) exactly once per run.

signal activity_finished(result: ActivityResult)

const STATE_IDLE: String = "idle"
const STATE_RUNNING: String = "running"
const STATE_PAUSED: String = "paused"
const STATE_FINISHED: String = "finished"

var config: Dictionary = {}
var stage: Dictionary = {}
var state: String = STATE_IDLE
var result: ActivityResult = null
var _finished_emitted: bool = false


func initialize(p_config: Dictionary) -> void:
	config = p_config
	stage = p_config.get("stage", {})
	result = ActivityResult.new()
	result.activity_id = str(p_config.get("template_id", "unknown"))
	result.stage_id = str(stage.get("stage_id", ""))
	result.content_version = int(stage.get("content_version", 1))
	result.started_at = int(Time.get_unix_time_from_system())
	_build_ui()


func start_game() -> void:
	if state != STATE_IDLE:
		return
	state = STATE_RUNNING


func pause_game() -> void:
	if state == STATE_RUNNING:
		state = STATE_PAUSED
		_on_paused()


func resume_game() -> void:
	if state == STATE_PAUSED:
		state = STATE_RUNNING
		_on_resumed()


func finish_game(p_result: ActivityResult) -> void:
	if state == STATE_FINISHED:
		return
	state = STATE_FINISHED
	result = p_result
	result.completed_at = int(Time.get_unix_time_from_system())
	if not _finished_emitted:
		_finished_emitted = true
		activity_finished.emit(result)


func reset_game() -> void:
	state = STATE_IDLE
	_finished_emitted = false
	result = ActivityResult.new()
	result.activity_id = str(config.get("template_id", "unknown"))
	result.stage_id = str(stage.get("stage_id", ""))
	result.content_version = int(stage.get("content_version", 1))
	result.started_at = int(Time.get_unix_time_from_system())
	_build_ui()


func cleanup() -> void:
	queue_free()


func is_running() -> bool:
	return state == STATE_RUNNING


## --- Hooks for subclasses (override; base versions are safe no-ops) ---
func _build_ui() -> void:
	pass


func _on_paused() -> void:
	pass


func _on_resumed() -> void:
	pass


func _t(key: String) -> String:
	var loc: Node = get_node_or_null("/root/LocaleService")
	if loc != null:
		return loc.t(key)
	return key


func _audio() -> Node:
	return get_node_or_null("/root/AudioService")


func _skills() -> Array:
	return stage.get("skills", [])
