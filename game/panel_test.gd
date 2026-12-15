extends SceneTree

var scene
func mouse(point,down,button=MOUSE_BUTTON_LEFT):
	var event = InputEventMouseButton.new()
	event.position = point
	event.button_index = button
	event.pressed = down
	root.push_input(event,true)

func command(label,code,by_mouse):
	await process_frame
	await process_frame
	var button = scene.economy.find_child(label,true,false)
	assert(button and button.is_visible_in_tree())
	for down in [true,false]:
		if by_mouse:
			mouse(button.get_global_rect().get_center(),down)
		else:
			var event = InputEventKey.new()
			event.keycode = code
			event.pressed = down
			root.push_input(event,true)
		scene.advance(100000)
	assert(button.button_pressed)

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	for by_mouse in [false,true]:
		scene.reset()
		scene.advance(50000)
		var a = scene.camera.unproject_position(Vector3(-3,1,1))
		var b = scene.camera.unproject_position(Vector3(0,1,3))
		mouse(a.min(b)-Vector2.ONE*5,true)
		mouse(a.max(b)+Vector2.ONE*5,false)
		assert(scene.selected.size()==2)
		await command("Aggressive",KEY_G,by_mouse)
		assert(scene.sim.aggressive(2))
		await command("Defensive",KEY_F,by_mouse)
		assert(not scene.sim.aggressive(2))
		await command("Column",KEY_C,by_mouse)
		for index in [2,3]:
			var point = scene.camera.unproject_position(scene.economy.deposits[index].position)
			assert(point.y + 12 < scene.economy.dock.get_parent().get_global_rect().position.y)
		var goal = scene.camera.unproject_position(Vector3(6,0,0))
		mouse(goal,true,MOUSE_BUTTON_RIGHT)
		mouse(goal,false,MOUSE_BUTTON_RIGHT)
		scene.advance(5000000)
		var delta = scene.selected[0].position - scene.selected[1].position
		assert(is_equal_approx(absf(delta.x),1.5) and is_zero_approx(delta.z))
		await command("Line",KEY_L,by_mouse)
		if by_mouse and "--capture" in OS.get_cmdline_user_args():
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("/tmp/panel68.png")
	quit()
