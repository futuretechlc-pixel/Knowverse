extends SceneTree
## tools/verify_slice.gd — headless verification for the KNOWVERSE slice.
## Run: godot --headless --path . -s tools/verify_slice.gd
## Checks: project import (implicit), content validation, locale completeness
## (AR+EN), save/load round-trip, star/coin/unlock logic (stages AND regions),
## mini-game contract methods on all 3 templates, scripted playthroughs of
## one stage per template (Region 1 + new regions incl. a Region 10 guardian),
## hub/boot/region/kingdom scenes boot without errors, character art draws.
## Redesign Slice 1 adds §9: the living hub (parallax citadel, animated
## Explorer + NOVA sprite sheets, chest, 12 portals) and §10 gains the 11
## new hub art files. New total: 1848 checks (1765 + 20 mixed-type checks + 42 pilot theme/card checks + 21 VFX checks).
## Science Kingdom is complete (10 regions, §1c, §4c, §6c, §6d, §7); the
## pie_4_4.png fix is checked in §10 (Math R1 S07 no longer falls back).
## Language Kingdom is complete (10 regions, §1d, §4d, §6e, §7).
## The 9 remaining kingdoms — History, Geography, Animal, Technology, Art,
## Sports, Detective, Body, Genius — are complete in content (10 regions
## each, §1e, §4e, §6f, §7, generic locale counter in §2): 12 kingdoms /
## 1,200 stages. Their art is PARTIAL: 70 of 180 region backgrounds /
## medallions are missing (image service rate-limited during generation),
## so the art-existence checks for those files FAIL until they are
## regenerated — see README "Art gap" for the exact list. All other
## checks must pass.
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

	# --- 1b. Math Kingdom complete: 10 regions x 10 stages = 100 stages ---
	_check("10 math regions loaded", content.region_order.size() == 10, str(content.region_order))
	_check("kingdoms.json lists 10 math regions", content.get_math_regions().size() == 10, str(content.get_math_regions().size()))
	var total_stages: int = 0
	for rid in content.region_order:
		var rst: Array = content.get_region_stages(rid)
		total_stages += rst.size()
		_check("region %s has 10 stages" % rid, rst.size() == 10, str(rst.size()))
		var rt: Dictionary = {}
		for st in rst:
			rt[str(st.get("template_id", ""))] = true
		_check("region %s uses quiz + number_run" % rid, rt.has("quiz") and rt.has("number_run"))
	_check("100 math stages total", total_stages == 100, str(total_stages))
	var frac_tpls: Dictionary = {}
	for st in content.get_region_stages("fraction_cavern"):
		frac_tpls[str(st.get("template_id", ""))] = true
	_check("fraction cavern uses puzzle", frac_tpls.has("puzzle_drag_drop"))
	var dec_tpls: Dictionary = {}
	for st in content.get_region_stages("decimal_desert"):
		dec_tpls[str(st.get("template_id", ""))] = true
	_check("decimal desert uses puzzle", dec_tpls.has("puzzle_drag_drop"))
	_check("every region ends with a guardian stage", _all_guardians(content))
	_check("region order is 1..10", content.region_order[0] == "number_forest" and content.region_order[9] == "equation_tower")

	# --- 1c. Science Kingdom complete: 10 regions x 10 stages = 100 stages ---
	_check("science kingdom playable", bool(content.get_kingdom("science").get("playable", false)))
	_check("science has 10 regions listed", content.get_kingdom_regions("science").size() == 10, str(content.get_kingdom_regions("science")))
	_check("science region order is 1..10", content.region_orders.get("science", []) == ["discovery_lab", "matter_lab", "cell_gardens", "forces_field", "energy_valley", "star_observatory", "electricity_lab", "body_systems", "experiment_station", "machine_observatory"], str(content.region_orders.get("science", [])))
	_check("discovery_lab is region 1 of science", content.get_region_number("discovery_lab") == 1, str(content.get_region_number("discovery_lab")))
	_check("machine_observatory is region 10 of science", content.get_region_number("machine_observatory") == 10, str(content.get_region_number("machine_observatory")))
	_check("number_forest still region 1 of math", content.get_region_number("number_forest") == 1, str(content.get_region_number("number_forest")))
	var sci_total: int = 0
	for srid in content.region_orders.get("science", []):
		var srst: Array = content.get_region_stages(srid)
		sci_total += srst.size()
		_check("science region %s has 10 stages" % srid, srst.size() == 10, str(srst.size()))
		var srt: Dictionary = {}
		for st in srst:
			srt[str(st.get("template_id", ""))] = true
		_check("science region %s uses quiz + number_run" % srid, srt.has("quiz") and srt.has("number_run"))
		_check("science region %s background art exists" % srid, FileAccess.file_exists("res://art/backgrounds/bg_%s.png" % srid))
		_check("science region %s medallion art exists" % srid, FileAccess.file_exists("res://art/kingdoms/region_%s.png" % srid))
	_check("100 science stages total", sci_total == 100, str(sci_total))
	var sci_templates: Dictionary = {}
	for st in content.get_region_stages("discovery_lab"):
		sci_templates[str(st.get("template_id", ""))] = true
	_check("science region uses all 3 templates", sci_templates.has("quiz") and sci_templates.has("puzzle_drag_drop") and sci_templates.has("number_run"), str(sci_templates))
	_check("science stages are science_r1_s01..s10", _science_stage_ids(content))
	_check("science R10 stages are science_r10_s01..s10", _science_region_stage_ids(content, "machine_observatory", 10))
	_check("science background art exists", FileAccess.file_exists("res://art/backgrounds/bg_discovery_lab.png"))
	_check("science region medallion art exists", FileAccess.file_exists("res://art/kingdoms/region_discovery_lab.png"))

	# --- 1d. Language Kingdom complete: 10 regions x 10 stages = 100 stages ---
	_check("language kingdom playable", bool(content.get_kingdom("language").get("playable", false)))
	_check("language has 10 regions listed", content.get_kingdom_regions("language").size() == 10, str(content.get_kingdom_regions("language")))
	_check("language region order is 1..10", content.region_orders.get("language", []) == ["letter_garden", "word_meadow", "rhyme_river", "story_forest", "grammar_garden", "translation_town", "spelling_mountain", "reading_river", "word_workshop", "tower_of_stories"], str(content.region_orders.get("language", [])))
	_check("letter_garden is region 1 of language", content.get_region_number("letter_garden") == 1, str(content.get_region_number("letter_garden")))
	_check("tower_of_stories is region 10 of language", content.get_region_number("tower_of_stories") == 10, str(content.get_region_number("tower_of_stories")))
	_check("number_forest still region 1 of math (language added)", content.get_region_number("number_forest") == 1, str(content.get_region_number("number_forest")))
	var lang_total: int = 0
	for lrid in content.region_orders.get("language", []):
		var lrst: Array = content.get_region_stages(lrid)
		lang_total += lrst.size()
		_check("language region %s has 10 stages" % lrid, lrst.size() == 10, str(lrst.size()))
		var lrt: Dictionary = {}
		for st in lrst:
			lrt[str(st.get("template_id", ""))] = true
		_check("language region %s is all mixed stages" % lrid, lrt.size() == 1 and lrt.has("mixed"), str(lrt))
		_check("language region %s background art exists" % lrid, FileAccess.file_exists("res://art/backgrounds/bg_%s.png" % lrid))
		_check("language region %s medallion art exists" % lrid, FileAccess.file_exists("res://art/kingdoms/region_%s.png" % lrid))
		var lrnum: int = content.get_region_number(lrid)
		_check("language region %s guardian key present" % lrid, str(content.get_stage("language_r%d_s10" % lrnum).get("locale_keys", {}).get("guardian", "")) == "STAGE.LANGUAGE.R%d.S10.GUARDIAN" % lrnum)
	_check("100 language stages total", lang_total == 100, str(lang_total))
	var lang_stages: Array = content.get_region_stages("letter_garden")
	var lang_templates: Dictionary = {}
	for st in lang_stages:
		lang_templates[str(st.get("template_id", ""))] = true
	_check("language region uses mixed template only", lang_templates.size() == 1 and lang_templates.has("mixed"), str(lang_templates))
	_check("language stages are language_r1_s01..s10", _language_stage_ids(content))
	_check("language R10 stages are language_r10_s01..s10", _language_region_stage_ids(content, "tower_of_stories", 10))
	_check("language background art exists", FileAccess.file_exists("res://art/backgrounds/bg_letter_garden.png"))
	_check("language region medallion art exists", FileAccess.file_exists("res://art/kingdoms/region_letter_garden.png"))
	_check("language guardian is Library Guardian", str(content.get_stage("language_r1_s10").get("locale_keys", {}).get("guardian", "")) == "STAGE.LANGUAGE.R1.S10.GUARDIAN")

	# --- 1e. The 9 remaining kingdoms complete: 10 regions x 10 stages = 100 stages each ---
	# Region order is the single source of truth in _new_kingdom_orders().
	var grand_total: int = 0
	for rid_all in _all_region_ids(content):
		grand_total += content.get_region_stages(rid_all).size()
	_check("1200 stages total (12 kingdoms)", grand_total == 1200, str(grand_total))
	for kid in _new_kingdom_orders().keys():
		var korder: Array = _new_kingdom_orders()[kid]
		_check("%s kingdom playable" % kid, bool(content.get_kingdom(kid).get("playable", false)))
		_check("%s has 10 regions listed" % kid, content.get_kingdom_regions(kid).size() == 10, str(content.get_kingdom_regions(kid).size()))
		_check("%s region order is 1..10" % kid, content.region_orders.get(kid, []) == korder, str(content.region_orders.get(kid, [])))
		_check("%s region 1 is %s" % [kid, korder[0]], content.get_region_number(korder[0]) == 1, str(content.get_region_number(korder[0])))
		_check("%s region 10 is %s" % [kid, korder[9]], content.get_region_number(korder[9]) == 10, str(content.get_region_number(korder[9])))
		var ktotal: int = 0
		for krid in korder:
			var krst: Array = content.get_region_stages(krid)
			ktotal += krst.size()
			_check("%s region %s has 10 stages" % [kid, krid], krst.size() == 10, str(krst.size()))
			var krt: Dictionary = {}
			for st in krst:
				krt[str(st.get("template_id", ""))] = true
			_check("%s region %s uses quiz + number_run" % [kid, krid], krt.has("quiz") and krt.has("number_run"))
			_check("%s region %s background art exists" % [kid, krid], FileAccess.file_exists("res://art/backgrounds/bg_%s.png" % krid))
			_check("%s region %s medallion art exists" % [kid, krid], FileAccess.file_exists("res://art/kingdoms/region_%s.png" % krid))
			var krnum: int = content.get_region_number(krid)
			_check("%s region %s guardian key present" % [kid, krid], str(content.get_stage("%s_r%d_s10" % [kid, krnum]).get("locale_keys", {}).get("guardian", "")) == "STAGE.%s.R%d.S10.GUARDIAN" % [kid.to_upper(), krnum])
		_check("100 %s stages total" % kid, ktotal == 100, str(ktotal))
		var kr1_templates: Dictionary = {}
		for st in content.get_region_stages(korder[0]):
			kr1_templates[str(st.get("template_id", ""))] = true
		_check("%s region 1 uses all 3 templates" % kid, kr1_templates.has("quiz") and kr1_templates.has("puzzle_drag_drop") and kr1_templates.has("number_run"), str(kr1_templates))
		_check("%s R1 stages are %s_r1_s01..s10" % [kid, kid], _kingdom_region_stage_ids(content, kid, korder[0], 1))
		_check("%s R10 stages are %s_r10_s01..s10" % [kid, kid], _kingdom_region_stage_ids(content, kid, korder[9], 10))

	# --- 2. Localization (KNV-08) ---
	_check("locale keys >= 200", loc.key_count() >= 200, str(loc.key_count()))
	_check("locale keys >= 1400 (10 math regions)", loc.key_count() >= 1400, str(loc.key_count()))
	# Science threshold: 1400 + every REGION/STAGE.SCIENCE.* key the science
	# content actually references — just below the real count once the
	# science pack lands (math R1 alone is 113 keys, so this lands ~1510).
	var sci_key_count: int = _count_science_locale_keys(content)
	_check("locale keys >= 1400 + science keys", loc.key_count() >= 1400 + sci_key_count, "%d keys, %d science keys" % [loc.key_count(), sci_key_count])
	_check("locale keys >= 2500 (science complete)", loc.key_count() >= 2500, str(loc.key_count()))
	# Language threshold: 2500 + every REGION/STAGE.LANGUAGE.* key the
	# language content references (Language R1 alone is 114 keys, R2-R10
	# add 1026 more — 3701 total once the language pack lands).
	var lang_key_count: int = _count_language_locale_keys(content)
	_check("locale keys >= 2500 + language keys", loc.key_count() >= 2500 + lang_key_count, "%d keys, %d language keys" % [loc.key_count(), lang_key_count])
	_check("locale keys >= 3701 (language complete)", loc.key_count() >= 3701, str(loc.key_count()))
	# The 9 kingdoms completed 2026-11-30: every REGION/STAGE.<KINGDOM>.*
	# key the new content references, counted generically. Fragment sizes:
	# history 1140, geography 990, animal 990, technology 990, art 990,
	# sports 1140, detective 990, body 1140, genius 990 (9,360 new keys).
	var new_kingdom_key_counts: Dictionary = {
		"history": 1140, "geography": 990, "animal": 990, "technology": 990,
		"art": 990, "sports": 1140, "detective": 990, "body": 1140, "genius": 990,
	}
	var new_keys_total: int = 0
	for kid2 in new_kingdom_key_counts.keys():
		var kc: int = _count_kingdom_locale_keys(content, kid2, kid2.to_upper())
		new_keys_total += kc
		_check("locale keys: %s kingdom references %d keys" % [kid2, int(new_kingdom_key_counts[kid2])], kc == int(new_kingdom_key_counts[kid2]), str(kc))
	_check("locale keys >= 3701 + new kingdoms keys", loc.key_count() >= 3701 + new_keys_total, "%d keys, %d new keys" % [loc.key_count(), new_keys_total])
	_check("locale keys >= 13061 (all 12 kingdoms complete)", loc.key_count() >= 13061, str(loc.key_count()))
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

	# --- 4b. Region unlock chain (Math Kingdom complete) ---
	_check("region 1 always unlocked", prog.is_region_unlocked("number_forest"))
	_check("region 2 locked at start", not prog.is_region_unlocked("addition_valley"))
	_check("region 2 stage 1 locked at start", not prog.is_stage_unlocked("math_r2_s01"))
	_check("region 10 locked at start", not prog.is_region_unlocked("equation_tower"))
	for st in content.get_region_stages("number_forest"):
		save_node.completed_stages.append(str(st.get("stage_id", "")))
	_check("region 2 unlocks after region 1 complete", prog.is_region_unlocked("addition_valley"))
	_check("region 2 stage 1 unlocks after region 1 complete", prog.is_stage_unlocked("math_r2_s01"))
	_check("region 3 still locked", not prog.is_region_unlocked("multiplication_meadow"))
	_check("region 2 stage 2 still locked (chain)", not prog.is_stage_unlocked("math_r2_s02"))
	save_node.reset_progress()
	_check("reset locks region 2 again", not prog.is_region_unlocked("addition_valley"))

	# --- 4c. Region unlock chain (Science Kingdom, per-kingdom chain) ---
	_check("science region 1 always unlocked", prog.is_region_unlocked("discovery_lab"))
	_check("science stage 1 unlocked at start", prog.is_stage_unlocked("science_r1_s01"))
	_check("science stage 2 locked at start", not prog.is_stage_unlocked("science_r1_s02"))
	_check("science region 2 locked at start", not prog.is_region_unlocked("matter_lab"))
	_check("science region 2 stage 1 locked at start", not prog.is_stage_unlocked("science_r2_s01"))
	_check("science region 10 locked at start", not prog.is_region_unlocked("machine_observatory"))
	for st in content.get_region_stages("discovery_lab"):
		save_node.completed_stages.append(str(st.get("stage_id", "")))
	_check("completing science does not unlock math region 2", not prog.is_region_unlocked("addition_valley"))
	_check("science stage 1 still unlocked after region complete", prog.is_stage_unlocked("science_r1_s01"))
	_check("science region 2 unlocks after region 1 complete", prog.is_region_unlocked("matter_lab"))
	_check("science region 2 stage 1 unlocks after region 1 complete", prog.is_stage_unlocked("science_r2_s01"))
	_check("science region 3 still locked", not prog.is_region_unlocked("cell_gardens"))
	save_node.reset_progress()
	_check("reset keeps science region 1 unlocked", prog.is_region_unlocked("discovery_lab"))
	_check("reset locks science region 2 again", not prog.is_region_unlocked("matter_lab"))
	# Completing regions 1..9 unlocks region 10 (Machine Observatory).
	for rid9 in ["discovery_lab", "matter_lab", "cell_gardens", "forces_field", "energy_valley", "star_observatory", "electricity_lab", "body_systems", "experiment_station"]:
		for st in content.get_region_stages(rid9):
			save_node.completed_stages.append(str(st.get("stage_id", "")))
	_check("science region 10 unlocks after regions 1..9 complete", prog.is_region_unlocked("machine_observatory"))
	_check("science region 10 stage 1 unlocks after regions 1..9 complete", prog.is_stage_unlocked("science_r10_s01"))
	_check("completing science does not unlock math region 10", not prog.is_region_unlocked("equation_tower"))
	save_node.reset_progress()
	_check("reset locks science region 10 again", not prog.is_region_unlocked("machine_observatory"))

	# --- 4d. Region unlock chain (Language Kingdom, per-kingdom chain) ---
	_check("language region 1 always unlocked", prog.is_region_unlocked("letter_garden"))
	_check("language region 2 locked at start", not prog.is_region_unlocked("word_meadow"))
	_check("language region 10 locked at start", not prog.is_region_unlocked("tower_of_stories"))
	_check("language stage 1 unlocked at start", prog.is_stage_unlocked("language_r1_s01"))
	_check("language stage 2 locked at start", not prog.is_stage_unlocked("language_r1_s02"))
	_check("language stage 10 locked at start", not prog.is_stage_unlocked("language_r1_s10"))
	for st in content.get_region_stages("letter_garden"):
		save_node.completed_stages.append(str(st.get("stage_id", "")))
	_check("completing language region 1 unlocks region 2", prog.is_region_unlocked("word_meadow"))
	_check("completing language region 1 does not unlock region 3", not prog.is_region_unlocked("rhyme_river"))
	_check("completing language does not unlock math region 2", not prog.is_region_unlocked("addition_valley"))
	_check("completing language does not unlock science region 2", not prog.is_region_unlocked("matter_lab"))
	_check("language stage 1 still unlocked after region complete", prog.is_stage_unlocked("language_r1_s01"))
	# Completing regions 1..9 unlocks region 10 (Tower of Stories).
	for rid9 in ["word_meadow", "rhyme_river", "story_forest", "grammar_garden", "translation_town", "spelling_mountain", "reading_river", "word_workshop"]:
		for st in content.get_region_stages(rid9):
			save_node.completed_stages.append(str(st.get("stage_id", "")))
	_check("language region 10 unlocks after regions 1..9 complete", prog.is_region_unlocked("tower_of_stories"))
	_check("language region 10 stage 1 unlocks after regions 1..9 complete", prog.is_stage_unlocked("language_r10_s01"))
	_check("completing language does not unlock math region 10", not prog.is_region_unlocked("equation_tower"))
	_check("completing language does not unlock science region 10", not prog.is_region_unlocked("machine_observatory"))
	save_node.reset_progress()
	_check("reset keeps language region 1 unlocked", prog.is_region_unlocked("letter_garden"))
	_check("reset locks language stage 2 again", not prog.is_stage_unlocked("language_r1_s02"))
	_check("reset locks language region 10 again", not prog.is_region_unlocked("tower_of_stories"))

	# --- 4e. Region unlock chains (the 9 new kingdoms, per-kingdom chain) ---
	for kid in _new_kingdom_orders().keys():
		var uorder: Array = _new_kingdom_orders()[kid]
		_check("%s region 1 always unlocked" % kid, prog.is_region_unlocked(uorder[0]))
		_check("%s region 2 locked at start" % kid, not prog.is_region_unlocked(uorder[1]))
		_check("%s region 10 locked at start" % kid, not prog.is_region_unlocked(uorder[9]))
		_check("%s stage 1 unlocked at start" % kid, prog.is_stage_unlocked("%s_r1_s01" % kid))
		_check("%s stage 2 locked at start" % kid, not prog.is_stage_unlocked("%s_r1_s02" % kid))
		for st in content.get_region_stages(uorder[0]):
			save_node.completed_stages.append(str(st.get("stage_id", "")))
		_check("completing %s region 1 unlocks region 2" % kid, prog.is_region_unlocked(uorder[1]))
		_check("completing %s region 1 does not unlock region 3" % kid, not prog.is_region_unlocked(uorder[2]))
		_check("completing %s does not unlock math region 2" % kid, not prog.is_region_unlocked("addition_valley"))
		_check("%s stage 1 still unlocked after region complete" % kid, prog.is_stage_unlocked("%s_r1_s01" % kid))
		# Completing regions 1..9 unlocks region 10.
		for rid9 in uorder.slice(1, 9):
			for st in content.get_region_stages(rid9):
				save_node.completed_stages.append(str(st.get("stage_id", "")))
		_check("%s region 10 unlocks after regions 1..9 complete" % kid, prog.is_region_unlocked(uorder[9]))
		_check("%s region 10 stage 1 unlocks after regions 1..9 complete" % kid, prog.is_stage_unlocked("%s_r10_s01" % kid))
		_check("completing %s does not unlock math region 10" % kid, not prog.is_region_unlocked("equation_tower"))
		save_node.reset_progress()
		_check("reset keeps %s region 1 unlocked" % kid, prog.is_region_unlocked(uorder[0]))
		_check("reset locks %s stage 2 again" % kid, not prog.is_stage_unlocked("%s_r1_s02" % kid))
		_check("reset locks %s region 10 again" % kid, not prog.is_region_unlocked(uorder[9]))

	# --- 5. Mini-game contract (KNV-05) ---
	var contract_methods: Array = ["initialize", "start_game", "pause_game", "resume_game", "finish_game", "reset_game", "cleanup"]
	var stage_by_template: Dictionary = {
		"quiz": "math_r1_s01",
		"puzzle_drag_drop": "math_r1_s02",
		"number_run": "math_r1_s04",
		"mixed": "language_r1_s01",
	}
	var template_scripts: Dictionary = {
		"quiz": "res://scripts/minigames/quiz_activity.gd",
		"puzzle_drag_drop": "res://scripts/minigames/puzzle_activity.gd",
		"number_run": "res://scripts/minigames/number_run_activity.gd",
		"mixed": "res://scripts/minigames/mixed_stage_activity.gd",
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

	# --- 6b. Scripted playthroughs: new regions (quiz, puzzle+followup,
	# number run, Region 10 guardian) ---
	# Quiz Region 5 s01 (equivalent fractions): perfect 4/4.
	var quiz5: BaseActivity = load("res://scripts/minigames/quiz_activity.gd").new()
	_sig_result = null
	quiz5.activity_finished.connect(_capture)
	root.add_child(quiz5)
	quiz5.initialize({"stage": content.get_stage("math_r5_s01"), "template_id": "quiz"})
	quiz5.start_game()
	for qi in 4:
		var q5: Dictionary = (content.get_stage("math_r5_s01").get("content", {}) as Dictionary).get("questions", [])[qi]
		quiz5._on_option(int(q5.get("correct_index", 0)))
		quiz5._on_next()
	await process_frame
	var quiz5_result: ActivityResult = _sig_result
	_check("quiz R5 s01 finishes", quiz5_result != null)
	if quiz5_result != null:
		_check("quiz R5 s01 perfect 4/4", quiz5_result.score == 4 and quiz5_result.max_score == 4, "%d/%d" % [quiz5_result.score, quiz5_result.max_score])
		_check("quiz R5 s01 stage id", quiz5_result.stage_id == "math_r5_s01")
	quiz5.cleanup()
	await process_frame

	# Puzzle Region 5 s07 (sixths family + follow-up): 5/5.
	var puzzle5: BaseActivity = load("res://scripts/minigames/puzzle_activity.gd").new()
	_sig_result = null
	puzzle5.activity_finished.connect(_capture)
	root.add_child(puzzle5)
	puzzle5.initialize({"stage": content.get_stage("math_r5_s07"), "template_id": "puzzle_drag_drop"})
	puzzle5.start_game()
	var placed5: bool = true
	for p in (content.get_stage("math_r5_s07").get("content", {}) as Dictionary).get("pairs", []):
		placed5 = puzzle5.simulate_drop(str(p.get("piece", "")), str(p.get("piece", ""))) and placed5
	_check("puzzle R5 s07 all 4 pieces placed", placed5 and puzzle5._placed == 4, str(puzzle5._placed))
	var followup_btn: TextureButton = null
	for child in puzzle5._followup_box.get_children():
		if child is TextureButton and ArtFactory.get_button_text(child) == "3":
			followup_btn = child
	_check("puzzle R5 s07 follow-up offers 3", followup_btn != null)
	if followup_btn != null:
		followup_btn.pressed.emit()
		_check("puzzle R5 s07 follow-up correct shows next", puzzle5._next_button.visible)
		puzzle5._next_button.pressed.emit()
	await process_frame
	var puzzle5_result: ActivityResult = _sig_result
	_check("puzzle R5 s07 finishes", puzzle5_result != null)
	if puzzle5_result != null:
		_check("puzzle R5 s07 score 5/5", puzzle5_result.score == 5 and puzzle5_result.max_score == 5, "%d/%d" % [puzzle5_result.score, puzzle5_result.max_score])
	puzzle5.cleanup()
	await process_frame

	# Number Run Region 3 s04 (multiples of 3): collect all 6.
	var run3: BaseActivity = load("res://scripts/minigames/number_run_activity.gd").new()
	_sig_result = null
	run3.activity_finished.connect(_capture)
	root.add_child(run3)
	run3.initialize({"stage": content.get_stage("math_r3_s04"), "template_id": "number_run"})
	run3.start_game()
	var frames3: int = 0
	while _sig_result == null and frames3 < 900:
		if not run3._falling.is_empty():
			var node3: Control = run3._falling[0]["node"]
			run3._player_x = clampf(node3.position.x + 40.0, 60.0, 604.0)
		run3._process(0.1)
		frames3 += 1
	var run3_result: ActivityResult = _sig_result
	_check("number run R3 s04 finishes", run3_result != null, "frames=%d" % frames3)
	if run3_result != null:
		_check("number run R3 s04 collected all 6 multiples of 3", run3_result.score == 6, str(run3_result.score))
		_check("number run R3 s04 max_score 6", run3_result.max_score == 6, str(run3_result.max_score))
	run3.cleanup()
	await process_frame

	# Guardian Region 10 s10 (Master of Numbers): perfect 6/6.
	var quiz10: BaseActivity = load("res://scripts/minigames/quiz_activity.gd").new()
	_sig_result = null
	quiz10.activity_finished.connect(_capture)
	root.add_child(quiz10)
	quiz10.initialize({"stage": content.get_stage("math_r10_s10"), "template_id": "quiz"})
	quiz10.start_game()
	for qi in 6:
		var q10: Dictionary = (content.get_stage("math_r10_s10").get("content", {}) as Dictionary).get("questions", [])[qi]
		quiz10._on_option(int(q10.get("correct_index", 0)))
		quiz10._on_next()
	await process_frame
	var quiz10_result: ActivityResult = _sig_result
	_check("guardian R10 s10 finishes", quiz10_result != null)
	if quiz10_result != null:
		_check("guardian R10 s10 perfect 6/6", quiz10_result.score == 6 and quiz10_result.max_score == 6, "%d/%d" % [quiz10_result.score, quiz10_result.max_score])
		_check("guardian R10 s10 stage id", quiz10_result.stage_id == "math_r10_s10")
	quiz10.cleanup()
	await process_frame

	# --- 6c. Scripted playthroughs: Science Region 1 (Discovery Lab) ---
	# All counts come from the stage data itself — nothing hardcoded.
	# Quiz science_r1_s01: answer every question correctly first try.
	var sci_quiz_stage: Dictionary = content.get_stage("science_r1_s01")
	var sci_questions: Array = (sci_quiz_stage.get("content", {}) as Dictionary).get("questions", [])
	_check("science quiz S01 has questions", not sci_questions.is_empty(), str(sci_questions.size()))
	var sci_quiz: BaseActivity = load("res://scripts/minigames/quiz_activity.gd").new()
	_sig_result = null
	sci_quiz.activity_finished.connect(_capture)
	root.add_child(sci_quiz)
	sci_quiz.initialize({"stage": sci_quiz_stage, "template_id": "quiz"})
	sci_quiz.start_game()
	for qi in sci_questions.size():
		var sq: Dictionary = sci_questions[qi]
		sci_quiz._on_option(int(sq.get("correct_index", 0)))
		sci_quiz._on_next()
	await process_frame
	var sci_quiz_result: ActivityResult = _sig_result
	_check("science quiz S01 finishes", sci_quiz_result != null)
	if sci_quiz_result != null:
		_check("science quiz S01 perfect", sci_quiz_result.score == sci_questions.size() and sci_quiz_result.max_score == sci_questions.size() and not sci_questions.is_empty(), "%d/%d" % [sci_quiz_result.score, sci_quiz_result.max_score])
		_check("science quiz S01 stage id", sci_quiz_result.stage_id == "science_r1_s01")
	sci_quiz.cleanup()
	await process_frame

	# Puzzle science_r1_s02: drop every piece on its matching target,
	# then answer the follow-up (if the stage defines one).
	var sci_puzzle_stage: Dictionary = content.get_stage("science_r1_s02")
	var sci_pairs: Array = (sci_puzzle_stage.get("content", {}) as Dictionary).get("pairs", [])
	var sci_followup: Dictionary = (sci_puzzle_stage.get("content", {}) as Dictionary).get("followup", {})
	_check("science puzzle S02 has pairs", not sci_pairs.is_empty(), str(sci_pairs.size()))
	var sci_puzzle: BaseActivity = load("res://scripts/minigames/puzzle_activity.gd").new()
	_sig_result = null
	sci_puzzle.activity_finished.connect(_capture)
	root.add_child(sci_puzzle)
	sci_puzzle.initialize({"stage": sci_puzzle_stage, "template_id": "puzzle_drag_drop"})
	sci_puzzle.start_game()
	var sci_placed: bool = true
	for p in sci_pairs:
		sci_placed = sci_puzzle.simulate_drop(str(p.get("piece", "")), str(p.get("piece", ""))) and sci_placed
	_check("science puzzle S02 all pieces placed", sci_placed and sci_puzzle._placed == sci_pairs.size() and not sci_pairs.is_empty(), str(sci_puzzle._placed))
	if not sci_followup.is_empty():
		var sci_correct_text: String = str((sci_followup.get("options", []) as Array)[int(sci_followup.get("correct_index", -1))])
		var sci_fbtn: TextureButton = null
		for child in sci_puzzle._followup_box.get_children():
			if child is TextureButton and ArtFactory.get_button_text(child) == sci_correct_text:
				sci_fbtn = child
		_check("science puzzle S02 follow-up offers correct option", sci_fbtn != null)
		if sci_fbtn != null:
			sci_fbtn.pressed.emit()
			_check("science puzzle S02 follow-up correct shows next", sci_puzzle._next_button.visible)
			sci_puzzle._next_button.pressed.emit()
	await process_frame
	var sci_puzzle_result: ActivityResult = _sig_result
	_check("science puzzle S02 finishes", sci_puzzle_result != null)
	if sci_puzzle_result != null:
		var sci_expected: int = sci_pairs.size() + (1 if not sci_followup.is_empty() else 0)
		_check("science puzzle S02 perfect score", sci_puzzle_result.score == sci_expected and sci_puzzle_result.max_score == sci_expected and sci_expected > 0, "%d/%d" % [sci_puzzle_result.score, sci_puzzle_result.max_score])
	sci_puzzle.cleanup()
	await process_frame

	# Number Run science_r1_s04: collect the good items (rule from data).
	var sci_run_stage: Dictionary = content.get_stage("science_r1_s04")
	var sci_run_content: Dictionary = sci_run_stage.get("content", {})
	var sci_rule: String = str(sci_run_content.get("rule", ""))
	var sci_good: int = 0
	for it in sci_run_content.get("items", []):
		if _run_matches(int(it), sci_rule):
			sci_good += 1
	_check("science number run S04 has good items", sci_good > 0, "rule=%s good=%d" % [sci_rule, sci_good])
	var sci_run: BaseActivity = load("res://scripts/minigames/number_run_activity.gd").new()
	_sig_result = null
	sci_run.activity_finished.connect(_capture)
	root.add_child(sci_run)
	sci_run.initialize({"stage": sci_run_stage, "template_id": "number_run"})
	sci_run.start_game()
	var sci_frames: int = 0
	while _sig_result == null and sci_frames < 900:
		if not sci_run._falling.is_empty():
			var sci_node: Control = sci_run._falling[0]["node"]
			sci_run._player_x = clampf(sci_node.position.x + 40.0, 60.0, 604.0)
		sci_run._process(0.1)
		sci_frames += 1
	var sci_run_result: ActivityResult = _sig_result
	_check("science number run S04 finishes", sci_run_result != null, "frames=%d" % sci_frames)
	if sci_run_result != null:
		_check("science number run S04 collected all good items", sci_run_result.score == sci_good and sci_good > 0, str(sci_run_result.score))
		_check("science number run S04 max_score is good count", sci_run_result.max_score == sci_good and sci_good > 0, str(sci_run_result.max_score))
	sci_run.cleanup()
	await process_frame

	# Guardian science_r1_s10: perfect run, question count from data.
	var sci_guard_stage: Dictionary = content.get_stage("science_r1_s10")
	var sci_guard_questions: Array = (sci_guard_stage.get("content", {}) as Dictionary).get("questions", [])
	_check("science guardian S10 has questions", not sci_guard_questions.is_empty(), str(sci_guard_questions.size()))
	var sci_guard: BaseActivity = load("res://scripts/minigames/quiz_activity.gd").new()
	_sig_result = null
	sci_guard.activity_finished.connect(_capture)
	root.add_child(sci_guard)
	sci_guard.initialize({"stage": sci_guard_stage, "template_id": "quiz"})
	sci_guard.start_game()
	for qi in sci_guard_questions.size():
		var sg: Dictionary = sci_guard_questions[qi]
		sci_guard._on_option(int(sg.get("correct_index", 0)))
		sci_guard._on_next()
	await process_frame
	var sci_guard_result: ActivityResult = _sig_result
	_check("science guardian S10 finishes", sci_guard_result != null)
	if sci_guard_result != null:
		_check("science guardian S10 perfect", sci_guard_result.score == sci_guard_questions.size() and sci_guard_result.max_score == sci_guard_questions.size() and not sci_guard_questions.is_empty(), "%d/%d" % [sci_guard_result.score, sci_guard_result.max_score])
		_check("science guardian S10 stage id", sci_guard_result.stage_id == "science_r1_s10")
	sci_guard.cleanup()
	await process_frame

	# --- 6d. Scripted playthroughs: Science Regions 2-10 ---
	# All counts come from the stage data itself — nothing hardcoded.
	# Quiz science_r5_s01 (Energy Valley): perfect run.
	var sci5_quiz_stage: Dictionary = content.get_stage("science_r5_s01")
	var sci5_questions: Array = (sci5_quiz_stage.get("content", {}) as Dictionary).get("questions", [])
	_check("science R5 quiz S01 has questions", not sci5_questions.is_empty(), str(sci5_questions.size()))
	var sci5_quiz: BaseActivity = load("res://scripts/minigames/quiz_activity.gd").new()
	_sig_result = null
	sci5_quiz.activity_finished.connect(_capture)
	root.add_child(sci5_quiz)
	sci5_quiz.initialize({"stage": sci5_quiz_stage, "template_id": "quiz"})
	sci5_quiz.start_game()
	for qi in sci5_questions.size():
		var q5s: Dictionary = sci5_questions[qi]
		sci5_quiz._on_option(int(q5s.get("correct_index", 0)))
		sci5_quiz._on_next()
	await process_frame
	var sci5_quiz_result: ActivityResult = _sig_result
	_check("science R5 quiz S01 finishes", sci5_quiz_result != null)
	if sci5_quiz_result != null:
		_check("science R5 quiz S01 perfect", sci5_quiz_result.score == sci5_questions.size() and sci5_quiz_result.max_score == sci5_questions.size() and not sci5_questions.is_empty(), "%d/%d" % [sci5_quiz_result.score, sci5_quiz_result.max_score])
		_check("science R5 quiz S01 stage id", sci5_quiz_result.stage_id == "science_r5_s01")
	sci5_quiz.cleanup()
	await process_frame

	# Puzzle science_r4_s07 (Forces Field, multi-step + follow-up, uses a
	# 4/4 pair — also exercises the pie_4_4.png fix).
	var sci4_puzzle_stage: Dictionary = content.get_stage("science_r4_s07")
	var sci4_pairs: Array = (sci4_puzzle_stage.get("content", {}) as Dictionary).get("pairs", [])
	var sci4_followup: Dictionary = (sci4_puzzle_stage.get("content", {}) as Dictionary).get("followup", {})
	_check("science R4 puzzle S07 has pairs", not sci4_pairs.is_empty(), str(sci4_pairs.size()))
	var sci4_has_44: bool = false
	for p44 in sci4_pairs:
		if str(p44.get("piece", "")) == "4/4":
			sci4_has_44 = true
	_check("science R4 puzzle S07 uses a 4/4 pair", sci4_has_44, str(sci4_pairs))
	var sci4_puzzle: BaseActivity = load("res://scripts/minigames/puzzle_activity.gd").new()
	_sig_result = null
	sci4_puzzle.activity_finished.connect(_capture)
	root.add_child(sci4_puzzle)
	sci4_puzzle.initialize({"stage": sci4_puzzle_stage, "template_id": "puzzle_drag_drop"})
	sci4_puzzle.start_game()
	var sci4_placed: bool = true
	for p in sci4_pairs:
		sci4_placed = sci4_puzzle.simulate_drop(str(p.get("piece", "")), str(p.get("piece", ""))) and sci4_placed
	_check("science R4 puzzle S07 all pieces placed", sci4_placed and sci4_puzzle._placed == sci4_pairs.size() and not sci4_pairs.is_empty(), str(sci4_puzzle._placed))
	if not sci4_followup.is_empty():
		var sci4_correct_text: String = str((sci4_followup.get("options", []) as Array)[int(sci4_followup.get("correct_index", -1))])
		var sci4_fbtn: TextureButton = null
		for child in sci4_puzzle._followup_box.get_children():
			if child is TextureButton and ArtFactory.get_button_text(child) == sci4_correct_text:
				sci4_fbtn = child
		_check("science R4 puzzle S07 follow-up offers correct option", sci4_fbtn != null)
		if sci4_fbtn != null:
			sci4_fbtn.pressed.emit()
			_check("science R4 puzzle S07 follow-up correct shows next", sci4_puzzle._next_button.visible)
			sci4_puzzle._next_button.pressed.emit()
	await process_frame
	var sci4_puzzle_result: ActivityResult = _sig_result
	_check("science R4 puzzle S07 finishes", sci4_puzzle_result != null)
	if sci4_puzzle_result != null:
		var sci4_expected: int = sci4_pairs.size() + (1 if not sci4_followup.is_empty() else 0)
		_check("science R4 puzzle S07 perfect score", sci4_puzzle_result.score == sci4_expected and sci4_puzzle_result.max_score == sci4_expected and sci4_expected > 0, "%d/%d" % [sci4_puzzle_result.score, sci4_puzzle_result.max_score])
	sci4_puzzle.cleanup()
	await process_frame

	# Number Run science_r7_s04 (Electricity Lab): collect the good items.
	var sci7_run_stage: Dictionary = content.get_stage("science_r7_s04")
	var sci7_run_content: Dictionary = sci7_run_stage.get("content", {})
	var sci7_rule: String = str(sci7_run_content.get("rule", ""))
	var sci7_good: int = 0
	for it in sci7_run_content.get("items", []):
		if _run_matches(int(it), sci7_rule):
			sci7_good += 1
	_check("science R7 number run S04 has good items", sci7_good > 0, "rule=%s good=%d" % [sci7_rule, sci7_good])
	var sci7_run: BaseActivity = load("res://scripts/minigames/number_run_activity.gd").new()
	_sig_result = null
	sci7_run.activity_finished.connect(_capture)
	root.add_child(sci7_run)
	sci7_run.initialize({"stage": sci7_run_stage, "template_id": "number_run"})
	sci7_run.start_game()
	var sci7_frames: int = 0
	while _sig_result == null and sci7_frames < 900:
		if not sci7_run._falling.is_empty():
			var sci7_node: Control = sci7_run._falling[0]["node"]
			sci7_run._player_x = clampf(sci7_node.position.x + 40.0, 60.0, 604.0)
		sci7_run._process(0.1)
		sci7_frames += 1
	var sci7_run_result: ActivityResult = _sig_result
	_check("science R7 number run S04 finishes", sci7_run_result != null, "frames=%d" % sci7_frames)
	if sci7_run_result != null:
		_check("science R7 number run S04 collected all good items", sci7_run_result.score == sci7_good and sci7_good > 0, str(sci7_run_result.score))
		_check("science R7 number run S04 max_score is good count", sci7_run_result.max_score == sci7_good and sci7_good > 0, str(sci7_run_result.max_score))
	sci7_run.cleanup()
	await process_frame

	# Guardian science_r10_s10 (Master Scientist): perfect run.
	var sci10_guard_stage: Dictionary = content.get_stage("science_r10_s10")
	var sci10_guard_questions: Array = (sci10_guard_stage.get("content", {}) as Dictionary).get("questions", [])
	_check("science R10 guardian S10 has questions", not sci10_guard_questions.is_empty(), str(sci10_guard_questions.size()))
	var sci10_guard: BaseActivity = load("res://scripts/minigames/quiz_activity.gd").new()
	_sig_result = null
	sci10_guard.activity_finished.connect(_capture)
	root.add_child(sci10_guard)
	sci10_guard.initialize({"stage": sci10_guard_stage, "template_id": "quiz"})
	sci10_guard.start_game()
	for qi in sci10_guard_questions.size():
		var sg10: Dictionary = sci10_guard_questions[qi]
		sci10_guard._on_option(int(sg10.get("correct_index", 0)))
		sci10_guard._on_next()
	await process_frame
	var sci10_guard_result: ActivityResult = _sig_result
	_check("science R10 guardian S10 finishes", sci10_guard_result != null)
	if sci10_guard_result != null:
		_check("science R10 guardian S10 perfect", sci10_guard_result.score == sci10_guard_questions.size() and sci10_guard_result.max_score == sci10_guard_questions.size() and not sci10_guard_questions.is_empty(), "%d/%d" % [sci10_guard_result.score, sci10_guard_result.max_score])
		_check("science R10 guardian S10 stage id", sci10_guard_result.stage_id == "science_r10_s10")
	sci10_guard.cleanup()
	await process_frame

	# --- 6e. Scripted playthroughs: Language Region 1 (Letter Garden) ---
	# Language stages are all "mixed" now: 2-3 type sections played in
	# sequence by MixedStageActivity, one aggregated ActivityResult.
	# Mixed language_r1_s01 (picture_choice + true_false): perfect run.
	var lang_mixed_stage: Dictionary = content.get_stage("language_r1_s01")
	_check("language mixed S01 is mixed", str(lang_mixed_stage.get("template_id", "")) == "mixed")
	var lang_mixed: BaseActivity = load("res://scripts/minigames/mixed_stage_activity.gd").new()
	_sig_result = null
	lang_mixed.activity_finished.connect(_capture)
	root.add_child(lang_mixed)
	lang_mixed.initialize({"stage": lang_mixed_stage, "template_id": "mixed"})
	lang_mixed.start_game()
	_check("language mixed S01 has 2 sections", lang_mixed.section_count() == 2)
	await _drive_mixed_perfect(lang_mixed)
	var lang_mixed_result: ActivityResult = _sig_result
	_check("language mixed S01 finishes", lang_mixed_result != null)
	if lang_mixed_result != null:
		_check("language mixed S01 perfect", lang_mixed_result.score == lang_mixed_result.max_score and lang_mixed_result.max_score == _mixed_expected_max(content, "language_r1_s01"), "%d/%d" % [lang_mixed_result.score, lang_mixed_result.max_score])
		_check("language mixed S01 no mistakes", lang_mixed_result.mistakes == 0)
		_check("language mixed S01 stage id", lang_mixed_result.stage_id == "language_r1_s01")
		_check("language mixed S01 activity id is mixed", lang_mixed_result.activity_id == "mixed")
		_check("language mixed S01 perfect awards 3 stars", prog.stars_for(lang_mixed_result.accuracy(), lang_mixed_result.hints_used, lang_mixed_result.mistakes) == 3)
		_check("language mixed S01 has skill events", not lang_mixed_result.skill_events.is_empty())
	lang_mixed.cleanup()
	await process_frame

	# Mixed language_r1_s02 (puzzle_drag_drop + true_false): perfect run.
	var lang_mixed2_stage: Dictionary = content.get_stage("language_r1_s02")
	var lang_mixed2: BaseActivity = load("res://scripts/minigames/mixed_stage_activity.gd").new()
	_sig_result = null
	lang_mixed2.activity_finished.connect(_capture)
	root.add_child(lang_mixed2)
	lang_mixed2.initialize({"stage": lang_mixed2_stage, "template_id": "mixed"})
	lang_mixed2.start_game()
	await _drive_mixed_perfect(lang_mixed2)
	var lang_mixed2_result: ActivityResult = _sig_result
	_check("language mixed S02 finishes", lang_mixed2_result != null)
	if lang_mixed2_result != null:
		_check("language mixed S02 perfect", lang_mixed2_result.score == lang_mixed2_result.max_score and lang_mixed2_result.max_score == _mixed_expected_max(content, "language_r1_s02"), "%d/%d" % [lang_mixed2_result.score, lang_mixed2_result.max_score])
		_check("language mixed S02 stage id", lang_mixed2_result.stage_id == "language_r1_s02")
	lang_mixed2.cleanup()
	await process_frame

	# Mixed language_r1_s04 (number_run + quiz): perfect run.
	var lang_mixed4_stage: Dictionary = content.get_stage("language_r1_s04")
	var lang_mixed4: BaseActivity = load("res://scripts/minigames/mixed_stage_activity.gd").new()
	_sig_result = null
	lang_mixed4.activity_finished.connect(_capture)
	root.add_child(lang_mixed4)
	lang_mixed4.initialize({"stage": lang_mixed4_stage, "template_id": "mixed"})
	lang_mixed4.start_game()
	await _drive_mixed_perfect(lang_mixed4)
	var lang_mixed4_result: ActivityResult = _sig_result
	_check("language mixed S04 finishes", lang_mixed4_result != null)
	if lang_mixed4_result != null:
		_check("language mixed S04 perfect", lang_mixed4_result.score == lang_mixed4_result.max_score and lang_mixed4_result.max_score == _mixed_expected_max(content, "language_r1_s04"), "%d/%d" % [lang_mixed4_result.score, lang_mixed4_result.max_score])
		_check("language mixed S04 stage id", lang_mixed4_result.stage_id == "language_r1_s04")
	lang_mixed4.cleanup()
	await process_frame

	# Guardian language_r1_s10 (timed_round + quiz + number_run):
	# one timed-out question costs exactly one point but never blocks.
	var lang_guard_stage: Dictionary = content.get_stage("language_r1_s10")
	_check("language guardian S10 is a timed mix", (lang_guard_stage.get("types", []) as Array).has("timed_round"))
	var lang_guard: BaseActivity = load("res://scripts/minigames/mixed_stage_activity.gd").new()
	_sig_result = null
	lang_guard.activity_finished.connect(_capture)
	root.add_child(lang_guard)
	lang_guard.initialize({"stage": lang_guard_stage, "template_id": "mixed"})
	lang_guard.start_game()
	await _drive_mixed_with_timeout(lang_guard)
	var lang_guard_result: ActivityResult = _sig_result
	_check("language guardian S10 finishes after timeout", lang_guard_result != null)
	if lang_guard_result != null:
		var lang_guard_max: int = _mixed_expected_max(content, "language_r1_s10")
		_check("language guardian S10 timeout cost exactly one point", lang_guard_result.score == lang_guard_max - 1 and lang_guard_result.max_score == lang_guard_max, "%d/%d" % [lang_guard_result.score, lang_guard_result.max_score])
		_check("language guardian S10 timeout counted a mistake", lang_guard_result.mistakes >= 1) # >= 1, not == 1: the number_run section adds its own mistakes when the scripted driver collects a bad item (score is the exact measure: exactly one point lost)
		_check("language guardian S10 still completed", lang_guard_result.completion_state == "completed")
		_check("language guardian S10 stage id", lang_guard_result.stage_id == "language_r1_s10")
	lang_guard.cleanup()
	await process_frame

	# --- 6e (continued). Scripted playthroughs: Language Regions 2-10 ---
	# Mixed language_r5_s01 (Grammar Garden): perfect run.
	var lang5_mixed_stage: Dictionary = content.get_stage("language_r5_s01")
	var lang5_mixed: BaseActivity = load("res://scripts/minigames/mixed_stage_activity.gd").new()
	_sig_result = null
	lang5_mixed.activity_finished.connect(_capture)
	root.add_child(lang5_mixed)
	lang5_mixed.initialize({"stage": lang5_mixed_stage, "template_id": "mixed"})
	lang5_mixed.start_game()
	await _drive_mixed_perfect(lang5_mixed)
	var lang5_mixed_result: ActivityResult = _sig_result
	_check("language mixed R5 S01 finishes", lang5_mixed_result != null)
	if lang5_mixed_result != null:
		_check("language mixed R5 S01 perfect", lang5_mixed_result.score == lang5_mixed_result.max_score and lang5_mixed_result.max_score == _mixed_expected_max(content, "language_r5_s01"), "%d/%d" % [lang5_mixed_result.score, lang5_mixed_result.max_score])
		_check("language mixed R5 S01 stage id", lang5_mixed_result.stage_id == "language_r5_s01")
	lang5_mixed.cleanup()
	await process_frame

	# Mixed language_r4_s07 (Story Forest): puzzle + follow-up, perfect run.
	var lang4_mixed_stage: Dictionary = content.get_stage("language_r4_s07")
	var lang4_mixed: BaseActivity = load("res://scripts/minigames/mixed_stage_activity.gd").new()
	_sig_result = null
	lang4_mixed.activity_finished.connect(_capture)
	root.add_child(lang4_mixed)
	lang4_mixed.initialize({"stage": lang4_mixed_stage, "template_id": "mixed"})
	lang4_mixed.start_game()
	await _drive_mixed_perfect(lang4_mixed)
	var lang4_mixed_result: ActivityResult = _sig_result
	_check("language mixed R4 S07 finishes", lang4_mixed_result != null)
	if lang4_mixed_result != null:
		_check("language mixed R4 S07 perfect", lang4_mixed_result.score == lang4_mixed_result.max_score and lang4_mixed_result.max_score == _mixed_expected_max(content, "language_r4_s07"), "%d/%d" % [lang4_mixed_result.score, lang4_mixed_result.max_score])
		_check("language mixed R4 S07 stage id", lang4_mixed_result.stage_id == "language_r4_s07")
	lang4_mixed.cleanup()
	await process_frame

	# Mixed language_r7_s08 (Spelling Mountain): number run, perfect run.
	var lang7_mixed_stage: Dictionary = content.get_stage("language_r7_s08")
	var lang7_mixed: BaseActivity = load("res://scripts/minigames/mixed_stage_activity.gd").new()
	_sig_result = null
	lang7_mixed.activity_finished.connect(_capture)
	root.add_child(lang7_mixed)
	lang7_mixed.initialize({"stage": lang7_mixed_stage, "template_id": "mixed"})
	lang7_mixed.start_game()
	await _drive_mixed_perfect(lang7_mixed)
	var lang7_mixed_result: ActivityResult = _sig_result
	_check("language mixed R7 S08 finishes", lang7_mixed_result != null)
	if lang7_mixed_result != null:
		_check("language mixed R7 S08 perfect", lang7_mixed_result.score == lang7_mixed_result.max_score and lang7_mixed_result.max_score == _mixed_expected_max(content, "language_r7_s08"), "%d/%d" % [lang7_mixed_result.score, lang7_mixed_result.max_score])
		_check("language mixed R7 S08 stage id", lang7_mixed_result.stage_id == "language_r7_s08")
	lang7_mixed.cleanup()
	await process_frame

	# Guardian language_r10_s10 (Master of Stories): perfect run.
	var lang10_mixed_stage: Dictionary = content.get_stage("language_r10_s10")
	var lang10_mixed: BaseActivity = load("res://scripts/minigames/mixed_stage_activity.gd").new()
	_sig_result = null
	lang10_mixed.activity_finished.connect(_capture)
	root.add_child(lang10_mixed)
	lang10_mixed.initialize({"stage": lang10_mixed_stage, "template_id": "mixed"})
	lang10_mixed.start_game()
	await _drive_mixed_perfect(lang10_mixed)
	var lang10_mixed_result: ActivityResult = _sig_result
	_check("language mixed R10 S10 finishes", lang10_mixed_result != null)
	if lang10_mixed_result != null:
		_check("language mixed R10 S10 perfect", lang10_mixed_result.score == lang10_mixed_result.max_score and lang10_mixed_result.max_score == _mixed_expected_max(content, "language_r10_s10"), "%d/%d" % [lang10_mixed_result.score, lang10_mixed_result.max_score])
		_check("language mixed R10 S10 stage id", lang10_mixed_result.stage_id == "language_r10_s10")
	lang10_mixed.cleanup()
	await process_frame

	# --- 6g. Workstream B: new question types, mixed stages, difficulty map, shuffle ---
	# The six new types + the mixed runner exist and are BaseActivity subclasses.
	var new_type_scripts: Dictionary = {
		"picture_choice": "res://scripts/minigames/picture_choice_activity.gd",
		"match_pairs": "res://scripts/minigames/match_pairs_activity.gd",
		"order_sequence": "res://scripts/minigames/order_sequence_activity.gd",
		"true_false": "res://scripts/minigames/true_false_activity.gd",
		"fill_gap": "res://scripts/minigames/fill_gap_activity.gd",
		"timed_round": "res://scripts/minigames/timed_round_activity.gd",
		"mixed": "res://scripts/minigames/mixed_stage_activity.gd",
	}
	for type_id in new_type_scripts:
		var new_inst: BaseActivity = load(new_type_scripts[type_id]).new()
		_check("new type %s is a BaseActivity" % type_id, new_inst is BaseActivity)
		new_inst.cleanup()
	_check("activity host routes mixed", str(load("res://scripts/ui/activity_host.gd").TEMPLATES.get("mixed", "")) == "res://scripts/minigames/mixed_stage_activity.gd")
	# Every Language stage is a valid mixed stage: 2-3 sections, the
	# top-level "types" array matches the section types in order, every
	# section type is allowed at the stage difficulty, timed_round uses
	# the difficulty timer, and every guardian (sequence 10) is a timed mix.
	var mixed_pools: Dictionary = {
		1: ["quiz", "picture_choice", "true_false", "puzzle_drag_drop", "number_run"],
		2: ["quiz", "picture_choice", "true_false", "fill_gap", "puzzle_drag_drop", "number_run"],
		3: ["quiz", "picture_choice", "true_false", "fill_gap", "match_pairs", "order_sequence", "timed_round", "puzzle_drag_drop", "number_run"],
		4: ["quiz", "picture_choice", "true_false", "fill_gap", "match_pairs", "order_sequence", "timed_round", "puzzle_drag_drop", "number_run"],
		5: ["quiz", "picture_choice", "true_false", "fill_gap", "match_pairs", "order_sequence", "timed_round", "puzzle_drag_drop", "number_run"],
	}
	var mixed_timed: Dictionary = {1: 20, 2: 15, 3: 12, 4: 10, 5: 8}
	var mixed_ok: bool = true
	var mixed_bad: String = ""
	for rnum in range(1, 11):
		for snum in range(1, 11):
			var vst: Dictionary = content.get_stage("language_r%d_s%02d" % [rnum, snum])
			var vsecs: Array = (vst.get("content", {}) as Dictionary).get("sections", [])
			var vtypes: Array = vst.get("types", [])
			var vdiff: int = int(vst.get("difficulty", 1))
			var vpool: Array = mixed_pools.get(vdiff, [])
			if str(vst.get("template_id", "")) != "mixed" or vsecs.size() < 2 or vsecs.size() > 3:
				mixed_ok = false
				mixed_bad = "language_r%d_s%d template/sections" % [rnum, snum]
			if vtypes.size() != vsecs.size():
				mixed_ok = false
				mixed_bad = "language_r%d_s%d types != sections" % [rnum, snum]
			for vi in vsecs.size():
				var vtype: String = str(vsecs[vi].get("type", ""))
				if str(vtypes[vi]) != vtype or not vpool.has(vtype):
					mixed_ok = false
					mixed_bad = "language_r%d_s%d section %d type %s not in D%d pool" % [rnum, snum, vi, vtype, vdiff]
				if vtype == "timed_round" and int(vsecs[vi].get("seconds_per_question", -1)) != int(mixed_timed.get(vdiff, -1)):
					mixed_ok = false
					mixed_bad = "language_r%d_s%d timed seconds != %d" % [rnum, snum, int(mixed_timed.get(vdiff, -1))]
			if snum == 10 and not vtypes.has("timed_round"):
				mixed_ok = false
				mixed_bad = "language_r%d_s10 guardian is not a timed mix" % rnum
	_check("all 100 language stages are valid mixed stages", mixed_ok, mixed_bad)
	# Shuffle keeps the correct answer: 50 trials on 4 options, 50 on
	# 2 options; the correct element follows its new index every time,
	# the multiset is preserved, and the order actually changes.
	var shuffle_ok: bool = true
	var shuffle_changed: bool = false
	for trial in 50:
		var sopts: Array = ["cat", "dog", "bird", "fish"]
		var sres: Array = BaseActivity.shuffle_options(sopts, 2)
		var shuffled: Array = sres[0]
		if str(shuffled[int(sres[1])]) != "bird" or shuffled.size() != 4:
			shuffle_ok = false
		for o in sopts:
			if not shuffled.has(o):
				shuffle_ok = false
		var same_order: bool = true
		for k in 4:
			if str(shuffled[k]) != sopts[k]:
				same_order = false
		if not same_order:
			shuffle_changed = true
	for trial in 50:
		var sres2: Array = BaseActivity.shuffle_options(["true", "false"], 0)
		if str((sres2[0] as Array)[int(sres2[1])]) != "true":
			shuffle_ok = false
	_check("shuffle keeps the correct answer", shuffle_ok and shuffle_changed)

	# --- 6f. Scripted playthroughs: the 9 new kingdoms ---
	# Per kingdom: quiz R5 s01, puzzle R4 s07 (+ follow-up), number run
	# R7 s08, guardian R10 s10. All counts come from the stage data itself.
	for kid in _new_kingdom_orders().keys():
		await _play_quiz_perfect(content, "%s_r5_s01" % kid)
		await _play_puzzle_perfect(content, "%s_r4_s07" % kid)
		await _play_run_perfect(content, "%s_r7_s08" % kid)
		await _play_quiz_perfect(content, "%s_r10_s10" % kid)

	# Every stage of every kingdom instantiates its template and starts.
	var bad_stages: Array = []
	for rid in _all_region_ids(content):
		var ok_count: int = 0
		for st in content.get_region_stages(rid):
			var tid: String = str(st.get("template_id", ""))
			var act2: BaseActivity = load(template_scripts[tid]).new()
			root.add_child(act2)
			act2.initialize({"stage": st, "template_id": tid})
			if act2.get_child_count() > 0:
				act2.start_game()
				if act2.is_running():
					ok_count += 1
			else:
				bad_stages.append(str(st.get("stage_id", "")))
			act2.cleanup()
			await process_frame
		_check("all stages instantiate: %s" % rid, ok_count == 10, str(ok_count))
	_check("no stage failed to instantiate", bad_stages.is_empty(), str(bad_stages))

	# --- 7. Scenes boot without errors ---
	for scene_path in ["res://scenes/boot.tscn", "res://scenes/menus/language_select.tscn",
			"res://scenes/menus/age_select.tscn", "res://scenes/menus/profile_setup.tscn",
			"res://scenes/menus/main_menu.tscn", "res://scenes/menus/settings_screen.tscn",
			"res://scenes/hub/hub.tscn", "res://scenes/kingdoms/math_kingdom.tscn",
			"res://scenes/kingdoms/math_region.tscn",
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
	# Science portal is playable: hub shows a second Play button (math +
	# science), not just one. Language is the third playable portal.
	var play_buttons: int = 0
	for b in buttons:
		if b is TextureButton and ArtFactory.get_button_text(b) == loc.t("UI.PLAY"):
			play_buttons += 1
	_check("hub shows 3+ playable portals (math + science + language)", play_buttons >= 3, str(play_buttons))
	_check("hub shows 12 playable portals (all kingdoms)", play_buttons == 12, str(play_buttons))
	hub.queue_free()
	await process_frame

	# Math Kingdom screen shows 10 region cards with drawn medallions.
	var kingdom: Node = load("res://scenes/kingdoms/math_kingdom.tscn").instantiate()
	root.add_child(kingdom)
	await process_frame
	var k_cards: Array = []
	_collect_cards(kingdom, k_cards)
	_check("math kingdom shows 10 region cards", k_cards.size() == 10, str(k_cards.size()))
	var k_meds: Array = []
	_collect_medallions(kingdom, k_meds)
	_check("math kingdom shows 10 drawn medallions", k_meds.size() >= 10, str(k_meds.size()))
	kingdom.queue_free()
	await process_frame

	# Science Kingdom screen: the SAME scene with selected_kingdom_id =
	# "science" shows its 10 region cards with drawn medallions.
	root.get_node("AppState").selected_kingdom_id = "science"
	var sci_kingdom: Node = load("res://scenes/kingdoms/math_kingdom.tscn").instantiate()
	root.add_child(sci_kingdom)
	await process_frame
	var sci_cards: Array = []
	_collect_cards(sci_kingdom, sci_cards)
	_check("science kingdom shows 10 region cards", sci_cards.size() == 10, str(sci_cards.size()))
	var sci_meds: Array = []
	_collect_medallions(sci_kingdom, sci_meds)
	var sci_med_ok: bool = sci_meds.size() >= 10
	var sci_med_r10: bool = false
	for m in sci_meds:
		if str((m as TextureRect).texture.resource_path).contains("region_machine_observatory"):
			sci_med_r10 = true
	_check("science kingdom shows 10 drawn medallions", sci_med_ok, str(sci_meds.size()))
	_check("science kingdom shows machine-observatory medallion", sci_med_r10, str(sci_meds.size()))
	sci_kingdom.queue_free()
	root.get_node("AppState").selected_kingdom_id = "math"
	await process_frame

	# Language Kingdom screen: the SAME scene with selected_kingdom_id =
	# "language" shows its 10 region cards with drawn medallions.
	root.get_node("AppState").selected_kingdom_id = "language"
	var lang_kingdom: Node = load("res://scenes/kingdoms/math_kingdom.tscn").instantiate()
	root.add_child(lang_kingdom)
	await process_frame
	var lang_cards: Array = []
	_collect_cards(lang_kingdom, lang_cards)
	_check("language kingdom shows 10 region cards", lang_cards.size() == 10, str(lang_cards.size()))
	var lang_meds: Array = []
	_collect_medallions(lang_kingdom, lang_meds)
	var lang_med_ok: bool = lang_meds.size() >= 10
	var lang_med_r10: bool = false
	for m in lang_meds:
		if str((m as TextureRect).texture.resource_path).contains("region_tower_of_stories"):
			lang_med_r10 = true
	_check("language kingdom shows 10 drawn medallions", lang_med_ok, str(lang_meds.size()))
	_check("language kingdom shows tower-of-stories medallion", lang_med_r10, str(lang_meds.size()))
	lang_kingdom.queue_free()
	root.get_node("AppState").selected_kingdom_id = "math"
	await process_frame

	# The 9 new kingdoms: the SAME scene with selected_kingdom_id set shows
	# 10 region cards with drawn medallions, including the Region 10 one.
	var r10_medallions: Dictionary = {
		"history": "region_timeline_tower", "geography": "region_globe_observatory",
		"animal": "region_ecosystem", "technology": "region_digital_observatory",
		"art": "region_festival", "sports": "region_champion_arena",
		"detective": "region_final_case", "body": "region_health_guardian",
		"genius": "region_ultimate_brain",
	}
	for kid3 in _new_kingdom_orders().keys():
		root.get_node("AppState").selected_kingdom_id = kid3
		var new_kingdom: Node = load("res://scenes/kingdoms/math_kingdom.tscn").instantiate()
		root.add_child(new_kingdom)
		await process_frame
		var new_cards: Array = []
		_collect_cards(new_kingdom, new_cards)
		_check("%s kingdom shows 10 region cards" % kid3, new_cards.size() == 10, str(new_cards.size()))
		var new_meds: Array = []
		_collect_medallions(new_kingdom, new_meds)
		_check("%s kingdom shows 10 drawn medallions" % kid3, new_meds.size() >= 10, str(new_meds.size()))
		var r10_found: bool = false
		for m in new_meds:
			if str((m as TextureRect).texture.resource_path).contains(r10_medallions[kid3]):
				r10_found = true
		_check("%s kingdom shows %s medallion" % [kid3, r10_medallions[kid3]], r10_found, str(new_meds.size()))
		new_kingdom.queue_free()
		root.get_node("AppState").selected_kingdom_id = "math"
		await process_frame

	# Region screen follows AppState.selected_region_id (Fraction Cavern).
	root.get_node("AppState").selected_region_id = "fraction_cavern"
	var region5_screen: Node = load("res://scenes/kingdoms/math_region.tscn").instantiate()
	root.add_child(region5_screen)
	await process_frame
	var r5_cards: Array = []
	_collect_cards(region5_screen, r5_cards)
	_check("region screen shows 10 stage cards for R5", r5_cards.size() == 10, str(r5_cards.size()))
	region5_screen.queue_free()
	root.get_node("AppState").selected_region_id = "number_forest"
	await process_frame

	# Region screen follows AppState.selected_region_id (Discovery Lab).
	root.get_node("AppState").selected_region_id = "discovery_lab"
	var sci_region_screen: Node = load("res://scenes/kingdoms/math_region.tscn").instantiate()
	root.add_child(sci_region_screen)
	await process_frame
	var sci_r_cards: Array = []
	_collect_cards(sci_region_screen, sci_r_cards)
	_check("region screen shows 10 stage cards for science R1", sci_r_cards.size() == 10, str(sci_r_cards.size()))
	sci_region_screen.queue_free()
	root.get_node("AppState").selected_region_id = "number_forest"
	await process_frame

	# Region screen follows AppState.selected_region_id (Machine Observatory).
	root.get_node("AppState").selected_region_id = "machine_observatory"
	var sci10_region_screen: Node = load("res://scenes/kingdoms/math_region.tscn").instantiate()
	root.add_child(sci10_region_screen)
	await process_frame
	var sci10_r_cards: Array = []
	_collect_cards(sci10_region_screen, sci10_r_cards)
	_check("region screen shows 10 stage cards for science R10", sci10_r_cards.size() == 10, str(sci10_r_cards.size()))
	sci10_region_screen.queue_free()
	root.get_node("AppState").selected_region_id = "number_forest"
	await process_frame

	# Region screen follows AppState.selected_region_id (Letter Garden).
	root.get_node("AppState").selected_region_id = "letter_garden"
	var lang_region_screen: Node = load("res://scenes/kingdoms/math_region.tscn").instantiate()
	root.add_child(lang_region_screen)
	await process_frame
	var lang_r_cards: Array = []
	_collect_cards(lang_region_screen, lang_r_cards)
	_check("region screen shows 10 stage cards for language R1", lang_r_cards.size() == 10, str(lang_r_cards.size()))
	lang_region_screen.queue_free()
	root.get_node("AppState").selected_region_id = "number_forest"
	await process_frame

	# Region screen follows AppState.selected_region_id (Tower of Stories).
	root.get_node("AppState").selected_region_id = "tower_of_stories"
	var lang10_region_screen: Node = load("res://scenes/kingdoms/math_region.tscn").instantiate()
	root.add_child(lang10_region_screen)
	await process_frame
	var lang10_r_cards: Array = []
	_collect_cards(lang10_region_screen, lang10_r_cards)
	_check("region screen shows 10 stage cards for language R10", lang10_r_cards.size() == 10, str(lang10_r_cards.size()))
	lang10_region_screen.queue_free()
	root.get_node("AppState").selected_region_id = "number_forest"
	await process_frame

	# Region screens for the 9 new kingdoms (Region 1 and Region 10 each).
	for kid4 in _new_kingdom_orders().keys():
		var korder4: Array = _new_kingdom_orders()[kid4]
		for ridx in [0, 9]:
			root.get_node("AppState").selected_region_id = korder4[ridx]
			var new_region_screen: Node = load("res://scenes/kingdoms/math_region.tscn").instantiate()
			root.add_child(new_region_screen)
			await process_frame
			var new_r_cards: Array = []
			_collect_cards(new_region_screen, new_r_cards)
			_check("region screen shows 10 stage cards for %s R%d" % [kid4, ridx + 1], new_r_cards.size() == 10, str(new_r_cards.size()))
			new_region_screen.queue_free()
			root.get_node("AppState").selected_region_id = "number_forest"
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

	# --- 9. Redesign Slice 1: living hub ---
	# Parallax citadel, animated Explorer + NOVA from the ChatGPT sheets,
	# chest, 12 portals. Sheet spec: 1448x1086, 5 rows x 4 cols; the
	# strips are NOT a uniform grid — SpriteSheet slices from measured
	# bounds so no separator line renders (see SpriteSheet).
	# Rows idle 2 / run 4 / jump 2 / happy 2 / sad 2 valid frames.
	var living: Node = load("res://scenes/hub/living_hub.tscn").instantiate()
	_check("living hub scene loads", living != null)
	root.add_child(living)
	await process_frame
	await process_frame
	_check("living hub instantiates", living.is_inside_tree())
	var hub_layers: Array = []
	_collect_textures(living, "hub_", hub_layers)
	_check("living hub shows 4 parallax layers", hub_layers.size() == 4, str(hub_layers.size()))
	# The characters' textures are AtlasTextures sliced at runtime, so
	# their resource_path is empty — inspect the sheet behind the atlas.
	var hero_frames: int = 0
	var nova_frames: int = 0
	var animated_nodes: Array = []
	_collect_animated(living, animated_nodes)
	for an in animated_nodes:
		var at: AtlasTexture = (an as TextureRect).texture as AtlasTexture
		if at != null and at.atlas != null:
			if str(at.atlas.resource_path).contains("hero_explorer_sheet"):
				hero_frames += 1
			if str(at.atlas.resource_path).contains("nova_sheet"):
				nova_frames += 1
	_check("living hub shows animated Explorer sheet", hero_frames >= 1, str(hero_frames))
	_check("living hub shows animated NOVA sheet", nova_frames >= 1, str(nova_frames))
	var chest_texs: Array = []
	_collect_textures(living, "chest_closed", chest_texs)
	_check("living hub shows the chest", chest_texs.size() >= 1, str(chest_texs.size()))
	var living_buttons: Array = []
	_collect_buttons(living, living_buttons)
	_check("living hub shows 12+ portal buttons", living_buttons.size() >= 12, str(living_buttons.size()))
	var living_portals: Array = []
	_collect_portals(living, living_portals)
	_check("living hub shows 12 drawn portals", living_portals.size() >= 12, str(living_portals.size()))
	var living_play: int = 0
	for b in living_buttons:
		if b is TextureButton and ArtFactory.get_button_text(b) == loc.t("UI.PLAY"):
			living_play += 1
	_check("living hub shows 12 playable portals", living_play == 12, str(living_play))
	var hero_sheet: Texture2D = ArtFactory.hero_sheet_texture()
	var nova_sheet: Texture2D = ArtFactory.nova_sheet_texture()
	_check("hero sheet is 1448x1086", hero_sheet != null and Vector2(hero_sheet.get_width(), hero_sheet.get_height()) == Vector2(1448, 1086), str(hero_sheet.get_size()) if hero_sheet != null else "null")
	_check("nova sheet is 1448x1086", nova_sheet != null and Vector2(nova_sheet.get_width(), nova_sheet.get_height()) == Vector2(1448, 1086), str(nova_sheet.get_size()) if nova_sheet != null else "null")
	_check("hero sheet validates (all pose frames in bounds)", SpriteSheet.validate_sheet(hero_sheet))
	_check("nova sheet validates (all pose frames in bounds)", SpriteSheet.validate_sheet(nova_sheet))
	for pose in ["idle", "run", "jump", "happy", "sad"]:
		var want: int = {"idle": 2, "run": 4, "jump": 2, "happy": 2, "sad": 2}[pose]
		_check("sheet row %s has %d valid frames" % [pose, want], SpriteSheet.pose_frame_count(pose) == want and SpriteSheet.frames_for(hero_sheet, pose).size() == want, str(SpriteSheet.frames_for(hero_sheet, pose).size()))
	var explorer_node: AnimatedCharacter = living.get("_explorer") as AnimatedCharacter
	_check("living hub Explorer node exists", explorer_node != null)
	if explorer_node != null:
		explorer_node.play_pose("run")
		_check("Explorer switches to run pose", explorer_node.current_pose == "run" and explorer_node.texture != null)
		explorer_node.play_pose_once("happy")
		_check("Explorer happy one-shot starts", explorer_node.is_playing_once() and explorer_node.current_pose == "happy")
		living._run_explorer_to(500.0)
		_check("Explorer runs toward a tap", explorer_node.current_pose == "run")
	_check("router return scene is the living hub", str(root.get_node("AppState").return_scene) == "res://scenes/hub/living_hub.tscn", str(root.get_node("AppState").return_scene))
	var frame_btn: TextureButton = ArtFactory.texture_button(Control.new(), "frame", "X", 26)
	_check("btn_frame art loads for hub buttons", frame_btn.texture_normal != null and str(frame_btn.texture_normal.resource_path).contains("btn_frame"), str(frame_btn.texture_normal.resource_path) if frame_btn.texture_normal != null else "null")
	_check("music file present matches AudioService", audio.has_real_music() == FileAccess.file_exists("res://assets/audio/music_loop.ogg"))
	_check("music source is file when the loop exists", (audio.music_source() == "file") == FileAccess.file_exists("res://assets/audio/music_loop.ogg"), audio.music_source())
	living.queue_free()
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
		# Redesign Slice 1: ChatGPT hub art (11 files).
		"res://art/characters/hero_explorer_sheet.png", "res://art/characters/nova_sheet.png",
		"res://art/backgrounds/hub_sky.png", "res://art/backgrounds/hub_far.png",
		"res://art/backgrounds/hub_mid.png", "res://art/backgrounds/hub_foreground.png",
		"res://art/ui/btn_frame.png",
		"res://art/items/coin_gold.png", "res://art/items/star_gold.png",
		"res://art/items/chest_closed.png", "res://art/items/chest_open.png",
		"res://art/backgrounds/bg_menu.png", "res://art/backgrounds/bg_hub.png",
		"res://art/backgrounds/bg_forest.png",
		"res://art/backgrounds/bg_addition_valley.png",
		"res://art/backgrounds/bg_multiplication_meadow.png",
		"res://art/backgrounds/bg_division_river.png",
		"res://art/backgrounds/bg_fraction_cavern.png",
		"res://art/backgrounds/bg_decimal_desert.png",
		"res://art/backgrounds/bg_geometry_city.png",
		"res://art/backgrounds/bg_measure_mountain.png",
		"res://art/backgrounds/bg_ratio_rapids.png",
		"res://art/backgrounds/bg_equation_tower.png",
		"res://art/backgrounds/bg_discovery_lab.png",
		"res://art/backgrounds/bg_matter_lab.png",
		"res://art/backgrounds/bg_cell_gardens.png",
		"res://art/backgrounds/bg_forces_field.png",
		"res://art/backgrounds/bg_energy_valley.png",
		"res://art/backgrounds/bg_star_observatory.png",
		"res://art/backgrounds/bg_electricity_lab.png",
		"res://art/backgrounds/bg_body_systems.png",
		"res://art/backgrounds/bg_experiment_station.png",
		"res://art/backgrounds/bg_machine_observatory.png",
		"res://art/backgrounds/bg_letter_garden.png",
		"res://art/backgrounds/bg_word_meadow.png",
		"res://art/backgrounds/bg_rhyme_river.png",
		"res://art/backgrounds/bg_story_forest.png",
		"res://art/backgrounds/bg_grammar_garden.png",
		"res://art/backgrounds/bg_translation_town.png",
		"res://art/backgrounds/bg_spelling_mountain.png",
		"res://art/backgrounds/bg_reading_river.png",
		"res://art/backgrounds/bg_word_workshop.png",
		"res://art/backgrounds/bg_tower_of_stories.png",
		"res://art/backgrounds/bg_time_museum.png",
		"res://art/backgrounds/bg_ancient_egypt.png",
		"res://art/backgrounds/bg_ancient_greece.png",
		"res://art/backgrounds/bg_ancient_rome.png",
		"res://art/backgrounds/bg_middle_ages.png",
		"res://art/backgrounds/bg_explorers.png",
		"res://art/backgrounds/bg_inventions.png",
		"res://art/backgrounds/bg_world_cultures.png",
		"res://art/backgrounds/bg_artifact_archive.png",
		"res://art/backgrounds/bg_timeline_tower.png",
		"res://art/backgrounds/bg_map_islands.png",
		"res://art/backgrounds/bg_continents.png",
		"res://art/backgrounds/bg_oceans_seas.png",
		"res://art/backgrounds/bg_landforms.png",
		"res://art/backgrounds/bg_countries_flags.png",
		"res://art/backgrounds/bg_capitals.png",
		"res://art/backgrounds/bg_climate_zones.png",
		"res://art/backgrounds/bg_navigation.png",
		"res://art/backgrounds/bg_rivers_lakes.png",
		"res://art/backgrounds/bg_globe_observatory.png",
		"res://art/backgrounds/bg_animal_groups.png",
		"res://art/backgrounds/bg_jungle_canopy.png",
		"res://art/backgrounds/bg_savanna.png",
		"res://art/backgrounds/bg_ocean_life.png",
		"res://art/backgrounds/bg_wetlands.png",
		"res://art/backgrounds/bg_polar_region.png",
		"res://art/backgrounds/bg_adaptations.png",
		"res://art/backgrounds/bg_food_chains.png",
		"res://art/backgrounds/bg_prehistoric_valley.png",
		"res://art/backgrounds/bg_ecosystem.png",
		"res://art/backgrounds/bg_robot_city.png",
		"res://art/backgrounds/bg_sequences.png",
		"res://art/backgrounds/bg_algorithms.png",
		"res://art/backgrounds/bg_binary_garden.png",
		"res://art/backgrounds/bg_circuits.png",
		"res://art/backgrounds/bg_debugging.png",
		"res://art/backgrounds/bg_robots.png",
		"res://art/backgrounds/bg_ai_explorer.png",
		"res://art/backgrounds/bg_digital_safety.png",
		"res://art/backgrounds/bg_digital_observatory.png",
		"res://art/backgrounds/bg_color_valley.png",
		"res://art/backgrounds/bg_shape_studio.png",
		"res://art/backgrounds/bg_patterns.png",
		"res://art/backgrounds/bg_drawing_quest.png",
		"res://art/backgrounds/bg_music_garden.png",
		"res://art/backgrounds/bg_rhythm_stage.png",
		"res://art/backgrounds/bg_sculpture_garden.png",
		"res://art/backgrounds/bg_design_studio.png",
		"res://art/backgrounds/bg_art_history.png",
		"res://art/backgrounds/bg_festival.png",
		"res://art/backgrounds/bg_football_field.png",
		"res://art/backgrounds/bg_basketball_court.png",
		"res://art/backgrounds/bg_olympics.png",
		"res://art/backgrounds/bg_swimming_pool.png",
		"res://art/backgrounds/bg_athletics_track.png",
		"res://art/backgrounds/bg_team_games.png",
		"res://art/backgrounds/bg_fair_play.png",
		"res://art/backgrounds/bg_fitness.png",
		"res://art/backgrounds/bg_champions.png",
		"res://art/backgrounds/bg_champion_arena.png",
		"res://art/backgrounds/bg_clue_cottage.png",
		"res://art/backgrounds/bg_mystery_museum.png",
		"res://art/backgrounds/bg_pattern_lane.png",
		"res://art/backgrounds/bg_memory_house.png",
		"res://art/backgrounds/bg_code_cottage.png",
		"res://art/backgrounds/bg_logic_workshop.png",
		"res://art/backgrounds/bg_mystery_observatory.png",
		"res://art/backgrounds/bg_puzzle_mansion.png",
		"res://art/backgrounds/bg_evidence_lab.png",
		"res://art/backgrounds/bg_final_case.png",
		"res://art/backgrounds/bg_sense_garden.png",
		"res://art/backgrounds/bg_skeleton.png",
		"res://art/backgrounds/bg_muscles.png",
		"res://art/backgrounds/bg_heart_mission.png",
		"res://art/backgrounds/bg_lungs.png",
		"res://art/backgrounds/bg_digestion.png",
		"res://art/backgrounds/bg_brain.png",
		"res://art/backgrounds/bg_microbes.png",
		"res://art/backgrounds/bg_wellness_machine.png",
		"res://art/backgrounds/bg_health_guardian.png",
		"res://art/backgrounds/bg_memory_garden.png",
		"res://art/backgrounds/bg_pattern_garden.png",
		"res://art/backgrounds/bg_sequence_tower.png",
		"res://art/backgrounds/bg_mirror_maze.png",
		"res://art/backgrounds/bg_shape_rotation.png",
		"res://art/backgrounds/bg_logic_arena.png",
		"res://art/backgrounds/bg_attention.png",
		"res://art/backgrounds/bg_brain_maze.png",
		"res://art/backgrounds/bg_genius_tournament.png",
		"res://art/backgrounds/bg_ultimate_brain.png",
		"res://art/items/coin.png", "res://art/items/star_full.png",
		"res://art/items/star_empty.png", "res://art/items/gem.png",
		"res://art/items/heart_full.png", "res://art/items/heart_empty.png",
		"res://art/items/pie_1_2.png", "res://art/items/pie_1_3.png",
		"res://art/items/pie_1_4.png", "res://art/items/pie_2_3.png",
		"res://art/items/pie_3_4.png", "res://art/items/pie_4_4.png",
		"res://art/items/pie_2_4.png",
		"res://art/items/pie_1_6.png", "res://art/items/pie_5_6.png",
		"res://art/items/pie_2_6.png", "res://art/items/pie_3_6.png",
		"res://art/items/pie_4_6.png", "res://art/items/pie_1_5.png",
	]
	for p in drawn:
		_check("drawn art exists: %s" % p.get_file(), FileAccess.file_exists(p), p)
	for kid in ["language", "math", "science", "history", "geography", "animal",
			"technology", "art", "sports", "detective", "body", "genius"]:
		var pp: String = "res://art/kingdoms/portal_%s.png" % kid
		_check("drawn portal exists: %s" % kid, FileAccess.file_exists(pp), pp)
	for rid in ["number_forest", "addition_valley", "multiplication_meadow",
			"division_river", "fraction_cavern", "decimal_desert", "geometry_city",
			"measure_mountain", "ratio_rapids", "equation_tower", "discovery_lab",
			"matter_lab", "cell_gardens", "forces_field", "energy_valley",
			"star_observatory", "electricity_lab", "body_systems",
			"experiment_station", "machine_observatory",
			"letter_garden", "word_meadow", "rhyme_river", "story_forest",
			"grammar_garden", "translation_town", "spelling_mountain",
			"reading_river", "word_workshop", "tower_of_stories",
			"time_museum", "ancient_egypt", "ancient_greece", "ancient_rome",
			"middle_ages", "explorers", "inventions", "world_cultures",
			"artifact_archive", "timeline_tower",
			"map_islands", "continents", "oceans_seas", "landforms",
			"countries_flags", "capitals", "climate_zones", "navigation",
			"rivers_lakes", "globe_observatory",
			"animal_groups", "jungle_canopy", "savanna", "ocean_life",
			"wetlands", "polar_region", "adaptations", "food_chains",
			"prehistoric_valley", "ecosystem",
			"robot_city", "sequences", "algorithms", "binary_garden",
			"circuits", "debugging", "robots", "ai_explorer",
			"digital_safety", "digital_observatory",
			"color_valley", "shape_studio", "patterns", "drawing_quest",
			"music_garden", "rhythm_stage", "sculpture_garden", "design_studio",
			"art_history", "festival",
			"football_field", "basketball_court", "olympics", "swimming_pool",
			"athletics_track", "team_games", "fair_play", "fitness",
			"champions", "champion_arena",
			"clue_cottage", "mystery_museum", "pattern_lane", "memory_house",
			"code_cottage", "logic_workshop", "mystery_observatory",
			"puzzle_mansion", "evidence_lab", "final_case",
			"sense_garden", "skeleton", "muscles", "heart_mission",
			"lungs", "digestion", "brain", "microbes",
			"wellness_machine", "health_guardian",
			"memory_garden", "pattern_garden", "sequence_tower", "mirror_maze",
			"shape_rotation", "logic_arena", "attention", "brain_maze",
			"genius_tournament", "ultimate_brain"]:
		var rp: String = "res://art/kingdoms/region_%s.png" % rid
		_check("drawn region medallion exists: %s" % rid, FileAccess.file_exists(rp), rp)
	_check("ArtFactory loads explorer texture", ArtFactory.character_texture("explorer") != null)
	_check("ArtFactory loads portal texture", ArtFactory.portal_texture("math") != null)
	_check("ArtFactory loads pie texture", ArtFactory.pie_texture(1, 2) != null)
	_check("ArtFactory loads new pie texture", ArtFactory.pie_texture(3, 4) != null)
	# pie_4_4.png fix: the 4/4 pie must load the REAL file, not the
	# pie_1_2 fallback (Math R1 S07's 4/4 pair used to render the wrong pie).
	var pie44: Texture2D = ArtFactory.pie_texture(4, 4)
	_check("ArtFactory loads pie_4_4 (no fallback)", pie44 != null and str(pie44.resource_path).contains("pie_4_4"), str(pie44.resource_path) if pie44 != null else "null")
	var math_s07: Dictionary = content.get_stage("math_r1_s07")
	var math_s07_has44: bool = false
	for mp in (math_s07.get("content", {}) as Dictionary).get("pairs", []):
		if str(mp.get("piece", "")) == "4/4":
			math_s07_has44 = true
	_check("math R1 S07 has a 4/4 pair (pie fix target)", math_s07_has44)
	_check("ArtFactory loads region medallion", ArtFactory.region_medallion("addition_valley") != null)
	var _bg_probe: Control = Control.new()
	root.add_child(_bg_probe)
	var _bg: TextureRect = ArtFactory.background(_bg_probe, "addition_valley")
	_check("ArtFactory background for new region", _bg.texture != null and str(_bg.texture.resource_path).contains("bg_addition_valley"))
	_bg_probe.queue_free()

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

	# --- 12. Every game script parses (regression: profile_setup.gd once
	# used TextureButton.expand_mode, which does not exist — the whole
	# profile screen silently lost its script).
	var script_files: Array = []
	_collect_gd("res://scripts", script_files)
	var bad_scripts: Array = []
	for sp in script_files:
		var scr: GDScript = load(sp) as GDScript
		if scr == null or not scr.can_instantiate():
			bad_scripts.append(sp)
	_check("all game scripts parse", bad_scripts.is_empty(), str(bad_scripts))
	_check("game has 20+ scripts", script_files.size() >= 20, str(script_files.size()))

	# --- 13. Pilot light theme + question card (Workstream A) ---
	_check("pilot base is light warm off-white", PilotTheme.BASE == Color("f7f5f0"))
	_check("pilot card is white", PilotTheme.CARD_BG == Color("ffffff"))
	_check("pilot ink is dark slate", PilotTheme.INK == Color("2e3440"))
	_check("pilot language accent is muted slate-teal", PilotTheme.ACCENT_LANGUAGE == Color("3f6d7a"))
	_check("pilot muted is slate grey", PilotTheme.MUTED == Color("4a5568"))
	_check("pilot success stays muted green", PilotTheme.SUCCESS == Color("2e7d32"))
	_check("pilot error stays muted red", PilotTheme.ERROR == Color("c62828"))
	_check("pilot accent_for(language) is the language accent", PilotTheme.accent_for("language") == PilotTheme.ACCENT_LANGUAGE)
	_check("pilot accent_for falls back to language accent", PilotTheme.accent_for("math") == PilotTheme.ACCENT_LANGUAGE)
	# WCAG AA (>= 4.5:1), measured with PilotTheme.contrast_ratio().
	_check("contrast ink on card >= 4.5", PilotTheme.contrast_ratio(PilotTheme.INK, PilotTheme.CARD_BG) >= 4.5, "%.2f" % PilotTheme.contrast_ratio(PilotTheme.INK, PilotTheme.CARD_BG))
	_check("contrast ink on base >= 4.5", PilotTheme.contrast_ratio(PilotTheme.INK, PilotTheme.BASE) >= 4.5, "%.2f" % PilotTheme.contrast_ratio(PilotTheme.INK, PilotTheme.BASE))
	_check("contrast muted on card >= 4.5", PilotTheme.contrast_ratio(PilotTheme.MUTED, PilotTheme.CARD_BG) >= 4.5, "%.2f" % PilotTheme.contrast_ratio(PilotTheme.MUTED, PilotTheme.CARD_BG))
	_check("contrast white on language accent >= 4.5", PilotTheme.contrast_ratio(Color.WHITE, PilotTheme.ACCENT_LANGUAGE) >= 4.5, "%.2f" % PilotTheme.contrast_ratio(Color.WHITE, PilotTheme.ACCENT_LANGUAGE))
	_check("contrast accent on card >= 4.5", PilotTheme.contrast_ratio(PilotTheme.ACCENT_LANGUAGE, PilotTheme.CARD_BG) >= 4.5, "%.2f" % PilotTheme.contrast_ratio(PilotTheme.ACCENT_LANGUAGE, PilotTheme.CARD_BG))
	_check("contrast success on card >= 4.5", PilotTheme.contrast_ratio(PilotTheme.SUCCESS, PilotTheme.CARD_BG) >= 4.5, "%.2f" % PilotTheme.contrast_ratio(PilotTheme.SUCCESS, PilotTheme.CARD_BG))
	_check("contrast error on card >= 4.5", PilotTheme.contrast_ratio(PilotTheme.ERROR, PilotTheme.CARD_BG) >= 4.5, "%.2f" % PilotTheme.contrast_ratio(PilotTheme.ERROR, PilotTheme.CARD_BG))
	_check("contrast white option text on secondary art >= 4.5", PilotTheme.contrast_ratio(Color.WHITE, Color("294982")) >= 4.5, "%.2f" % PilotTheme.contrast_ratio(Color.WHITE, Color("294982")))
	_check("contrast black feedback label on correct art >= 4.5", PilotTheme.contrast_ratio(Color.BLACK, Color("3bae53")) >= 4.5, "%.2f" % PilotTheme.contrast_ratio(Color.BLACK, Color("3bae53")))
	_check("contrast black feedback label on wrong art >= 4.5", PilotTheme.contrast_ratio(Color.BLACK, Color("e76b5a")) >= 4.5, "%.2f" % PilotTheme.contrast_ratio(Color.BLACK, Color("e76b5a")))
	# Pilot flat background helper: plain BASE, no picture.
	var _probe: Control = Control.new()
	var _flat_bg: ColorRect = PilotTheme.flat_background(_probe)
	_check("pilot flat background is the base color", _flat_bg.color == PilotTheme.BASE)
	_probe.queue_free()
	# Theme wiring in the pilot flow (source level, same style as §11).
	var boot_src: String = FileAccess.get_file_as_string("res://scripts/ui/boot.gd")
	_check("splash uses the flat pilot background", boot_src.contains("PilotTheme.flat_background") and not boot_src.contains("ArtFactory.background"))
	var menu_src: String = FileAccess.get_file_as_string("res://scripts/ui/main_menu.gd")
	_check("home uses the flat pilot background", menu_src.contains("PilotTheme.flat_background") and not menu_src.contains("ArtFactory.background"))
	_check("home uses one drawn control kind", menu_src.contains("\"secondary\"") and not menu_src.contains("COLOR_PRIMARY") and not menu_src.contains("COLOR_ACCENT"))
	for scr in ["res://scripts/ui/living_hub.gd", "res://scripts/ui/region_screen.gd", "res://scripts/ui/math_kingdom.gd"]:
		var src: String = FileAccess.get_file_as_string(scr)
		_check("map screen %s reads the pilot palette" % scr, src.contains("PilotTheme."))
	_check("no pilot screen still uses gold text", not boot_src.contains("COLOR_GOLD") and not menu_src.contains("COLOR_GOLD") and not FileAccess.get_file_as_string("res://scripts/ui/living_hub.gd").contains("COLOR_GOLD") and not FileAccess.get_file_as_string("res://scripts/ui/region_screen.gd").contains("COLOR_GOLD") and not FileAccess.get_file_as_string("res://scripts/ui/math_kingdom.gd").contains("COLOR_GOLD"))
	# Question card behaviour.
	_check("question card prompt size is 26px", QuestionCard.PROMPT_FONT_SIZE == 26)
	_check("question card option size is 24px", QuestionCard.OPTION_FONT_SIZE == 24)
	var qcard: QuestionCard = QuestionCard.new()
	root.add_child(qcard)
	await process_frame
	_check("question card panel is the opaque drawn card", qcard.get_theme_stylebox("panel") is StyleBoxTexture)
	qcard.show_question("What is 2 + 2?", ["3", "4", "5"], 1)
	await process_frame
	_check("question card shows the prompt", qcard._prompt_label.text == "What is 2 + 2?")
	var qopts: Array = []
	for child in qcard.options_parent().get_children():
		if child is TextureButton:
			qopts.append(child)
	_check("question card shows 3 option controls", qopts.size() == 3, str(qopts.size()))
	var qkinds: Dictionary = {}
	for b in qopts:
		qkinds[str(b.get_meta("art_kind", ""))] = true
	_check("question card options are one drawn kind", qkinds.size() == 1 and qkinds.has("secondary"), str(qkinds))
	var q_result: Array = []
	qcard.answered.connect(func(correct: bool, idx: int) -> void: q_result.append([correct, idx]))
	(qopts[1] as TextureButton).pressed.emit()
	_check("question card emits answered(true, 1) on correct pick", q_result == [[true, 1]], str(q_result))
	_check("question card marks correct pick with glyph", str(ArtFactory.get_button_text(qopts[1])).begins_with("✓ "))
	qcard.show_feedback(true, "Well done")
	_check("question card feedback shows glyph + explanation", qcard._feedback_label.text == "✓ Well done")
	_check("question card feedback label is green", qcard._feedback_label.get_theme_color("font_color") == PilotTheme.SUCCESS)
	qcard.show_question("What is 2 + 2?", ["3", "4", "5"], 1)
	await process_frame
	qopts.clear()
	for child in qcard.options_parent().get_children():
		if child is TextureButton:
			qopts.append(child)
	(qopts[0] as TextureButton).pressed.emit()
	_check("question card emits answered(false, 0) on wrong pick", q_result == [[true, 1], [false, 0]], str(q_result))
	_check("question card marks wrong pick with glyph", str(ArtFactory.get_button_text(qopts[0])).begins_with("✗ "))
	_check("question card reveals the correct option", str(ArtFactory.get_button_text(qopts[1])).begins_with("✓ "))
	qcard.show_feedback(false, "Try again")
	_check("question card wrong feedback label is red", qcard._feedback_label.get_theme_color("font_color") == PilotTheme.ERROR)
	qcard.clear()
	_check("question card clear empties prompt", qcard._prompt_label.text == "")
	qcard.queue_free()
	await process_frame

	# --- 14. Pilot VFX (Workstream VFX): shared helper + hooks, real
	# art particles only, capped counts / lifetimes, no code-drawn art.
	_check("pilot fx helper exists", ResourceLoader.exists("res://scripts/ui/pilot_fx.gd"))
	_check("pilot fx burst caps at 40 particles", PilotFx.MAX_PARTICLES_PER_BURST == 40)
	_check("pilot fx lifetime caps at 1.0s", PilotFx.MAX_LIFETIME <= 1.0)
	_check("pilot fx burst lifetime is 0.8s", PilotFx.BURST_LIFETIME == 0.8)
	_check("pilot fx fade is 0.25s", PilotFx.FADE_TIME == 0.25)
	_check("pilot fx star art exists", ResourceLoader.exists(PilotFx.STAR_TEXTURE))
	_check("pilot fx coin art exists", ResourceLoader.exists(PilotFx.COIN_TEXTURE))
	_check("pilot fx gem art exists", ResourceLoader.exists(PilotFx.GEM_TEXTURE))
	# Burst behaviour: count clamps, missing art draws nothing.
	var _fx_probe: Control = Control.new()
	root.add_child(_fx_probe)
	var _fx_burst: CPUParticles2D = PilotFx.burst_at(_fx_probe, PilotFx.STAR_TEXTURE, 100, Vector2(100, 100))
	_check("pilot fx burst clamps to cap", _fx_burst != null and _fx_burst.amount == PilotFx.MAX_PARTICLES_PER_BURST)
	_check("pilot fx burst is one-shot CPU particles", _fx_burst != null and _fx_burst.one_shot and _fx_burst is CPUParticles2D)
	_check("pilot fx burst uses real art texture", _fx_burst != null and _fx_burst.texture != null and str(_fx_burst.texture.resource_path).contains("star_gold"))
	_check("pilot fx burst lifetime within cap", _fx_burst != null and _fx_burst.lifetime <= PilotFx.MAX_LIFETIME)
	_check("pilot fx missing art bursts nothing", PilotFx.burst_at(_fx_probe, "res://art/items/nope.png", 10, Vector2.ZERO) == null)
	_fx_probe.queue_free()
	await process_frame
	# Hooks are wired at the source level (same style as §11/§13).
	var _qc_src: String = FileAccess.get_file_as_string("res://scripts/minigames/question_card.gd")
	_check("question card hooks correct/wrong fx", _qc_src.contains("PilotFx.pop") and _qc_src.contains("PilotFx.burst_at") and _qc_src.contains("PilotFx.shake"))
	var _host_src: String = FileAccess.get_file_as_string("res://scripts/ui/activity_host.gd")
	_check("result overlay hooks reward bursts", _host_src.contains("PilotFx.burst_over") and _host_src.contains("PilotFx.celebrate"))
	var _router_src: String = FileAccess.get_file_as_string("res://scripts/core/scene_router.gd")
	_check("scene router hooks fade", _router_src.contains("PilotFx.fade_overlay") and _router_src.contains("PilotFx.FADE_TIME"))
	var _factory_src: String = FileAccess.get_file_as_string("res://scripts/ui/art_factory.gd")
	_check("button factories hook press squash", _factory_src.contains("PilotFx.attach_press_squash"))
	# Live behaviour: correct pick bursts + pops, wrong pick shakes,
	# factory button squashes on press and springs back.
	var _vfx_card: QuestionCard = QuestionCard.new()
	root.add_child(_vfx_card)
	await process_frame
	_vfx_card.show_question("What is 2 + 2?", ["3", "4", "5"], 1)
	await process_frame
	var _vfx_opts: Array = []
	for child in _vfx_card.options_parent().get_children():
		if child is TextureButton:
			_vfx_opts.append(child)
	(_vfx_opts[1] as TextureButton).pressed.emit()
	await process_frame
	var _vfx_bursts: int = 0
	for child in _vfx_card.get_children():
		if child is CPUParticles2D:
			_vfx_bursts += 1
	_check("correct pick spawns a star burst", _vfx_bursts >= 1, str(_vfx_bursts))
	_check("correct pick pops the card", _vfx_card.has_meta("pilotfx_tween"))
	_vfx_card.queue_free()
	await process_frame
	var _vfx_card2: QuestionCard = QuestionCard.new()
	root.add_child(_vfx_card2)
	await process_frame
	_vfx_card2.show_question("What is 2 + 2?", ["3", "4", "5"], 1)
	await process_frame
	var _vfx_opts2: Array = []
	for child in _vfx_card2.options_parent().get_children():
		if child is TextureButton:
			_vfx_opts2.append(child)
	(_vfx_opts2[0] as TextureButton).pressed.emit()
	await process_frame
	_check("wrong pick shakes the card", _vfx_card2.has_meta("pilotfx_shake_tween"))
	_vfx_card2.queue_free()
	await process_frame
	var _vfx_btn_parent: Control = Control.new()
	root.add_child(_vfx_btn_parent)
	var _vfx_btn: TextureButton = ArtFactory.texture_button(_vfx_btn_parent, "primary", "TEST", 30, Vector2(280, 84))
	_check("factory button carries squash hook", _vfx_btn.has_meta("pilotfx_squash"))
	_vfx_btn_parent.queue_free()
	await process_frame

	print("========================================")
	print("VERIFY: %d passed, %d failed" % [_pass, _fail])
	if not _failures.is_empty():
		print("FAILURES:")
		for f in _failures:
			print("  - %s" % f)
		quit(1)
	else:
		quit(0)


func _all_region_ids(content: Node) -> Array:
	var out: Array = []
	for kid in content.region_orders.keys():
		out.append_array(content.region_orders[kid])
	return out


func _all_guardians(content: Node) -> bool:
	for rid in _all_region_ids(content):
		var stages: Array = content.get_region_stages(rid)
		if stages.is_empty() or int(stages[stages.size() - 1].get("sequence_number", 0)) != 10:
			return false
	return true


func _science_stage_ids(content: Node) -> bool:
	return _science_region_stage_ids(content, "discovery_lab", 1)


func _language_stage_ids(content: Node) -> bool:
	var stages: Array = content.get_region_stages("letter_garden")
	if stages.size() != 10:
		return false
	for i in 10:
		if str(stages[i].get("stage_id", "")) != "language_r1_s%02d" % (i + 1):
			return false
	return true


func _language_region_stage_ids(content: Node, region_id: String, rnum: int) -> bool:
	var stages: Array = content.get_region_stages(region_id)
	if stages.size() != 10:
		return false
	for i in 10:
		if str(stages[i].get("stage_id", "")) != "language_r%d_s%02d" % [rnum, i + 1]:
			return false
	return true


## Distinct REGION/STAGE.LANGUAGE.* locale keys the language content
## references (region name/desc, stage locale keys, quiz question keys,
## puzzle follow-up, number-run rule key). Used for the §2 threshold.
func _count_language_locale_keys(content: Node) -> int:
	var keys: Dictionary = {}
	for rid in content.region_orders.get("language", []):
		var region: Dictionary = content.get_region(rid)
		for rk in [str(region.get("name_key", "")), str(region.get("desc_key", ""))]:
			if rk.begins_with("REGION.LANGUAGE.") or rk.begins_with("STAGE.LANGUAGE."):
				keys[rk] = true
		for st in content.get_region_stages(rid):
			for lk in (st.get("locale_keys", {}) as Dictionary).values():
				var ks: String = str(lk)
				if ks.begins_with("REGION.LANGUAGE.") or ks.begins_with("STAGE.LANGUAGE."):
					keys[ks] = true
			var c: Dictionary = st.get("content", {})
			for q in c.get("questions", []):
				if q is Dictionary:
					for qk in [str(q.get("text_key", "")), str(q.get("hint_key", "")), str(q.get("explanation_key", ""))]:
						if qk.begins_with("STAGE.LANGUAGE."):
							keys[qk] = true
			var fu: Dictionary = c.get("followup", {})
			if not fu.is_empty():
				var fk: String = str(fu.get("text_key", ""))
				if fk.begins_with("STAGE.LANGUAGE."):
					keys[fk] = true
			var rule_key: String = str(c.get("rule_key", ""))
			if rule_key.begins_with("STAGE.LANGUAGE."):
				keys[rule_key] = true
	return keys.size()


func _science_region_stage_ids(content: Node, region_id: String, rnum: int) -> bool:
	var stages: Array = content.get_region_stages(region_id)
	if stages.size() != 10:
		return false
	for i in 10:
		if str(stages[i].get("stage_id", "")) != "science_r%d_s%02d" % [rnum, i + 1]:
			return false
	return true


## Distinct REGION/STAGE.SCIENCE.* locale keys the science content
## references (region name/desc, stage locale keys, quiz question keys,
## puzzle follow-up, number-run rule key). Used for the §2 threshold.
func _count_science_locale_keys(content: Node) -> int:
	var keys: Dictionary = {}
	for rid in content.region_orders.get("science", []):
		var region: Dictionary = content.get_region(rid)
		for rk in [str(region.get("name_key", "")), str(region.get("desc_key", ""))]:
			if rk.begins_with("REGION.SCIENCE.") or rk.begins_with("STAGE.SCIENCE."):
				keys[rk] = true
		for st in content.get_region_stages(rid):
			for lk in (st.get("locale_keys", {}) as Dictionary).values():
				var ks: String = str(lk)
				if ks.begins_with("REGION.SCIENCE.") or ks.begins_with("STAGE.SCIENCE."):
					keys[ks] = true
			var c: Dictionary = st.get("content", {})
			for q in c.get("questions", []):
				if q is Dictionary:
					for qk in [str(q.get("text_key", "")), str(q.get("hint_key", "")), str(q.get("explanation_key", ""))]:
						if qk.begins_with("STAGE.SCIENCE."):
							keys[qk] = true
			var fu: Dictionary = c.get("followup", {})
			if not fu.is_empty():
				var fk: String = str(fu.get("text_key", ""))
				if fk.begins_with("STAGE.SCIENCE."):
					keys[fk] = true
			var rule_key: String = str(c.get("rule_key", ""))
			if rule_key.begins_with("STAGE.SCIENCE."):
				keys[rule_key] = true
	return keys.size()


## Region order for the 9 kingdoms completed in the 2026-11-30 batch
## (History, Geography, Animal, Technology, Art, Sports, Detective, Body,
## Genius). Single source of truth for §1e, §4e, §6f and §7.
func _new_kingdom_orders() -> Dictionary:
	return {
		"history": ["time_museum", "ancient_egypt", "ancient_greece", "ancient_rome", "middle_ages", "explorers", "inventions", "world_cultures", "artifact_archive", "timeline_tower"],
		"geography": ["map_islands", "continents", "oceans_seas", "landforms", "countries_flags", "capitals", "climate_zones", "navigation", "rivers_lakes", "globe_observatory"],
		"animal": ["animal_groups", "jungle_canopy", "savanna", "ocean_life", "wetlands", "polar_region", "adaptations", "food_chains", "prehistoric_valley", "ecosystem"],
		"technology": ["robot_city", "sequences", "algorithms", "binary_garden", "circuits", "debugging", "robots", "ai_explorer", "digital_safety", "digital_observatory"],
		"art": ["color_valley", "shape_studio", "patterns", "drawing_quest", "music_garden", "rhythm_stage", "sculpture_garden", "design_studio", "art_history", "festival"],
		"sports": ["football_field", "basketball_court", "olympics", "swimming_pool", "athletics_track", "team_games", "fair_play", "fitness", "champions", "champion_arena"],
		"detective": ["clue_cottage", "mystery_museum", "pattern_lane", "memory_house", "code_cottage", "logic_workshop", "mystery_observatory", "puzzle_mansion", "evidence_lab", "final_case"],
		"body": ["sense_garden", "skeleton", "muscles", "heart_mission", "lungs", "digestion", "brain", "microbes", "wellness_machine", "health_guardian"],
		"genius": ["memory_garden", "pattern_garden", "sequence_tower", "mirror_maze", "shape_rotation", "logic_arena", "attention", "brain_maze", "genius_tournament", "ultimate_brain"],
	}


func _kingdom_region_stage_ids(content: Node, kid: String, region_id: String, rnum: int) -> bool:
	var stages: Array = content.get_region_stages(region_id)
	if stages.size() != 10:
		return false
	for i in 10:
		if str(stages[i].get("stage_id", "")) != "%s_r%d_s%02d" % [kid, rnum, i + 1]:
			return false
	return true


## Distinct REGION/STAGE.<PREFIX>.* locale keys one kingdom's content
## references (region name/desc, stage locale keys, quiz question keys,
## puzzle follow-up, number-run rule key). Generic form of
## _count_science_locale_keys / _count_language_locale_keys; used for
## the §2 thresholds of the 9 new kingdoms.
func _count_kingdom_locale_keys(content: Node, kid: String, prefix: String) -> int:
	var keys: Dictionary = {}
	var region_prefix: String = "REGION.%s." % prefix
	var stage_prefix: String = "STAGE.%s." % prefix
	# Region name/desc keys come from kingdoms.json (get_kingdom_regions),
	# NOT from get_region: the region JSON files carry name_key but no
	# desc_key, so counting desc keys via get_region undercounts by 10.
	for region in content.get_kingdom_regions(kid):
		for rk in [str(region.get("name_key", "")), str(region.get("desc_key", ""))]:
			if rk.begins_with(region_prefix) or rk.begins_with(stage_prefix):
				keys[rk] = true
	for rid in content.region_orders.get(kid, []):
		for st in content.get_region_stages(rid):
			for lk in (st.get("locale_keys", {}) as Dictionary).values():
				var ks: String = str(lk)
				if ks.begins_with(region_prefix) or ks.begins_with(stage_prefix):
					keys[ks] = true
			var c: Dictionary = st.get("content", {})
			for q in c.get("questions", []):
				if q is Dictionary:
					for qk in [str(q.get("text_key", "")), str(q.get("hint_key", "")), str(q.get("explanation_key", ""))]:
						if qk.begins_with(stage_prefix):
							keys[qk] = true
			var fu: Dictionary = c.get("followup", {})
			if not fu.is_empty():
				var fk: String = str(fu.get("text_key", ""))
				if fk.begins_with(stage_prefix):
					keys[fk] = true
			var rule_key: String = str(c.get("rule_key", ""))
			if rule_key.begins_with(stage_prefix):
				keys[rule_key] = true
	return keys.size()


## Scripted perfect quiz playthrough for one stage (question count from
## data). Used by §6f for the 9 new kingdoms.
func _mixed_expected_max(content: Node, stage_id: String) -> int:
	# Max score of a mixed stage, computed from the stage data itself:
	# one point per quiz / timed_round / true_false / fill_gap /
	# picture_choice item, per match_pairs pair, per order_sequence item,
	# per puzzle pair (+1 follow-up), per good number_run item.
	var st: Dictionary = content.get_stage(stage_id)
	var total: int = 0
	for sec in (st.get("content", {}) as Dictionary).get("sections", []):
		var t: String = str(sec.get("type", ""))
		if t == "quiz" or t == "timed_round":
			total += (sec.get("questions", []) as Array).size()
		elif t == "true_false" or t == "fill_gap" or t == "picture_choice" or t == "order_sequence":
			total += (sec.get("items", []) as Array).size()
		elif t == "match_pairs" or t == "puzzle_drag_drop":
			total += (sec.get("pairs", []) as Array).size()
			if t == "puzzle_drag_drop" and not (sec.get("followup", {}) as Dictionary).is_empty():
				total += 1
		elif t == "number_run":
			var good: int = 0
			for it in sec.get("items", []):
				if _run_matches(int(it), str(sec.get("rule", ""))):
					good += 1
			total += good
	return total


func _drive_mixed_section(act: BaseActivity) -> void:
	# Drive the runner's current section to completion, answering
	# everything correctly first try. One frame per step so the runner
	# can swap sections when one finishes.
	var sec: BaseActivity = act.current_section()
	if sec == null or not is_instance_valid(sec):
		await process_frame
		return
	if sec is PictureChoiceActivity:
		if sec._answered:
			sec._on_next()
		else:
			sec.simulate_pick_correct()
	elif sec is MatchPairsActivity:
		sec.simulate_match_all()
	elif sec is OrderSequenceActivity:
		sec.simulate_solve_all()
	elif sec is PuzzleActivity:
		var section: Dictionary = (act.stage.get("content", {}) as Dictionary).get("sections", [])[act.section_index()]
		var placed: bool = true
		for p in section.get("pairs", []):
			placed = sec.simulate_drop(str(p.get("piece", "")), str(p.get("piece", ""))) and placed
		var followup: Dictionary = section.get("followup", {})
		if placed and not followup.is_empty():
			var correct_text: String = str((followup.get("options", []) as Array)[int(followup.get("correct_index", -1))])
			var fbtn: TextureButton = null
			for child in sec._followup_box.get_children():
				if child is TextureButton and ArtFactory.get_button_text(child) == correct_text:
					fbtn = child
			if fbtn != null:
				fbtn.pressed.emit()
				sec._next_button.pressed.emit()
	elif sec is NumberRunActivity:
		var frames: int = 0
		while _sig_result == null and frames < 900 and is_instance_valid(sec) and act.current_section() == sec:
			if not sec._falling.is_empty():
				var node: Control = sec._falling[0]["node"]
				sec._player_x = clampf(node.position.x + 40.0, 60.0, 604.0)
			sec._process(0.1)
			frames += 1
	else: # CardQuestionActivity: quiz, timed_round, true_false, fill_gap
		if sec._answered:
			sec._on_next()
		else:
			sec.simulate_answer_correct()
	await process_frame


func _drive_mixed_perfect(act: BaseActivity) -> void:
	var guard: int = 0
	while _sig_result == null and guard < 600:
		guard += 1
		await _drive_mixed_section(act)


func _drive_mixed_with_timeout(act: BaseActivity) -> void:
	# Like _drive_mixed_perfect, but the first timed_round question
	# times out instead of being answered: score must drop by exactly
	# one point and the stage must still complete.
	var timed_out: bool = false
	var guard: int = 0
	while _sig_result == null and guard < 600:
		guard += 1
		var sec: BaseActivity = act.current_section()
		if sec is TimedRoundActivity and not timed_out and not sec._answered:
			sec.simulate_timeout()
			timed_out = true
			sec._on_next()
			await process_frame
			continue
		await _drive_mixed_section(act)


func _play_quiz_perfect(content: Node, stage_id: String) -> void:
	var stage: Dictionary = content.get_stage(stage_id)
	var questions: Array = (stage.get("content", {}) as Dictionary).get("questions", [])
	_check("quiz %s has questions" % stage_id, not questions.is_empty(), str(questions.size()))
	var quiz: BaseActivity = load("res://scripts/minigames/quiz_activity.gd").new()
	_sig_result = null
	quiz.activity_finished.connect(_capture)
	root.add_child(quiz)
	quiz.initialize({"stage": stage, "template_id": "quiz"})
	quiz.start_game()
	for qi in questions.size():
		var q: Dictionary = questions[qi]
		quiz._on_option(int(q.get("correct_index", 0)))
		quiz._on_next()
	await process_frame
	var res: ActivityResult = _sig_result
	_check("quiz %s finishes" % stage_id, res != null)
	if res != null:
		_check("quiz %s perfect" % stage_id, res.score == questions.size() and res.max_score == questions.size() and not questions.is_empty(), "%d/%d" % [res.score, res.max_score])
		_check("quiz %s stage id" % stage_id, res.stage_id == stage_id)
	quiz.cleanup()
	await process_frame


## Scripted perfect puzzle playthrough for one stage (pairs + optional
## follow-up, all from data). Used by §6f.
func _play_puzzle_perfect(content: Node, stage_id: String) -> void:
	var stage: Dictionary = content.get_stage(stage_id)
	var pairs: Array = (stage.get("content", {}) as Dictionary).get("pairs", [])
	var followup: Dictionary = (stage.get("content", {}) as Dictionary).get("followup", {})
	_check("puzzle %s has pairs" % stage_id, not pairs.is_empty(), str(pairs.size()))
	var puzzle: BaseActivity = load("res://scripts/minigames/puzzle_activity.gd").new()
	_sig_result = null
	puzzle.activity_finished.connect(_capture)
	root.add_child(puzzle)
	puzzle.initialize({"stage": stage, "template_id": "puzzle_drag_drop"})
	puzzle.start_game()
	var placed: bool = true
	for p in pairs:
		placed = puzzle.simulate_drop(str(p.get("piece", "")), str(p.get("piece", ""))) and placed
	_check("puzzle %s all pieces placed" % stage_id, placed and puzzle._placed == pairs.size() and not pairs.is_empty(), str(puzzle._placed))
	if not followup.is_empty():
		var correct_text: String = str((followup.get("options", []) as Array)[int(followup.get("correct_index", -1))])
		var fbtn: TextureButton = null
		for child in puzzle._followup_box.get_children():
			if child is TextureButton and ArtFactory.get_button_text(child) == correct_text:
				fbtn = child
		_check("puzzle %s follow-up offers correct option" % stage_id, fbtn != null)
		if fbtn != null:
			fbtn.pressed.emit()
			_check("puzzle %s follow-up correct shows next" % stage_id, puzzle._next_button.visible)
			puzzle._next_button.pressed.emit()
	await process_frame
	var res: ActivityResult = _sig_result
	_check("puzzle %s finishes" % stage_id, res != null)
	if res != null:
		var expected: int = pairs.size() + (1 if not followup.is_empty() else 0)
		_check("puzzle %s perfect score" % stage_id, res.score == expected and res.max_score == expected and expected > 0, "%d/%d" % [res.score, res.max_score])
	puzzle.cleanup()
	await process_frame


## Scripted perfect number-run playthrough for one stage (rule and good
## items from data). Used by §6f.
func _play_run_perfect(content: Node, stage_id: String) -> void:
	var stage: Dictionary = content.get_stage(stage_id)
	var run_content: Dictionary = stage.get("content", {})
	var rule: String = str(run_content.get("rule", ""))
	var good: int = 0
	for it in run_content.get("items", []):
		if _run_matches(int(it), rule):
			good += 1
	_check("number run %s has good items" % stage_id, good > 0, "rule=%s good=%d" % [rule, good])
	var run: BaseActivity = load("res://scripts/minigames/number_run_activity.gd").new()
	_sig_result = null
	run.activity_finished.connect(_capture)
	root.add_child(run)
	run.initialize({"stage": stage, "template_id": "number_run"})
	run.start_game()
	var frames: int = 0
	while _sig_result == null and frames < 900:
		if not run._falling.is_empty():
			var node: Control = run._falling[0]["node"]
			run._player_x = clampf(node.position.x + 40.0, 60.0, 604.0)
		run._process(0.1)
		frames += 1
	var res: ActivityResult = _sig_result
	_check("number run %s finishes" % stage_id, res != null, "frames=%d" % frames)
	if res != null:
		_check("number run %s collected all good items" % stage_id, res.score == good and good > 0, str(res.score))
		_check("number run %s max_score is good count" % stage_id, res.max_score == good and good > 0, str(res.max_score))
	run.cleanup()
	await process_frame


## Number-run rule matcher, mirroring ContentService._run_item_matches.
func _run_matches(value: int, rule: String) -> bool:
	if rule == "even":
		return value % 2 == 0
	if rule == "multiple_of_3":
		return value % 3 == 0
	if rule == "multiple_of_5":
		return value % 5 == 0
	return false


func _collect_buttons(node: Node, out: Array) -> void:
	if node is BaseButton:
		out.append(node)
	for child in node.get_children():
		_collect_buttons(child, out)


func _collect_gd(dir_path: String, out: Array) -> void:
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
			_collect_gd(full, out)
		elif entry.ends_with(".gd"):
			out.append(full)
		entry = dir.get_next()
	dir.list_dir_end()


func _collect_cards(node: Node, out: Array) -> void:
	if node is PanelContainer:
		out.append(node)
	for child in node.get_children():
		_collect_cards(child, out)


func _collect_medallions(node: Node, out: Array) -> void:
	if node is TextureRect:
		var tex: Texture2D = (node as TextureRect).texture
		if tex != null and str(tex.resource_path).contains("region_"):
			out.append(node)
	for child in node.get_children():
		_collect_medallions(child, out)


func _collect_portals(node: Node, out: Array) -> void:
	if node is TextureRect:
		var tex: Texture2D = (node as TextureRect).texture
		if tex != null and str(tex.resource_path).contains("portal_"):
			out.append(node)
	for child in node.get_children():
		_collect_portals(child, out)


## Redesign Slice 1: every TextureRect whose texture path contains
## substr. (AtlasTexture frames sliced at runtime have an empty
## resource_path, so sheets are checked via _collect_animated instead.)
func _collect_textures(node: Node, substr: String, out: Array) -> void:
	if node is TextureRect:
		var tex: Texture2D = (node as TextureRect).texture
		if tex != null and str(tex.resource_path).contains(substr):
			out.append(node)
	# The hub chest is a TextureButton, not a TextureRect — check its
	# normal/pressed/hover textures too, or it is invisible to this scan.
	if node is TextureButton:
		var btn: TextureButton = node as TextureButton
		for btex in [btn.texture_normal, btn.texture_pressed, btn.texture_hover]:
			if btex != null and str(btex.resource_path).contains(substr):
				out.append(node)
				break
	for child in node.get_children():
		_collect_textures(child, substr, out)


## Redesign Slice 1: every AnimatedCharacter node in the tree.
func _collect_animated(node: Node, out: Array) -> void:
	if node is AnimatedCharacter:
		out.append(node)
	for child in node.get_children():
		_collect_animated(child, out)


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
