extends SceneTree

# Stances on the two gems (V red Aggressive, D blue Defensive) and the
# formation on F, each by key and by click (T120).
const UI = preload("res://ui_helpers.gd")
const Style = preload("res://classic_style.gd")

var scene
func mouse(point,down,button=MOUSE_BUTTON_LEFT):
	var event = InputEventMouseButton.new()
	event.position = point
	event.button_index = button
	event.pressed = down
	root.push_input(event,true)

func command(code,by_mouse):
	await process_frame
	await process_frame
	var control = UI.control_for(scene.economy,code)
	assert(control and control.is_visible_in_tree())
	for down in [true,false]:
		if by_mouse:
			mouse(UI.centre(control),down)
		else:
			var event = InputEventKey.new()
			event.keycode = code
			event.pressed = down
			root.push_input(event,true)
		scene.advance(100000)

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
		await command(KEY_V,by_mouse)
		assert(scene.sim.aggressive(2) and scene.economy.aggressive_gem.button_pressed)
		await command(KEY_D,by_mouse)
		assert(not scene.sim.aggressive(2) and scene.economy.defensive_gem.button_pressed)
		await command(KEY_F,by_mouse)
		assert(scene.economy.column)
		# The start mines stay clear of the bottom left block.
		for index in [2,3]:
			var point = scene.camera.unproject_position(scene.economy.deposits[index].position)
			assert(point.y + 12 < Style.screen_rect(scene.economy.region("block")).position.y)
		var goal = scene.camera.unproject_position(Vector3(6,0,0))
		mouse(goal,true,MOUSE_BUTTON_RIGHT)
		mouse(goal,false,MOUSE_BUTTON_RIGHT)
		scene.advance(5000000)
		var delta = scene.selected[0].position - scene.selected[1].position
		assert(is_equal_approx(absf(delta.x),1.5) and is_zero_approx(delta.z))
		await command(KEY_F,by_mouse)
		assert(not scene.economy.column)
		if by_mouse and "--capture" in OS.get_cmdline_user_args():
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("/tmp/panel68.png")
	quit()
