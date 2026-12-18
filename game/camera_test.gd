extends SceneTree

const Scenes = preload("res://test_scenes.gd")

var scene

func wheel(button, times):
	for i in times:
		var event = InputEventMouseButton.new()
		event.button_index = button
		event.position = Vector2(480,200)
		event.pressed = true
		root.push_input(event,true)

func on_screen(point):
	return root.get_visible_rect().has_point(scene.camera.unproject_position(point)) and scene.camera.is_position_in_frustum(point)

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	scene.reset()
	assert(scene.sim.reset(Scenes.scene_with_palaces()) == "")
	scene.economy.restart()
	scene.advance(50000)
	# The opening view covers the base and 15 units of ground around it.
	for side in [Vector3(15,0,0),Vector3(-15,0,0),Vector3(0,0,15),Vector3(0,0,-15)]:
		assert(on_screen(side))
	var bar = scene.actors.get_node("2/Health")
	scene.position_bars()
	var near = bar.size.x
	var labels = [scene.actors.get_node("6/Badge")]
	var text = labels.map(func(label): return label.pixel_size)
	# Zoomed out, the whole map is in view and nothing is cut by the camera.
	wheel(MOUSE_BUTTON_WHEEL_DOWN,40)
	scene.look_at_ground(Vector3.ZERO)
	for x in [-36,36]:
		for z in [-36,36]:
			assert(on_screen(Vector3(x,0,z)))
	for corner in [Vector2.ZERO,Vector2(960,0),Vector2(0,540),Vector2(960,540)]:
		assert(scene.economy.ground(corner) != null)
	# Bars of neighbours in a formation, 2.4 units apart, do not overlap.
	scene.position_bars()
	var gap = scene.camera.unproject_position(Vector3(2.4,0,0)).distance_to(scene.camera.unproject_position(Vector3.ZERO))
	assert(bar.size.x < near and bar.size.x <= gap)
	for i in labels.size():
		assert(labels[i].pixel_size < text[i] * 0.7)
	var far = scene.camera.size
	wheel(MOUSE_BUTTON_WHEEL_UP,60)
	assert(scene.camera.size <= 12 and scene.camera.size < far)
	assert(is_equal_approx(scene.camera.size,scene.ZOOM_NEAR))
	scene.reset()
	assert(scene.camera.size == scene.ZOOM_START)
	quit()
