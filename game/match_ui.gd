extends CanvasLayer

var timer := Label.new()
var title := Label.new()
var result := ColorRect.new()
var detail := Label.new()

func _ready():
	layer = 5
	var panel = StyleBoxFlat.new()
	panel.bg_color = Color("102435ed")
	panel.set_corner_radius_all(10)
	panel.content_margin_left = 16
	panel.content_margin_right = 16
	panel.content_margin_top = 9
	panel.content_margin_bottom = 9
	add_child(timer)
	timer.add_theme_stylebox_override("normal", panel)
	timer.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	timer.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	timer.position += Vector2(-14,14)
	timer.mouse_filter = Control.MOUSE_FILTER_IGNORE

	add_child(result)
	result.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	result.color = Color("081622ac")
	var column = VBoxContainer.new()
	result.add_child(column)
	column.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	column.grow_horizontal = Control.GROW_DIRECTION_BOTH
	column.grow_vertical = Control.GROW_DIRECTION_BOTH
	column.add_theme_constant_override("separation",12)
	var hint = Label.new()
	hint.text = "Press Enter to play again"
	hint.add_theme_stylebox_override("normal",panel)
	for label in [title,detail,hint]:
		column.add_child(label)
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size",54)
	detail.add_theme_font_size_override("font_size",19)
	result.hide()

func update_match(state: String, ticks: int):
	result.visible = state != "playing"
	timer.visible = not result.visible
	if not result.visible:
		timer.text = "Enemy attacks in %ds" % ceili(ticks / 20.0) if ticks else "Enemy attacking"
		timer.modulate = Color("ffd783" if ticks else "ff9584")
		return
	title.text = state.capitalize()
	title.modulate = {"victory": Color("ffe19a"), "defeat": Color("ff9688"), "draw": Color.WHITE}[state]
	detail.text = {
		"victory": "All enemy units have fallen.",
		"defeat": "No allied units remain on the field.",
		"draw": "Both armies fell at the same time."
	}[state]
