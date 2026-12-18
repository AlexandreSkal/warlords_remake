extends CanvasLayer

# The in-match menu (T119), opened with Esc: Continue, Restart match,
# Settings, Back to start screen. The match waits while it is open.
const Style = preload("res://menu_style.gd")

var battlefield
var screen := Control.new()
var buttons: VBoxContainer
var settings = preload("res://settings_panel.gd").new()

func _ready():
	layer = 20
	visible = false
	add_child(screen)
	screen.theme = Style.theme()
	screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var shade = ColorRect.new()
	shade.color = Color(0, 0, 0, 0.55)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	screen.add_child(shade)
	buttons = Style.column(screen)
	Style.add_button(buttons, "Continue", "Continue", close)
	Style.add_button(buttons, "Restart", "Restart match", func():
		close()
		battlefield.reset())
	Style.add_button(buttons, "Settings", "Settings", func():
		buttons.get_parent().hide()
		settings.open())
	Style.add_button(buttons, "Leave", "Back to start screen", func():
		get_tree().change_scene_to_file("res://start_screen.tscn"))
	screen.add_child(settings)
	settings.hide()
	settings.closed.connect(func():
		buttons.get_parent().show()
		buttons.get_node("Continue").grab_focus())

func open():
	settings.hide()
	buttons.get_parent().show()
	visible = true
	buttons.get_node("Continue").grab_focus()

func close():
	visible = false

func _unhandled_input(event):
	if visible and not settings.visible and event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
		get_viewport().set_input_as_handled()
		close()
