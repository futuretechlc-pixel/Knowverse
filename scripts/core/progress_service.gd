extends Node
## Autoload ProgressService (KNV-06, doc §6/§12.3): stars, coins, unlocks.
## Stars: 3 = no mistakes and no hints; 2 = accuracy >= 0.7; 1 = completed.
## Coins: 10 per star + 5 completion bonus. Stage N+1 unlocks only when N
## is completed. Best result is kept (stars never go down).

const COINS_PER_STAR: int = 10
const COINS_COMPLETION: int = 5


func _save() -> Node:
	return get_node_or_null("/root/SaveService")


func _content() -> Node:
	return get_node_or_null("/root/ContentService")


func stars_for(accuracy: float, hints_used: int, mistakes: int) -> int:
	if accuracy >= 1.0 and hints_used == 0 and mistakes == 0:
		return 3
	if accuracy >= 0.7:
		return 2
	return 1


func is_stage_unlocked(stage_id: String) -> bool:
	var save_node: Node = _save()
	var content: Node = _content()
	if save_node == null or content == null:
		return stage_id.ends_with("_stage01")
	var st: Dictionary = content.get_stage(stage_id)
	if st.is_empty():
		return false
	var seq: int = int(st.get("sequence_number", 1))
	if seq <= 1:
		# Stage 1 of a region opens only when its region is unlocked.
		return is_region_unlocked(str(st.get("region_id", "")))
	var stages: Array = content.get_region_stages(str(st.get("region_id", "")))
	for prev in stages:
		if int(prev.get("sequence_number", 0)) == seq - 1:
			return str(prev.get("stage_id", "")) in save_node.completed_stages
	return false


## Region N+1 unlocks only when every stage of region N of the SAME
## kingdom is completed. Region 1 of any kingdom is always unlocked.
## Same chain rule as stages (KNV-06).
func is_region_unlocked(region_id: String) -> bool:
	var save_node: Node = _save()
	var content: Node = _content()
	if save_node == null or content == null:
		return region_id == "number_forest" or region_id == "discovery_lab"
	var order: Array = content.region_order
	var kid: String = content.get_region_kingdom(region_id)
	if kid != "" and content.region_orders.has(kid):
		order = content.region_orders[kid]
	var idx: int = order.find(region_id)
	if idx <= 0:
		return idx == 0
	var prev_id: String = str(order[idx - 1])
	for st in content.get_region_stages(prev_id):
		if not (str(st.get("stage_id", "")) in save_node.completed_stages):
			return false
	return true


func region_stars(region_id: String) -> int:
	var content: Node = _content()
	if content == null:
		return 0
	var total: int = 0
	for st in content.get_region_stages(region_id):
		total += get_stars(str(st.get("stage_id", "")))
	return total


func is_region_complete(region_id: String) -> bool:
	var save_node: Node = _save()
	var content: Node = _content()
	if save_node == null or content == null:
		return false
	for st in content.get_region_stages(region_id):
		if not (str(st.get("stage_id", "")) in save_node.completed_stages):
			return false
	return true


func get_stars(stage_id: String) -> int:
	var save_node: Node = _save()
	if save_node == null:
		return 0
	return int(save_node.stars.get(stage_id, 0))


func total_stars() -> int:
	var save_node: Node = _save()
	if save_node == null:
		return 0
	var total: int = 0
	for k in save_node.stars.keys():
		total += int(save_node.stars[k])
	return total


func record_skill_event(skill_id: String, correct: bool) -> void:
	var save_node: Node = _save()
	if save_node == null:
		return
	var ev: Dictionary = save_node.skill_events.get(skill_id, {"correct": 0, "total": 0})
	ev["total"] = int(ev.get("total", 0)) + 1
	if correct:
		ev["correct"] = int(ev.get("correct", 0)) + 1
	save_node.skill_events[skill_id] = ev


## Awards a finished activity result. Returns {"stars": n, "coins": n, "new_best": bool}.
func award(result: Dictionary) -> Dictionary:
	var save_node: Node = _save()
	var content: Node = _content()
	if save_node == null:
		return {"stars": 0, "coins": 0, "new_best": false}
	var stage_id: String = str(result.get("stage_id", ""))
	var accuracy: float = float(result.get("accuracy", 0.0))
	var stars_earned: int = stars_for(accuracy, int(result.get("hints_used", 0)), int(result.get("mistakes", 0)))
	var prev_best: int = int(save_node.stars.get(stage_id, 0))
	var new_best: bool = stars_earned > prev_best
	if new_best:
		save_node.stars[stage_id] = stars_earned
	var coins_earned: int = COINS_COMPLETION + COINS_PER_STAR * stars_earned
	# Coins are paid in full only the first time a stage is completed;
	# replays pay only the improvement (avoids farming the same stage).
	if stage_id in save_node.completed_stages:
		coins_earned = COINS_PER_STAR * maxi(0, stars_earned - prev_best)
	save_node.coins += coins_earned
	if not (stage_id in save_node.completed_stages):
		save_node.completed_stages.append(stage_id)
	if content != null:
		var st: Dictionary = content.get_stage(stage_id)
		if not st.is_empty():
			var region_id: String = str(st.get("region_id", ""))
			var seq: int = int(st.get("sequence_number", 0))
			var prev_high: int = int(save_node.highest_stage.get(region_id, 0))
			if seq > prev_high:
				save_node.highest_stage[region_id] = seq
	for ev in result.get("skill_events", []):
		if ev is Dictionary:
			record_skill_event(str(ev.get("skill_id", "")), bool(ev.get("correct", false)))
	save_node.save()
	return {"stars": stars_earned, "coins": coins_earned, "new_best": new_best}
