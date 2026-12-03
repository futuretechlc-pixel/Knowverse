class_name FillGapActivity
extends CardQuestionActivity
## Fill-the-gap type (pilot): a sentence with a ___ gap on the
## QuestionCard, and the missing word among the options. Section items:
##   {"id", "text_key", "options": [...], "correct_index": n,
##    "hint_key", "explanation_key", "skill"}
## The card shuffles the options; the correct word follows the shuffle.


func _load_items(section: Dictionary) -> Array:
	return section.get("items", [])
