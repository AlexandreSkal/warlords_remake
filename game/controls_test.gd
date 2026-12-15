extends SceneTree

func mouse(button, point, down):
	var event = InputEventMouseButton.new()
	event.position = point
	event.button_index = button
	event.pressed = down
	root.push_input(event, true)

func click(button, point):
	mouse(button, point, true)
	mouse(button, point, false)

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	scene.reset()
	scene.advance(50000)
	var camera = root.get_camera_3d()
	var a = camera.unproject_position(Vector3(-3,1,1))
	var b = camera.unproject_position(Vector3(0,1,3))
	var goal = camera.unproject_position(Vector3(-1,0,-2))
	click(MOUSE_BUTTON_LEFT, a)
	click(MOUSE_BUTTON_RIGHT, goal)
	scene.advance(2000000)
	assert(scene.actors.get_node("1").position.distance_to(Vector3(-1,0,-2)) < 0.02)
	assert(scene.actors.get_node("2").position == Vector3(0,0,3))
	scene.reset()
	scene.advance(50000)
	mouse(MOUSE_BUTTON_LEFT, a.min(b) - Vector2.ONE * 3, true)
	mouse(MOUSE_BUTTON_LEFT, a.max(b) + Vector2.ONE * 3, false)
	click(MOUSE_BUTTON_RIGHT, goal)
	scene.advance(2000000)
	var first = scene.actors.get_node("1").position
	var second = scene.actors.get_node("2").position
	assert(first.distance_to(second) >= 1.2)
	assert(((first + second) / 2).distance_to(Vector3(-1,0,-2)) < 0.02)
	click(MOUSE_BUTTON_RIGHT, camera.unproject_position(Vector3(5,0,-2)))
	for tick in 160:
		scene.advance(50000)
		first = scene.actors.get_node("1").position
		second = scene.actors.get_node("2").position
		assert(first.distance_to(second) >= 1.099)
		for point in [first,second]:
			assert(point.distance_to(Vector3(2,0,-2)) >= 2.55)
	assert(((first + second) / 2).distance_to(Vector3(5,0,-2)) < 0.02)
	assert(is_equal_approx(absf(first.z - second.z), 1.5))
	click(MOUSE_BUTTON_RIGHT, camera.unproject_position(Vector3(19,0,0)))
	scene.advance(10000000)
	assert(scene.actors.get_node("1").position.distance_to(scene.actors.get_node("2").position) >= 1.2)
	scene.reset()
	scene.advance(50000)
	click(MOUSE_BUTTON_RIGHT, goal)
	scene.advance(1000000)
	assert(scene.actors.get_node("1").position == Vector3(-3,0,1))
	var start = camera.position
	var zoom = camera.size
	click(MOUSE_BUTTON_WHEEL_UP, a)
	assert(camera.size < zoom)
	Input.action_press("ui_right")
	scene._process(0.5)
	assert(camera.position.distance_to(start) > 1)
	scene._process(10)
	assert(camera.position.x - start.x == 24)
	Input.action_release("ui_right")
	scene.reset()
	assert(camera.position == start and camera.size == zoom)
	scene.advance(50000)
	camera.position = start + Vector3(16,0,0)
	var enemy = camera.unproject_position(Vector3(16,1,1))
	click(MOUSE_BUTTON_LEFT, enemy)
	assert(scene.selected.is_empty())
	camera.position = start
	click(MOUSE_BUTTON_LEFT, b)
	camera.position = start + Vector3(16,0,0)
	click(MOUSE_BUTTON_RIGHT, enemy)
	scene.advance(5100000)
	var red = scene.actors.get_node("4")
	assert(red.get_node("Health").value == 80)
	assert(scene.actors.get_node("2/Health").value == 75)
	scene.advance(4000000)
	assert(not scene.actors.has_node("2") and scene.selected.is_empty())
	scene.reset()
	scene.advance(50000)
	assert(scene.actors.get_node("2/Health").value == 100)
	mouse(MOUSE_BUTTON_LEFT, a.min(b) - Vector2.ONE * 3, true)
	mouse(MOUSE_BUTTON_LEFT, a.max(b) + Vector2.ONE * 3, false)
	camera.position = start + Vector3(16,0,0)
	click(MOUSE_BUTTON_RIGHT, enemy)
	scene.advance(7000000)
	assert(scene.actors.get_node("4/Health").value < 80)
	assert(scene.actors.get_node("4").has_node("Damage"))
	scene.advance(6000000)
	assert(not scene.actors.has_node("4") and scene.actors.has_node("1"))
	assert(scene.selected.size() == 2)
	quit()
