extends SceneTree

func mouse(point,button,down):
	var event = InputEventMouseButton.new()
	event.position = point
	event.button_index = button
	event.pressed = down
	root.push_input(event,true)

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	scene.reset()
	var data = {"version":1,"entities":[]}
	for i in 100:
		data.entities.append({"id":i+1,"type":"unit","tick":1,"x":-28+2*floori(i/10.0),"z":-9+2*(i%10)})
	assert(scene.sim.reset(JSON.stringify(data))=="")
	scene.economy.restart()
	scene.advance(50000)
	scene.camera.size = 28
	scene.camera.position = scene.home + Vector3(-18,0,1)
	mouse(Vector2(4,58),MOUSE_BUTTON_LEFT,true)
	mouse(Vector2(955,414),MOUSE_BUTTON_LEFT,false)
	assert(scene.selected.size()==100)
	scene.camera.position = scene.home + Vector3(20,0,1)
	var point = scene.camera.unproject_position(Vector3(19,0,0))
	mouse(point,MOUSE_BUTTON_RIGHT,true)
	mouse(point,MOUSE_BUTTON_RIGHT,false)
	for i in 32:
		scene.advance(500000)
	for unit in scene.selected:
		assert(unit.position.x>7 and unit.position.x<31)
		assert(not unit.get_node("Health").visible)
	if "--capture" in OS.get_cmdline_user_args():
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/crowd69.png")
	quit()
