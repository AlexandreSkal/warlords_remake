extends SceneTree

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	scene.reset()
	assert(scene.sim.has_method("outcome"))
	assert(scene.sim.countdown() == 1200)
	scene.advance(59950000)
	assert(scene.sim.sites().size() >= 1)
	assert(not scene.sim.train(6))
	assert(scene.actors.get_node("7").get_meta("team") == 2)
	assert(scene.sim.outcome() == "playing")
	assert(scene.actors.get_node("4").position == Vector3(16,0,1))
	scene.advance(50000)
	assert(scene.actors.get_node("4").position != Vector3(16,0,1))
	scene.advance(20000000)
	assert(scene.sim.outcome() == "defeat")
	assert(scene.has_node("Match"))
	assert(scene.match_ui.result.visible and scene.match_ui.title.text == "Defeat")
	var last = scene.sim.tick()
	scene.advance(3000000)
	assert(scene.sim.tick() == last)
	if "--capture" in OS.get_cmdline_user_args():
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/match61.png")
	var event = InputEventKey.new()
	event.keycode = KEY_ENTER
	event.pressed = true
	root.push_input(event,true)
	scene.advance(50000)
	assert(scene.sim.outcome() == "playing" and not scene.match_ui.result.visible)
	assert(scene.match_ui.timer.text.contains("60"))
	assert(scene.sim.attack(1,4) and scene.sim.attack(2,4))
	scene.advance(10000000)
	assert(scene.sim.outcome() == "playing" and scene.actors.has_node("5"))
	assert(scene.sim.attack(2,5) and scene.sim.attack(1,5))
	scene.advance(10000000)
	assert(scene.match_ui.result.visible and scene.match_ui.title.text == "Victory")
	quit()
