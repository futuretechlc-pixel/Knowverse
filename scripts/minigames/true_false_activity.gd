class_name TrueFalseActivity
extends CardQuestionActivity
## True/false type (pilot): a statement on the QuestionCard with two
## options — True / False (UI.TRUE / UI.FALSE). Section items:
##   {"id", "text_key", "correct": bool, "hint_key", "explanation_key",
##    "skill"}
## The card shuffles the two options, so True is not always first.


func _load_items(section: Dictionary) -> Array:
	return section.get("items", [])


func _options_for(_item: Dictionary) -> Array:
	return [_t("UI.TRUE"), _t("UI.FALSE")]


func _correct_value(item: Dictionary) -> Variant:
	return _t("UI.TRUE") if bool(item.get("correct", false)) else _t("UI.FALSE")
