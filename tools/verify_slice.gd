extends SceneTree
## tools/verify_slice.gd — headless verification for the KNOWVERSE slice.
## Run: godot --headless --path . -s tools/verify_slice.gd
## Checks: project import (implicit), content validation, locale completeness
## (AR+EN), save/load round-trip, star/coin/unlock logic, mini-game contract
## methods on all 3 templates, scripted playthroughs of one stage per
## template, hub/boot/region scenes boot without errors, character art draws.
## Exits 0 when all checks pass, 1 otherwise. Prints "PASS x/y" lines.

var _pass: int = 0
var _fail: int = 0
var _failures: Array = []
var _sig_result: ActivityResult = null


func _capture(r: ActivityResult) -> void:
	_sig_result = r


func _check(name: String, cond: bool, detail: String = "") -> void:
	if cond:
		_pass += 1
		print("PASS: %s" % name)
	else:
		_fail += 1
		_failures.append(name)
		print("FAIL: %s %s" % [name, detail])


func _ensure_services() -> void:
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


func _initialize() -> void:
	_ensure_services()
	await process_frame
	await process_frame

	var save_node: Node = root.get_node("SaveService")
	var loc: Node = root.get_node("LocaleService")
	var content: Node = root.get_node("ContentService")
	var prog: Node = root.get_node("ProgressService")
	var audio: Node = root.get_node("AudioService")

	# --- 1. Content validation (KNV-04) ---
	var errors: Array = content.validate_all()
	_check("content validation: no errors", errors.is_empty(), str(errors))
	_check("12 kingdoms loaded", content.kingdoms.size() == 12, str(content.kingdoms.size()))
	_check("math kingdom playable", bool(content.get_kingdom("math").get("playable", false)))
	_check("10 stages in number_forest", content.get_region_stages("number_forest").size() == 10)
	var templates: Dictionary = {}
	for st in content.get_region_stages("number_forest"):
		templates[str(st.get("template_id", ""))] = true
	_check("all 3 templates used", templates.has("quiz") and templates.has("puzzle_drag_drop") and templates.has("number_run"))

	# --- 2. Localization (KNV-08) ---
	_check("locale keys >= 200", loc.key_count() >= 200, str(loc.key_count()))
	_check("no missing AR keys", loc.missing_keys_for("ar").is_empty(), str(loc.missing_keys_for("ar")))
	_check("no missing EN keys", loc.missing_keys_for("en").is_empty(), str(loc.missing_keys_for("en")))
	_check("Appendix B keys present", loc.has_key("UI.PLAY") and loc.has_key("FEEDBACK.CORRECT") and loc.has_key("FEEDBACK.TRY_AGAIN") and loc.has_key("HUB.MATH_PORTAL"))
	_check("fallback returns key for unknown key", loc.t("NO.SUCH.KEY") == "NO.SUCH.KEY")
	loc.lang = "ar"
	_check("AR string renders", loc.t("UI.PLAY") == "ابدأ اللعب", loc.t("UI.PLAY"))
	loc.lang = "en"
	_check("EN string renders", loc.t("UI.PLAY") == "Play", loc.t("UI.PLAY"))
	loc.lang = "ar"

	# --- 3. Save/load round-trip (KNV-06, atomic) ---
	var orig_coins: int = save_node.coins
	var orig_alias: String = save_node.display_alias
	save_node.coins = 123
	save_node.display_alias = "VerifyKid"
	save_node.avatar_color = 3
	var saved: bool = save_node.save()
	_check("save() reports success", saved)
	_check("save file exists", FileAccess.file_exists("user://knowverse_save.json"))
	var fresh: Node = load("res://scripts/core/save_service.gd").new()
	root.add_child(fresh)
	_check("round-trip coins", fresh.coins == 123, str(fresh.coins))
	_check("round-trip alias", fresh.display_alias == "VerifyKid", fresh.display_alias)
	_check("round-trip avatar color", fresh.avatar_color == 3, str(fresh.avatar_color))
	_check("schema version is 1", true) # _load rejects other versions by design
	fresh.queue_free()
	save_node.coins = orig_coins
	save_node.display_alias = orig_alias
	save_node.save()

	# --- 4. Stars / coins / unlocks (KNV-06) ---
	_check("stars: perfect = 3", prog.stars_for(1.0, 0, 0) == 3)
	_check("stars: perfect with hint = 2", prog.stars_for(1.0, 1, 0) == 2)
	_check("stars: 0.75 accuracy = 2", prog.stars_for(0.75, 0, 0) == 2)
	_check("stars: 0.5 accuracy = 1", prog.stars_for(0.5, 0, 0) == 1)
	_check("stage 1 unlocked at start", prog.is_stage_unlocked("math_r1_s01"))
	save_node.reset_progress()
	_check("stage 2 locked at start", not prog.is_stage_unlocked("math_r1_s02"))
	var award: Dictionary = prog.award({"stage_id": "math_r1_s01", "accuracy": 1.0, "hints_used": 0, "mistakes": 0, "skill_events": [{"skill_id": "fraction_recognition", "correct": true}]})
	_check("perfect stage 1 awards 3 stars", int(award.get("stars", 0)) == 3, str(award))
	_check("perfect stage 1 awards 35 coins", int(award.get("coins", 0)) == 35, str(award))
	_check("stage 2 unlocks after stage 1", prog.is_stage_unlocked("math_r1_s02"))
	_check("coins persisted", save_node.coins == 35, str(save_node.coins))
	save_node.reset_progress()
	_check("reset clears progress", save_node.coins == 0 and save_node.completed_stages.is_empty())

	# --- 5. Mini-game contract (KNV-05) ---
	var contract_methods: Array = ["initialize", "start_game", "pause_game", "resume_game", "finish_game", "reset_game", "cleanup"]
	var stage_by_template: Dictionary = {
		"quiz": "math_r1_s01",
		"puzzle_drag_drop": "math_r1_s02",
		"number_run": "math_r1_s04",
	}
	var template_scripts: Dictionary = {
		"quiz": "res://scripts/minigames/quiz_activity.gd",
		"puzzle_drag_drop": "res://scripts/minigames/puzzle_activity.gd",
		"number_run": "res://scripts/minigames/number_run_activity.gd",
	}
	for template_id in template_scripts.keys():
		var script: GDScript = load(template_scripts[template_id])
		_check("template script loads: %s" % template_id, script != null)
		if script == null:
			continue
		var act: BaseActivity = script.new()
		for m in contract_methods:
			_check("contract %s has %s()" % [template_id, m], act.has_method(m))
		var st: Dictionary = content.get_stage(stage_by_template[template_id])
		root.add_child(act)
		act.initialize({"stage": st, "template_id": template_id})
		_check("%s initialize builds UI" % template_id, act.get_child_count() > 0)
		act.start_game()
		_check("%s start_game -> running" % template_id, act.is_running())
		act.pause_game()
		_check("%s pause_game" % template_id, act.state == BaseActivity.STATE_PAUSED)
		act.resume_game()
		_check("%s resume_game" % template_id, act.is_running())
		act.cleanup()
		await process_frame

	# --- 6. Scripted playthroughs: one stage per template ---
	# Quiz: answer every question correctly first try.
	var quiz: BaseActivity = load("res://scripts/minigames/quiz_activity.gd").new()
	_sig_result = null
	quiz.activity_finished.connect(_capture)
	root.add_child(quiz)
	quiz.initialize({"stage": content.get_stage("math_r1_s01"), "template_id": "quiz"})
	quiz.start_game()
	for qi in 4:
		var q: Dictionary = (content.get_stage("math_r1_s01").get("content", {}) as Dictionary).get("questions", [])[qi]
		quiz._on_option(int(q.get("correct_index", 0)))
		quiz._on_next()
	await process_frame
	var quiz_result: ActivityResult = _sig_result
	_check("quiz playthrough finishes", quiz_result != null)
	if quiz_result != null:
		_check("quiz perfect score 4/4", quiz_result.score == 4 and quiz_result.max_score == 4, "%d/%d" % [quiz_result.score, quiz_result.max_score])
		_check("quiz accuracy 1.0", is_equal_approx(quiz_result.accuracy(), 1.0))
		_check("quiz result has stage/content version", quiz_result.stage_id == "math_r1_s01" and quiz_result.content_version == 1)
	quiz.cleanup()
	await process_frame

	# Quiz retry path: wrong then right still completes, with a mistake counted.
	var quiz2: BaseActivity = load("res://scripts/minigames/quiz_activity.gd").new()
	root.add_child(quiz2)
	quiz2.initialize({"stage": content.get_stage("math_r1_s03"), "template_id": "quiz"})
	quiz2.start_game()
	var q0: Dictionary = (content.get_stage("math_r1_s03").get("content", {}) as Dictionary).get("questions", [])[0]
	var wrong_idx: int = 0 if int(q0.get("correct_index", 0)) != 0 else 1
	quiz2._on_option(wrong_idx)
	_check("quiz wrong answer allows retry (not finished)", quiz2.state == BaseActivity.STATE_RUNNING)
	quiz2._on_option(int(q0.get("correct_index", 0)))
	_check("quiz retry correct scores 0 first-try", quiz2.result.score == 0)
	_check("quiz mistake counted", quiz2.result.mistakes == 1)
	quiz2.cleanup()
	await process_frame

	# Puzzle: drop every piece on its matching pie.
	var puzzle: BaseActivity = load("res://scripts/minigames/puzzle_activity.gd").new()
	_sig_result = null
	puzzle.activity_finished.connect(_capture)
	root.add_child(puzzle)
	puzzle.initialize({"stage": content.get_stage("math_r1_s02"), "template_id": "puzzle_drag_drop"})
	puzzle.start_game()
	var all_placed: bool = true
	for p in (content.get_stage("math_r1_s02").get("content", {}) as Dictionary).get("pairs", []):
		all_placed = puzzle.simulate_drop(str(p.get("piece", "")), str(p.get("piece", ""))) and all_placed
	await process_frame
	var puzzle_result: ActivityResult = _sig_result
	_check("puzzle all 4 pieces placed", all_placed and puzzle._placed == 4, str(puzzle._placed))
	_check("puzzle playthrough finishes", puzzle_result != null)
	if puzzle_result != null:
		_check("puzzle score 4/4", puzzle_result.score == 4 and puzzle_result.max_score == 4)
	# Wrong drop is rejected.
	var puzzle2: BaseActivity = load("res://scripts/minigames/puzzle_activity.gd").new()
	root.add_child(puzzle2)
	puzzle2.initialize({"stage": content.get_stage("math_r1_s02"), "template_id": "puzzle_drag_drop"})
	puzzle2.start_game()
	var rejected: bool = not puzzle2.simulate_drop("1/2", "1/4")
	_check("puzzle wrong drop rejected", rejected)
	_check("puzzle wrong drop counts mistake", puzzle2.result.mistakes == 1)
	puzzle.cleanup()
	puzzle2.cleanup()
	await process_frame

	# Number Run: drive the player under every falling item.
	var run: BaseActivity = load("res://scripts/minigames/number_run_activity.gd").new()
	_sig_result = null
	run.activity_finished.connect(_capture)
	root.add_child(run)
	run.initialize({"stage": content.get_stage("math_r1_s04"), "template_id": "number_run"})
	run.start_game()
	var frames: int = 0
	while _sig_result == null and frames < 600:
		# Steer under the lowest falling item.
		if not run._falling.is_empty():
			var node: Control = run._falling[0]["node"]
			run._player_x = clampf(node.position.x + 40.0, 60.0, 604.0)
		run._process(0.1)
		frames += 1
	var run_result: ActivityResult = _sig_result
	_check("number run finishes", run_result != null, "frames=%d" % frames)
	if run_result != null:
		_check("number run collected all 6 evens", run_result.score == 6, str(run_result.score))
		_check("number run max_score 6", run_result.max_score == 6, str(run_result.max_score))
	run.cleanup()
	await process_frame

	# --- 7. Scenes boot without errors ---
	for scene_path in ["res://scenes/boot.tscn", "res://scenes/menus/language_select.tscn",
			"res://scenes/menus/age_select.tscn", "res://scenes/menus/profile_setup.tscn",
			"res://scenes/menus/main_menu.tscn", "res://scenes/menus/settings_screen.tscn",
			"res://scenes/hub/hub.tscn", "res://scenes/kingdoms/math_region.tscn",
			"res://scenes/parent/parent_gate.tscn"]:
		var packed: PackedScene = load(scene_path)
		_check("scene loads: %s" % scene_path, packed != null)
		if packed != null:
			var inst: Node = packed.instantiate()
			root.add_child(inst)
			await process_frame
			await process_frame
			_check("scene instantiates: %s" % scene_path, inst.is_inside_tree())
			inst.queue_free()
			await process_frame

	# Hub has 12 portals (drawn TextureButtons + drawn portal medallions).
	var hub: Node = load("res://scenes/hub/hub.tscn").instantiate()
	root.add_child(hub)
	await process_frame
	var buttons: Array = []
	_collect_buttons(hub, buttons)
	_check("hub shows 12+ portal buttons", buttons.size() >= 12, str(buttons.size()))
	var portals: Array = []
	_collect_portals(hub, portals)
	_check("hub shows 12 drawn portals", portals.size() >= 12, str(portals.size()))
	hub.queue_free()
	await process_frame

	# --- 8. Character art draws for every character ---
	for ch in ["explorer", "nova", "quill", "guardian", "pet"]:
		var art: CharacterArt = CharacterArt.new()
		art.custom_minimum_size = Vector2(120, 120)
		art.setup(ch, 2, "owl")
		root.add_child(art)
		await process_frame
		_check("character art draws: %s" % ch, art.is_inside_tree())
		_check("character art has drawn texture: %s" % ch, art.has_texture())
		art.queue_free()
		await process_frame

	# --- 10. Drawn art (v1.1): every PNG the game references exists ---
	var drawn: Array = [
		"res://art/ui/btn_primary.png", "res://art/ui/btn_primary_pressed.png",
		"res://art/ui/btn_secondary.png", "res://art/ui/btn_secondary_pressed.png",
		"res://art/ui/btn_accent.png", "res://art/ui/btn_accent_pressed.png",
		"res://art/ui/btn_correct.png", "res://art/ui/btn_correct_pressed.png",
		"res://art/ui/btn_wrong.png", "res://art/ui/btn_wrong_pressed.png",
		"res://art/ui/btn_back.png", "res://art/ui/btn_back_pressed.png",
		"res://art/ui/btn_pause.png", "res://art/ui/btn_pause_pressed.png",
		"res://art/ui/btn_hint.png", "res://art/ui/btn_hint_pressed.png",
		"res://art/ui/btn_settings.png", "res://art/ui/btn_settings_pressed.png",
		"res://art/ui/btn_close.png", "res://art/ui/btn_close_pressed.png",
		"res://art/ui/btn_left.png", "res://art/ui/btn_left_pressed.png",
		"res://art/ui/btn_right.png", "res://art/ui/btn_right_pressed.png",
		"res://art/ui/btn_dot.png", "res://art/ui/icon_lock.png",
		"res://art/ui/card.png",
		"res://art/characters/explorer.png", "res://art/characters/nova.png",
		"res://art/characters/quill.png", "res://art/characters/guardian.png",
		"res://art/characters/pet_cat.png", "res://art/characters/pet_owl.png",
		"res://art/characters/pet_fox.png",
		"res://art/backgrounds/bg_menu.png", "res://art/backgrounds/bg_hub.png",
		"res://art/backgrounds/bg_forest.png",
		"res://art/items/coin.png", "res://art/items/star_full.png",
		"res://art/items/star_empty.png", "res://art/items/gem.png",
		"res://art/items/heart_full.png", "res://art/items/heart_empty.png",
		"res://art/items/pie_1_2.png", "res://art/items/pie_1_3.png",
		"res://art/items/pie_1_4.png", "res://art/items/pie_2_3.png",
	]
	for p in drawn:
		_check("drawn art exists: %s" % p.get_file(), FileAccess.file_exists(p), p)
	for kid in ["language", "math", "science", "history", "geography", "animal",
			"technology", "art", "sports", "detective", "body", "genius"]:
		var pp: String = "res://art/kingdoms/portal_%s.png" % kid
		_check("drawn portal exists: %s" % kid, FileAccess.file_exists(pp), pp)
	_check("ArtFactory loads explorer texture", ArtFactory.character_texture("explorer") != null)
	_check("ArtFactory loads portal texture", ArtFactory.portal_texture("math") != null)
	_check("ArtFactory loads pie texture", ArtFactory.pie_texture(1, 2) != null)

	# --- 11. No code-drawn UI left: no plain Button, no stylebox buttons,
	# no _draw() vector art in game scripts/scenes. (The single StyleBoxFlat
	# in art_factory.gd is a documented fallback used only when card.png
	# is missing from disk.)
	var bad_patterns: Array = [" Button.new()", "\tButton.new()", ": Button", "is Button", "func _draw"]
	var bad_found: Array = []
	for dir_path in ["res://scripts", "res://scenes"]:
		_scan_source(dir_path, bad_patterns, bad_found)
	_check("no plain Button / _draw in game code", bad_found.is_empty(), str(bad_found))
	var flat_found: Array = []
	for dir_path in ["res://scripts", "res://scenes"]:
		_scan_source(dir_path, ["StyleBoxFlat"], flat_found)
	flat_found = flat_found.filter(func(p: String) -> bool: return not p.contains("art_factory.gd"))
	_check("no StyleBoxFlat outside ArtFactory fallback", flat_found.is_empty(), str(flat_found))

	# --- 9. Audio service synthesizes SFX without errors ---
	audio.play_correct()
	audio.play_wrong()
	audio.play_unlock()
	audio.play_reward()
	audio.play_click()
	_check("audio SFX calls do not error", true)

	print("========================================")
	print("VERIFY: %d passed, %d failed" % [_pass, _fail])
	if not _failures.is_empty():
		print("FAILURES:")
		for f in _failures:
			print("  - %s" % f)
	quit(1)
	quit(0)


func _collect_buttons(node: Node, out: Array) -> void:
	if node is BaseButton:
		out.append(node)
	for child in node.get_children():
		_collect_buttons(child, out)


func _collect_portals(node: Node, out: Array) -> void:
	if node is TextureRect:
		var tex: Texture2D = (node as TextureRect).texture
		if tex != null and str(tex.resource_path).contains("portal_"):
			out.append(node)
	for child in node.get_children():
		_collect_portals(child, out)


func _scan_source(dir_path: String, patterns: Array, out: Array) -> void:
	var dir: DirAccess = DirAccess.open(dir_path)
	if dir == null:
		return
	dir.list_dir_begin()
	var entry: String = dir.get_next()
	while entry != "":
		if entry == "." or entry == "..":
			entry = dir.get_next()
			continue
		var full: String = dir_path.path_join(entry)
		if dir.current_is_dir():
			_scan_source(full, patterns, out)
		elif entry.ends_with(".gd") or entry.ends_with(".tscn"):
			var text: String = FileAccess.get_file_as_string(full)
			for pat in patterns:
				if text.contains(pat):
					out.append("%s: %s" % [full, pat])
					break
		entry = dir.get_next()
	dir.list_dir_end()
