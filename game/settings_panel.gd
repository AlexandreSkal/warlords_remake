extends Control

# The settings page (T119), shared by the start screen and the in-match menu.
# Each change is applied and saved at once. Esc or Back closes it.
const Settings = preload("res://settings.gd")
const Style = preload("res://menu_style.gd")

signal closed

var radius: Button
var display: Button
var resolution: Button

func _ready():
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var items = Style.column(self)
	var title = Label.new()
	title.text = "Settings"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	items.add_child(title)
	radius = Style.add_button(items, "Radius", "", func():
		Settings.radius_always = not Settings.radius_always
		changed())
	display = Style.add_button(items, "Display", "", func():
		Settings.fullscreen = not Settings.fullscreen
		changed())
	resolution = Style.add_button(items, "Resolution", "", func():
		Settings.next_resolution()
		changed())
	Style.add_button(items, "Back", "Back", close)
	label()

func open():
	label()
	show()
	radius.grab_focus()

func close():
	hide()
	closed.emit()

func changed():
	Settings.save()
	Settings.apply(get_window())
	label()

func label():
	radius.text = "Conversion radius: " + ("Always shown" if Settings.radius_always else "While Alt is held")
	display.text = "Display: " + ("Fullscreen" if Settings.fullscreen else "Window")
	resolution.text = "Resolution: %dx%d" % [Settings.resolution.x, Settings.resolution.y]

func _unhandled_input(event):
	if visible and event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
		get_viewport().set_input_as_handled()
		close()
