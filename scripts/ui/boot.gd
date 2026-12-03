extends Control
## Boot (KNV-02): splash, content validation warnings, then route:
## profile complete -> main menu, otherwise -> language select.

var _routed: bool = false


func _ready() -> void:
	UiKit.apply_locale(self)
	# Pilot light theme: flat calm base instead of the dark drawn menu
	# background. NOVA art stays on top of it.
	PilotTheme.flat_background(self)
	var margin: MarginContainer = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(margin)
	var root: VBoxContainer = UiKit.vbox(margin, 20)
	UiKit.spacer(root, 220)
	var nova: CharacterArt = CharacterArt.new()
	nova.custom_minimum_size = Vector2(220, 220)
	nova.setup("nova")
	nova.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	root.add_child(nova)
	UiKit.label(root, "KNOWVERSE", 64, PilotTheme.INK)
	UiKit.label(root, "Play. Explore. Learn. Become a Legend.", 26, PilotTheme.MUTED)
	UiKit.label(root, "العب. استكشف. تعلّم. كن أسطورة.", 26, PilotTheme.MUTED)
	var content: Node = get_node_or_null("/root/ContentService")
	if content != null:
		var errors: Array = content.validate_all()
		if not errors.is_empty():
			push_warning("Boot: content validation found %d issue(s)" % errors.size())
			for e in errors:
				push_warning("  content: %s" % str(e))
	_route.call_deferred()


func _route() -> void:
	if _routed:
		return
	_routed = true
	var save_node: Node = get_node_or_null("/root/SaveService")
	var router: Node = get_node_or_null("/root/SceneRouter")
	if router == null:
		return
	if save_node != null and save_node.profile_complete:
		router.goto_main_menu()
	else:
		router.goto("res://scenes/menus/language_select.tscn")
