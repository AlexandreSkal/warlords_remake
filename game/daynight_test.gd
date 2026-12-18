extends SceneTree

# Day and night (T105): the HUD names the time of day and the light dims at night.
func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	# A sandbox without the red attack, so the match runs into the night.
	assert(scene.sim.reset(JSON.stringify({"version":1,"entities":[
		{"id":1,"type":"unit","name":"Knight","x":0,"z":0,"tick":1}]})) == "")
	scene.advance(50000)
	assert(not scene.sim.night() and scene.sim.daylight_change() == 9599)
	assert(scene.match_ui.daylight.visible and scene.match_ui.daylight.text == "Day · night in 8:00")
	var noon = scene.sun.light_energy
	# 8 minutes of day at 20 ticks a second, then night.
	scene.advance(479950000)
	assert(scene.sim.tick() == 9600 and scene.sim.night())
	assert(scene.match_ui.daylight.text == "Night · day in 4:00")
	assert(scene.sun.light_energy < noon)
	if "--capture" in OS.get_cmdline_user_args():
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/warlords-night.png")
	# A reset starts by day again.
	scene.reset()
	scene.advance(50000)
	assert(not scene.sim.night() and scene.sun.light_energy == noon)
	assert(scene.match_ui.daylight.text.begins_with("Day"))
	quit()
