class_name ActivityResult
extends RefCounted
## Shared activity result object (doc §12.5). Every mini-game template
## produces one of these via finish_game(); ProgressService validates it
## before awarding stars/coins.

var activity_id: String = ""
var stage_id: String = ""
var started_at: int = 0
var completed_at: int = 0
var score: int = 0
var max_score: int = 0
var skill_events: Array = [] # [{"skill_id": str, "correct": bool}]
var hints_used: int = 0
var attempts: int = 0
var mistakes: int = 0
var completion_state: String = "completed" # "completed" | "abandoned"
var content_version: int = 1


func accuracy() -> float:
	if max_score <= 0:
		return 0.0
	return float(score) / float(max_score)


func to_dict() -> Dictionary:
	return {
		"activity_id": activity_id,
		"stage_id": stage_id,
		"started_at": started_at,
		"completed_at": completed_at,
		"score": score,
		"max_score": max_score,
		"accuracy": accuracy(),
		"skill_events": skill_events,
		"hints_used": hints_used,
		"attempts": attempts,
		"mistakes": mistakes,
		"completion_state": completion_state,
		"content_version": content_version,
	}
