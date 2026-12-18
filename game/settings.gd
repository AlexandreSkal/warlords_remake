extends RefCounted

# Player settings (T119), kept in a ConfigFile and applied at start.
# The start screen loads them; a match on its own uses the defaults.
const RESOLUTIONS: Array[Vector2i] = [Vector2i(1280,720), Vector2i(1600,900), Vector2i(1920,1080)]

static var path := "user://settings.cfg" # Tests point this to their own file
static var radius_always := true # Conversion radius always shown, or only while Alt is held
static var fullscreen := false
static var resolution := RESOLUTIONS[0] # Window size; fullscreen uses the desktop's
# Tests set a window to apply to: the headless root always reports minimized.
static var target: Window = null

static func defaults():
	radius_always = true
	fullscreen = false
	resolution = RESOLUTIONS[0]

static func load_file():
	defaults()
	var file = ConfigFile.new()
	if file.load(path) != OK:
		return
	radius_always = bool(file.get_value("display", "radius_always", radius_always))
	fullscreen = bool(file.get_value("display", "fullscreen", fullscreen))
	var size = file.get_value("display", "resolution", resolution)
	if size in RESOLUTIONS:
		resolution = size

static func save():
	var file = ConfigFile.new()
	file.set_value("display", "radius_always", radius_always)
	file.set_value("display", "fullscreen", fullscreen)
	file.set_value("display", "resolution", resolution)
	if file.save(path) != OK:
		push_warning("Could not save " + path)

static func apply(window: Window):
	if target:
		window = target
	if fullscreen:
		window.mode = Window.MODE_FULLSCREEN
		return
	window.mode = Window.MODE_WINDOWED
	window.size = resolution
	if DisplayServer.get_name() != "headless":
		var screen = DisplayServer.screen_get_usable_rect(window.current_screen)
		window.position = screen.position + (screen.size - resolution) / 2

static func next_resolution():
	resolution = RESOLUTIONS[(RESOLUTIONS.find(resolution) + 1) % RESOLUTIONS.size()]
