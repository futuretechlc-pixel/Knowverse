class_name TimedRoundActivity
extends CardQuestionActivity
## Timed round type (pilot): quiz questions on the QuestionCard with a
## per-question countdown. Seconds per question come from the section
## ("seconds_per_question") or the stage mechanic
## ("timed_seconds_per_question"), both driven by the stage difficulty.
## A time-out counts as missed (score 0 for that question, one mistake)
## and moves on — it never blocks progress. Section items are quiz
## questions: {"id", "text_key", "options", "correct_index", "hint_key",
## "explanation_key", "skill"}.


func _load_items(section: Dictionary) -> Array:
	return section.get("questions", [])


func _build_ui() -> void:
	_timed = true
	var section: Dictionary = _section()
	var seconds: float = float(section.get("seconds_per_question", 0.0))
	if seconds <= 0.0:
		seconds = float((stage.get("mechanic", {}) as Dictionary).get("timed_seconds_per_question", 12.0))
	_seconds_per_question = seconds
	super._build_ui()
