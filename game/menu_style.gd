extends RefCounted

# WBC2-like menu look: dark brown panels with gold borders (T119).
# T120 restyles the whole UI; keep this small.
const GOLD = Color("d9b25f")
const BROWN = Color("2b1b0f")

static func box(fill: Color, border: Color, width := 2) -> StyleBoxFlat:
	var style = StyleBoxFlat.new()
	style.bg_color = fill
	style.border_color = border
	style.set_border_width_all(width)
	style.set_corner_radius_all(3)
	style.content_margin_left = 18
	style.content_margin_right = 18
	style.content_margin_top = 8
	style.content_margin_bottom = 8
	return style

static func theme() -> Theme:
	var theme = Theme.new()
	var panel = box(Color(BROWN, 0.96), GOLD, 3)
	panel.set_content_margin_all(28)
	theme.set_stylebox("panel", "PanelContainer", panel)
	theme.set_stylebox("normal", "Button", box(Color("4a2f18"), Color("8a6a32")))
	theme.set_stylebox("hover", "Button", box(Color("5d3b1d"), GOLD))
	theme.set_stylebox("pressed", "Button", box(Color("2f1e10"), GOLD))
	theme.set_stylebox("focus", "Button", box(Color(0,0,0,0), GOLD))
	for state in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		theme.set_color(state, "Button", Color("f0d9a0"))
	theme.set_font_size("font_size", "Button", 22)
	theme.set_color("font_color", "Label", GOLD)
	theme.set_font_size("font_size", "Label", 22)
	return theme

# A centred gold-framed column of controls.
static func column(parent: Control) -> VBoxContainer:
	var frame = PanelContainer.new()
	parent.add_child(frame)
	frame.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	frame.grow_horizontal = Control.GROW_DIRECTION_BOTH
	frame.grow_vertical = Control.GROW_DIRECTION_BOTH
	var items = VBoxContainer.new()
	items.add_theme_constant_override("separation", 12)
	items.custom_minimum_size.x = 380
	frame.add_child(items)
	return items

static func add_button(parent: Node, name: String, text: String, action: Callable) -> Button:
	var button = Button.new()
	button.name = name
	button.text = text
	button.pressed.connect(action)
	parent.add_child(button)
	return button
