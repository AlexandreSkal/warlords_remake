extends SceneTree

# T119: the start screen opens the match, keeps the settings in a file and
# applies them at the next start. Uses its own settings file.
const Settings = preload("res://settings.gd")
const UI = preload("res://ui_helpers.gd")
const PATH = "user://settings_test.cfg"

# The headless root window always reports itself minimized, so the settings
# are applied to an embedded window, which keeps its mode and size.
var window := Window.new()

# A new start of the game: the start screen as the main scene.
func open():
	change_scene_to_file("res://start_screen.tscn")
	await process_frame
	await process_frame
	return current_scene

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	Settings.path = PATH
	Settings.defaults()
	assert(ProjectSettings.get_setting("application/run/main_scene") == "res://start_screen.tscn")
	root.gui_embed_subwindows = true
	window.size = Vector2i(960,540)
	window.visible = false # Kept out of the way of the clicks
	root.add_child(window)
	Settings.target = window
	var start = await open()
	assert(start.name == "StartScreen")
	# Defaults with no file: radius always shown, a 1280x720 window.
	assert(Settings.radius_always and not Settings.fullscreen and Settings.resolution == Vector2i(1280,720))
	assert(window.mode == Window.MODE_WINDOWED, str(window.mode))
	await UI.click(root, UI.button(start, "Settings"))
	var radius = UI.button(start, "Radius")
	var display = UI.button(start, "Display")
	var resolution = UI.button(start, "Resolution")
	assert(radius.text == "Conversion radius: Always shown")
	assert(display.text == "Display: Window")
	assert(resolution.text == "Resolution: 1280x720")
	assert(not UI.button(start, "Play").is_visible_in_tree())
	await UI.click(root, radius)
	await UI.click(root, display)
	await UI.click(root, resolution)
	assert(radius.text == "Conversion radius: While Alt is held")
	assert(display.text == "Display: Fullscreen")
	assert(resolution.text == "Resolution: 1600x900")
	assert(FileAccess.file_exists(PATH))
	# Esc leaves the settings; the Back button does too.
	UI.key(root, KEY_ESCAPE)
	assert(UI.button(start, "Play").is_visible_in_tree() and not radius.is_visible_in_tree())
	await UI.click(root, UI.button(start, "Settings"))
	await UI.click(root, UI.button(start, "Back"))
	assert(UI.button(start, "Play").is_visible_in_tree())
	# A new run starts from the defaults and reads the file.
	Settings.defaults()
	window.mode = Window.MODE_WINDOWED
	start = await open()
	assert(not Settings.radius_always and Settings.fullscreen and Settings.resolution == Vector2i(1600,900))
	assert(window.mode == Window.MODE_FULLSCREEN)
	await UI.click(root, UI.button(start, "Settings"))
	await UI.click(root, UI.button(start, "Display"))
	assert(window.mode == Window.MODE_WINDOWED and window.size == Vector2i(1600,900))
	await UI.click(root, UI.button(start, "Resolution"))
	assert(window.size == Vector2i(1920,1080))
	await UI.click(root, UI.button(start, "Resolution"))
	assert(window.size == Vector2i(1280,720) and Settings.resolution == Vector2i(1280,720))
	UI.key(root, KEY_ESCAPE)
	# Play starts the skirmish; the radius shows only while Alt is held.
	await UI.click(root, UI.button(start, "Play"))
	await process_frame
	await process_frame
	var scene = current_scene
	assert(scene.name == "Warlords" and scene.sim.tick() >= 0)
	scene.set_process(false)
	scene.advance(50000)
	scene._process(0)
	assert(scene.markers.rings().size() == 1 and not scene.markers.converters.visible)
	UI.hold(KEY_ALT, true)
	scene._process(0)
	assert(scene.markers.converters.visible)
	UI.hold(KEY_ALT, false)
	scene._process(0)
	assert(not scene.markers.converters.visible)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	# Quit closes the game.
	start = await open()
	await UI.click(root, UI.button(start, "Quit"))
	await process_frame
	await process_frame
	assert(false, "Quit did not close the game")
