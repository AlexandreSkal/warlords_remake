extends RefCounted

# Looks of the Classic UI (T120), built on the art drawn by art/make_ui_art.py.
const ART = "res://art/ui/"
const GOLD = Color("f2c86e")
const PALE = Color("f3e4bd")
const DIM = Color("b39c76")
const RED = Color("ff8c78")
const INK = Color("1c0d04")

static var cache = {}

static func texture(name: String) -> Texture2D:
	if not cache.has(name):
		cache[name] = load(ART + name + ".png")
	return cache[name]

# A 9-patch box from one of the art pieces.
static func patch(name: String, margin: float, content: float = -1.0) -> StyleBoxTexture:
	var box = StyleBoxTexture.new()
	box.texture = texture(name)
	box.set_texture_margin_all(margin)
	box.set_content_margin_all(margin if content < 0 else content)
	return box

static func label(text: String, size: int, colour := PALE) -> Label:
	var item = Label.new()
	item.text = text
	item.add_theme_font_size_override("font_size", size)
	item.add_theme_color_override("font_color", colour)
	item.add_theme_color_override("font_outline_color", INK)
	item.add_theme_constant_override("outline_size", maxi(2, size / 7))
	item.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return item

# A framed box that stops clicks, so they do not reach the map behind it.
static func framed(name: String, art := "frame", margin := 32.0, content := 18.0) -> PanelContainer:
	var box = PanelContainer.new()
	box.name = name
	box.add_theme_stylebox_override("panel", patch(art, margin, content))
	box.mouse_filter = Control.MOUSE_FILTER_STOP
	return box

# A small gold-rimmed button for the top bar and the control groups.
static func plain_button(text: String, size := 20) -> Button:
	var button = Button.new()
	button.text = text
	button.focus_mode = Control.FOCUS_NONE
	button.add_theme_font_size_override("font_size", size)
	for state in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		var box = patch("counter", 12, 8)
		box.modulate_color = {"hover": Color(1.3, 1.2, 1.0), "pressed": Color(1.5, 1.3, 0.8),
			"hover_pressed": Color(1.6, 1.4, 0.9), "disabled": Color(0.6, 0.6, 0.6)}.get(state, Color.WHITE)
		button.add_theme_stylebox_override(state, box)
	for state in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		button.add_theme_color_override(state, PALE)
	button.add_theme_color_override("font_disabled_color", DIM)
	return button

# A round command button: icon in the middle, its key letter at the bottom right.
static func round_button(name: String, icon: String, key_text: String, size := 78.0) -> Button:
	var button = Button.new()
	button.name = name
	button.focus_mode = Control.FOCUS_NONE
	button.custom_minimum_size = Vector2(size, size)
	button.icon = texture("icon_" + icon)
	button.expand_icon = true
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	button.vertical_icon_alignment = VERTICAL_ALIGNMENT_CENTER
	for state in ["normal", "hover", "pressed", "hover_pressed", "disabled", "focus"]:
		var art = {"hover": "button_hover", "pressed": "button_pressed", "hover_pressed": "button_pressed",
			"disabled": "button_disabled"}.get(state, "button")
		var box = StyleBoxTexture.new()
		box.texture = texture(art)
		box.set_content_margin_all(size * 0.24)
		if state == "focus":
			box = StyleBoxEmpty.new()
		button.add_theme_stylebox_override(state, box)
	button.add_theme_color_override("icon_disabled_color", Color(1, 1, 1, 0.45))
	var letter = label(key_text, 17, GOLD)
	letter.name = "Key"
	letter.add_theme_constant_override("outline_size", 5)
	button.add_child(letter)
	letter.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	letter.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	letter.grow_vertical = Control.GROW_DIRECTION_BEGIN
	letter.offset_right = -6
	letter.offset_bottom = 2
	return button

# A health or progress bar in the Classic colours.
static func bar(fill := Color("4fd98f"), height := 10.0) -> ProgressBar:
	var meter = ProgressBar.new()
	meter.show_percentage = false
	meter.custom_minimum_size.y = height
	meter.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for part in ["background", "fill"]:
		var box = StyleBoxFlat.new()
		box.bg_color = Color("120804") if part == "background" else fill
		box.border_color = Color("6e4a1c")
		box.set_border_width_all(1 if part == "background" else 0)
		box.set_corner_radius_all(3)
		meter.add_theme_stylebox_override(part, box)
	return meter

# A placeholder picture: a dark plate with the name's initials in the team colour.
static func picture(name: String, size: Vector2, team := 1) -> PanelContainer:
	var plate = PanelContainer.new()
	plate.custom_minimum_size = size
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.add_theme_stylebox_override("panel", patch("panel", 10, 4))
	var initials = label(initials_of(name), int(size.y * 0.38), Color("8fc4ff") if team == 1 else RED if team == 2 else DIM)
	initials.name = "Initials"
	initials.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	initials.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	plate.add_child(initials)
	return plate

static func initials_of(name: String) -> String:
	var words = name.split(" ", false)
	if words.size() == 1:
		return name.left(2).capitalize()
	var letters = ""
	for word in words:
		letters += word.left(1).to_upper()
	return letters.left(3)

# Viewport rectangle of a control, with the scale of its canvas layer.
static func screen_rect(control: Control) -> Rect2:
	return control.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, control.size)
