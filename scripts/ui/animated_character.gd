class_name AnimatedCharacter
extends TextureRect
## AnimatedCharacter (Redesign Slice 1): a TextureRect that plays poses
## from a sprite sheet (see SpriteSheet). Looping poses run forever;
## play_pose_once() plays a pose once, then returns to idle.
## Taps on the character are handled here and accepted so the hub's
## ground-tap handler does not also fire.

signal pose_finished(pose: String)
## Emitted when a tap on the character starts a pose ("happy" / "jump"),
## so the hub can pop a star / play a sound at the same moment.
signal character_tapped(pose: String)

var current_pose: String = "idle"

var _sheet: Texture2D = null
var _frames: Array = []
var _frame_idx: int = 0
var _frame_time: float = 0.0
var _fps: float = 2.0
var _one_shot: bool = false


func setup(sheet: Texture2D, start_pose: String = "idle") -> void:
	_sheet = sheet
	mouse_filter = Control.MOUSE_FILTER_STOP
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	play_pose(start_pose)


func play_pose(pose: String) -> void:
	if _sheet == null:
		return
	current_pose = pose
	_frames = SpriteSheet.frames_for(_sheet, pose)
	_fps = SpriteSheet.pose_fps(pose)
	_frame_idx = 0
	_frame_time = 0.0
	_one_shot = false
	if not _frames.is_empty():
		texture = _frames[0]


## Play a pose once (happy / jump), then return to idle and emit
## pose_finished. Ignored while another one-shot is playing.
func play_pose_once(pose: String) -> void:
	if _one_shot or _sheet == null:
		return
	play_pose(pose)
	_one_shot = true


func is_playing_once() -> bool:
	return _one_shot


func _process(delta: float) -> void:
	if _frames.is_empty() or _frames.size() == 1:
		return
	_frame_time += delta
	var frame_len: float = 1.0 / maxf(_fps, 0.1)
	while _frame_time >= frame_len:
		_frame_time -= frame_len
		_frame_idx += 1
		if _frame_idx >= _frames.size():
			if _one_shot:
				_one_shot = false
				var done_pose: String = current_pose
				play_pose("idle")
				pose_finished.emit(done_pose)
				return
			_frame_idx = 0
		texture = _frames[_frame_idx]


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_LEFT and mb.pressed:
			accept_event()
			if mb.double_click:
				play_pose_once("jump")
				character_tapped.emit("jump")
			else:
				play_pose_once("happy")
				character_tapped.emit("happy")
	elif event is InputEventScreenTouch:
		var st: InputEventScreenTouch = event as InputEventScreenTouch
		if st.pressed:
			accept_event()
			play_pose_once("happy")
			character_tapped.emit("happy")
