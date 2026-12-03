extends Control
## Activity host (KNV-05): loads the stage, instantiates the right template
## by template_id, runs the shared lifecycle, awards the result, and shows
## the end-of-stage overlay (stars, coins, next / replay / hub).
## Template map: quiz -> QuizActivity, puzzle_drag_drop -> PuzzleActivity,
## number_run -> NumberRunActivity, mixed -> MixedStageActivity.

const TEMPLATES: Dictionary = {
	"quiz": "res://scripts/minigames/quiz_activity.gd",
	"puzzle_drag_drop": "res://scripts/minigames/puzzle_activity.gd",
	"number_run": "res://scripts/minigames/number_run_activity.gd",
	"mixed": "res://scripts/minigames/mixed_stage_activity.gd",
}

var _activity: BaseActivity = null
var _stage: Dictionary = {}
var _overlay: PanelContainer = null


func _ready() -> void:
	UiKit.apply_locale(self)
	var app: Node = get_node_or_null("/root/AppState")
	var stage_id: String = str(app.pending_stage_id) if app != null else ""
	var content: Node = get_node_or_null("/root/ContentService")
	if content == null or stage_id == "":
		push_error("ActivityHost: no stage requested")
		_back_to_region()
		return
	_stage = content.get_stage(stage_id)
	if _stage.is_empty():
		push_error("ActivityHost: unknown stage %s" % stage_id)
		_back_to_region()
		return
	ArtFactory.background(self, str(_stage.get("region_id", "forest")))
	var template_id: String = str(_stage.get("template_id", ""))
	var script_path: String = str(TEMPLATES.get(template_id, ""))
	if script_path == "":
		push_error("ActivityHost: no template for %s" % template_id)
		_back_to_region()
		return
	var script: GDScript = load(script_path)
	_activity = script.new()
	_activity.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_activity)
	_activity.activity_finished.connect(_on_activity_finished)
	_activity.initialize({"stage": _stage, "template_id": template_id})
	_activity.start_game()


func _on_activity_finished(result: ActivityResult) -> void:
	if result.completion_state == "abandoned":
		_back_to_region()
		return
	var prog: Node = get_node_or_null("/root/ProgressService")
	var award: Dictionary = {"stars": 0, "coins": 0, "new_best": false}
	if prog != null:
		award = prog.award(result.to_dict())
	var audio: Node = get_node_or_null("/root/AudioService")
	if audio != null:
		audio.play_reward()
	_show_result_overlay(result, award)


func _show_result_overlay(result: ActivityResult, award: Dictionary) -> void:
	var center: CenterContainer = CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	_overlay = UiKit.card(center)
	_overlay.custom_minimum_size = Vector2(600, 640)
	var col: VBoxContainer = UiKit.vbox(_overlay, 16)
	var seq: int = int(_stage.get("sequence_number", 0))
	if seq == 10:
		var g: CharacterArt = CharacterArt.new()
		g.custom_minimum_size = Vector2(150, 150)
		g.setup("guardian")
		g.happy = true
		col.add_child(g)
		UiKit.label(col, _t(str((_stage.get("locale_keys", {}) as Dictionary).get("guardian_defeated", "FEEDBACK.GUARDIAN_DEFEATED"))), 30, UiKit.COLOR_TEXT_DARK)
	else:
		var nova: CharacterArt = CharacterArt.new()
		nova.custom_minimum_size = Vector2(150, 150)
		nova.setup("nova")
		nova.happy = true
		col.add_child(nova)
	UiKit.label(col, _t("FEEDBACK.STAGE_COMPLETE"), 36, UiKit.COLOR_TEXT_DARK)
	var stars_row_ctl: HBoxContainer = ArtFactory.stars_row(col, int(award.get("stars", 0)), 64)
	UiKit.label(col, "%s: %d" % [_t("FEEDBACK.STARS_EARNED"), int(award.get("stars", 0))], 28, UiKit.COLOR_TEXT_DARK)
	var coins_label: Label = UiKit.label(col, "%s: +%d" % [_t("FEEDBACK.COINS_EARNED"), int(award.get("coins", 0))], 28, UiKit.COLOR_TEXT_DARK)
	UiKit.label(col, "%s: %d%%" % [_t("UI.SCORE"), int(result.accuracy() * 100.0)], 24, Color("4a5568"))
	var next_btn: TextureButton = UiKit.button(col, _t("FEEDBACK.NEXT_STAGE"), 30, UiKit.COLOR_PRIMARY)
	next_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var seq2: int = int(_stage.get("sequence_number", 0))
	var content: Node = get_node_or_null("/root/ContentService")
	var next_stage: Dictionary = {}
	if content != null:
		for st in content.get_region_stages(str(_stage.get("region_id", ""))):
			if int(st.get("sequence_number", 0)) == seq2 + 1:
				next_stage = st
	if next_stage.is_empty():
		ArtFactory.set_button_text(next_btn, _t("FEEDBACK.BACK_TO_HUB"))
		next_btn.pressed.connect(func() -> void: _goto("res://scenes/hub/living_hub.tscn"))
	else:
		next_btn.pressed.connect(func() -> void:
			var router: Node = get_node_or_null("/root/SceneRouter")
			if router != null:
				router.goto_activity(str(next_stage.get("stage_id", ""))))
	var replay_btn: TextureButton = UiKit.button(col, _t("FEEDBACK.REPLAY_STAGE"), 28, Color("2b4a7f"))
	replay_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	replay_btn.pressed.connect(func() -> void:
		var router2: Node = get_node_or_null("/root/SceneRouter")
		if router2 != null:
			router2.goto_activity(str(_stage.get("stage_id", ""))))
	var hub_btn: TextureButton = UiKit.button(col, _t("FEEDBACK.BACK_TO_HUB"), 28, UiKit.COLOR_ACCENT)
	hub_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hub_btn.pressed.connect(func() -> void: _goto("res://scenes/hub/living_hub.tscn"))
	# VFX: reward bursts + stage-complete celebration, fired once the
	# overlay has laid out (one frame) so the bursts land on the real
	# stars row / coins label positions.
	var stars_n: int = int(award.get("stars", 0))
	await get_tree().process_frame
	if not is_instance_valid(_overlay):
		return
	if stars_n > 0:
		PilotFx.burst_over(_overlay, stars_row_ctl, PilotFx.STAR_TEXTURE, 8 * stars_n, 80.0, 0.07)
	PilotFx.burst_over(_overlay, coins_label, PilotFx.COIN_TEXTURE, 16, 70.0, 0.07)
	PilotFx.celebrate(_overlay, stars_n)


func _t(key: String) -> String:
	var loc: Node = get_node_or_null("/root/LocaleService")
	return loc.t(key) if loc != null else key


func _back_to_region() -> void:
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto_region(str(_stage.get("region_id", "number_forest")))
	else:
		_goto("res://scenes/kingdoms/math_region.tscn")


func _goto(path: String) -> void:
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router != null:
		router.goto(path)
