extends Control

# The first screen (T119): Play starts the skirmish, Settings, Quit.
const Settings = preload("res://settings.gd")
const Style = preload("res://menu_style.gd")

var buttons: VBoxContainer
var settings = preload("res://settings_panel.gd").new()

func _ready():
	Settings.load_file()
	Settings.apply(get_window())
	theme = Style.theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var background = ColorRect.new()
	background.color = Color("140c06")
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(background)
	buttons = Style.column(self)
	var title = Label.new()
	title.text = "Warlords"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 54)
	buttons.add_child(title)
	Style.add_button(buttons, "Play", "Play", func(): get_tree().change_scene_to_file("res://main.tscn"))
	Style.add_button(buttons, "Settings", "Settings", func():
		buttons.get_parent().hide()
		settings.open())
	Style.add_button(buttons, "Quit", "Quit", func(): get_tree().quit())
	add_child(settings)
	settings.hide()
	settings.closed.connect(func():
		buttons.get_parent().show()
		buttons.get_node("Play").grab_focus())
	buttons.get_node("Play").grab_focus()
