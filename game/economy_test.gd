extends SceneTree

func _initialize():
	var sim = ClassDB.instantiate("WarlordsSimulation")
	assert(sim.has_method("economy"))
	assert(sim.reset(FileAccess.get_file_as_string("res://bin/scene.json")) == "")
	sim.step()
	assert(sim.economy().gold == 80 and sim.deposits().size() == 8)
	assert(not sim.gather(2,0) and not sim.gather(5,0))
	assert(not sim.build(2,"barracks",-200,0))
	assert(sim.gather(1,0))
	for i in 50:
		sim.step()
	assert(sim.economy().gold == 90)
	assert(sim.can_build(1,"barracks",-200,0))
	assert(sim.build(1,"barracks",-200,0))
	assert(sim.sites()[6] == [80,0,0])
	for i in 115:
		sim.step()
	assert(sim.train(6))
	assert(sim.sites()[6] == [0,1,60])
	for i in 60:
		sim.step()
	assert(sim.snapshot().back()[0] == 7)
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	scene.reset()
	scene.advance(50000)
	var camera = root.get_camera_3d()
	click(MOUSE_BUTTON_LEFT, camera.unproject_position(Vector3(-3,1,1)))
	click(MOUSE_BUTTON_RIGHT, camera.unproject_position(Vector3(-5,0.4,0)))
	scene.advance(2500000)
	assert(scene.sim.economy().gold == 90)
	assert(scene.has_node("Economy"))
	key(KEY_B)
	click(MOUSE_BUTTON_LEFT, camera.unproject_position(Vector3(2,0,-2)))
	assert(scene.sim.sites().is_empty())
	click(MOUSE_BUTTON_LEFT, camera.unproject_position(Vector3(-2,0,0)))
	scene.advance(50000)
	assert(scene.sim.sites().size() == 1 and scene.actors.has_node("6"))
	assert(scene.sim.economy().stone == 0)
	scene.advance(5750000)
	assert(scene.sim.sites()[6][0] == 0)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-2,1,0)))
	key(KEY_T)
	assert(scene.sim.sites()[6][1] == 1)
	key(KEY_P)
	assert(scene.sim.sites()[6][1] == 2)
	scene.advance(3000000)
	assert(scene.actors.has_node("7"))
	var recruit = scene.actors.get_node("7")
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(recruit.position + Vector3.UP))
	assert(scene.selected == [recruit])
	key(KEY_B)
	assert(scene.economy.placing.is_empty())
	scene.advance(3000000)
	var workers = scene.sim.snapshot().filter(func(row): return row[4] == 1 and row[7] == "Peasant")
	assert(workers.size() == 2 and scene.actors.has_node(str(workers[1][0])))
	scene.reset()
	scene.advance(50000)
	assert(scene.sim.sites().is_empty() and scene.sim.economy().gold == 80)
	assert(not scene.actors.has_node("7"))
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-3,1,1)))
	click(MOUSE_BUTTON_RIGHT,camera.unproject_position(Vector3(-5,0.4,0)))
	scene.advance(2500000)
	key(KEY_H)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-2,0,0)))
	scene.advance(5750000)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-2,1,0)))
	key(KEY_T)
	scene.advance(3000000)
	assert(scene.sim.economy().crystal == 10)
	assert(scene.actors.get_node("7").has_node("Crest"))
	quit()

func click(button, point):
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.button_index = button
		event.position = point
		event.pressed = down
		root.push_input(event,true)

func key(code):
	var event = InputEventKey.new()
	event.keycode = code
	event.pressed = true
	root.push_input(event,true)
