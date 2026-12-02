extends Node
## Autoload AppState: tiny global flow state (not saved). Holds the pending
## stage id while SceneRouter changes scenes, and the return target.

var pending_stage_id: String = ""
var pending_kingdom_id: String = "math"
var selected_kingdom_id: String = "math"
var selected_region_id: String = "number_forest"
var return_scene: String = "res://scenes/hub/living_hub.tscn"
var last_result: Dictionary = {}
