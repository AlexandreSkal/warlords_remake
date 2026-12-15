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
	assert(scene.sim.countdown() == 600)
	scene.advance(29950000)
	assert(scene.sim.outcome() == "playing")
	assert(scene.actors.get_node("4").position == Vector3(3,0,1))
	scene.advance(50000)
	assert(scene.actors.get_node("4").position != Vector3(3,0,1))
	scene.advance(20000000)
	assert(scene.sim.outcome() == "defeat")
	quit()
