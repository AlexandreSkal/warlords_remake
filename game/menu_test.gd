extends SceneTree

# T119: Esc in a match opens the menu (Continue, Restart match, Settings,
# Back to start screen) once placement is cancelled. Space no longer restarts.
const Settings = preload("res://settings.gd")
const UI = preload("res://ui_helpers.gd")
const PATH = "user://settings_menu_test.cfg"

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	Settings.path = PATH
	Settings.defaults()
	change_scene_to_file("res://main.tscn")
	await process_frame
	await process_frame
	var scene = current_scene
	scene.set_process(false)
	scene.advance(50000)
	var menu = scene.menu
	assert(not menu.visible)
	# Placement first: Esc cancels it, the next Esc opens the menu.
	scene.select([scene.actors.get_node("1")])
	# A card dialog first (T120): Esc closes it, not the menu.
	UI.key(root, KEY_B)
	assert(scene.economy.dialog.visible)
	UI.key(root, KEY_ESCAPE)
	assert(not scene.economy.dialog.visible and not menu.visible)
	# Its close button too.
	UI.key(root, KEY_B)
	await UI.click(root, scene.economy.dialog.close_button)
	assert(not scene.economy.dialog.visible and not menu.visible)
	UI.key(root, KEY_B)
	UI.key(root, KEY_P)
	assert(scene.economy.placing == "palace")
	UI.key(root, KEY_ESCAPE)
	assert(scene.economy.placing == "" and not menu.visible)
	UI.key(root, KEY_ESCAPE)
	assert(menu.visible)
	# The match waits while the menu is open.
	var tick = scene.sim.tick()
	scene._process(1.0)
	assert(scene.sim.tick() == tick)
	UI.key(root, KEY_ESCAPE)
	assert(not menu.visible)
	UI.key(root, KEY_ESCAPE)
	await UI.click(root, UI.button(menu, "Continue"))
	assert(not menu.visible)
	scene._process(1.0)
	assert(scene.sim.tick() > tick)
	# Space no longer restarts the match.
	scene.advance(2000000)
	tick = scene.sim.tick()
	UI.key(root, KEY_SPACE)
	assert(scene.sim.tick() == tick)
	# Restart match.
	scene.sim.move_to(2, 400, 400)
	scene.advance(2000000)
	UI.key(root, KEY_ESCAPE)
	await UI.click(root, UI.button(menu, "Restart"))
	assert(not menu.visible and scene.sim.tick() < tick)
	scene.advance(50000)
	assert(scene.actors.get_node("2").position == Vector3(0,0,3))
	# Settings from the match, saved to the file; Esc goes back to the menu.
	UI.key(root, KEY_ESCAPE)
	await UI.click(root, UI.button(menu, "Settings"))
	await UI.click(root, UI.button(menu, "Radius"))
	assert(not Settings.radius_always and FileAccess.file_exists(PATH))
	UI.key(root, KEY_ESCAPE)
	assert(menu.visible and UI.button(menu, "Continue").is_visible_in_tree())
	await UI.click(root, UI.button(menu, "Settings"))
	await UI.click(root, UI.button(menu, "Back"))
	assert(UI.button(menu, "Continue").is_visible_in_tree())
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	# Back to the start screen.
	await UI.click(root, UI.button(menu, "Leave"))
	await process_frame
	await process_frame
	assert(current_scene.name == "StartScreen")
	quit()
