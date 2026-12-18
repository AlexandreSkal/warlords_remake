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
	assert(zoom >= 21)
	click(MOUSE_BUTTON_WHEEL_UP, a)
	assert(camera.size < zoom)
	Input.action_press("ui_right")
	scene._process(0.5)
	assert(camera.position.distance_to(start) > 1)
	scene._process(10)
	assert(is_equal_approx(camera.position.x - start.x,162)) # East edge of the 216-unit map
	Input.action_release("ui_right")
	scene.reset()
	assert(camera.position == start and camera.size == zoom)
	scene.advance(50000)
	camera.position = start + Vector3(108,0,0)
	var enemy = camera.unproject_position(Vector3(108,1,-3))
	click(MOUSE_BUTTON_LEFT, enemy)
	assert(scene.selected.is_empty())
	camera.position = start
	click(MOUSE_BUTTON_LEFT, b)
	camera.position = start + Vector3(108,0,0)
	# Red is hidden until the Hero comes close enough to see it. Red's Hero
	# may roam around its camp (T102), so follow it from the simulation.
	click(MOUSE_BUTTON_RIGHT, camera.unproject_position(Vector3(102,0,-2)))
	scene.advance(45000000) # Red starts 108 units away
	for i in 20:
		if scene.actors.has_node("4"):
			break
		var spot = scene.sim.snapshot().filter(func(row): return row[0] == 4)[0]
		camera.position = start + Vector3(spot[2],0,spot[3])
		click(MOUSE_BUTTON_RIGHT, camera.unproject_position(Vector3(spot[2],0,spot[3])))
		scene.advance(3000000)
	var red = scene.actors.get_node("4")
	camera.position = start + Vector3(red.position.x,0,red.position.z)
	# Aim at the head: the red Hero may stand by one of its mines.
	click(MOUSE_BUTTON_RIGHT, camera.unproject_position(red.position + Vector3.UP * 1.8))
	scene.advance(15000000) # It may walk off to convert a mine first
	assert(red.get_node("Health").value < 300)
	assert(scene.actors.get_node("2/Health").value < 300)
	scene.reset()
	scene.advance(50000)
	assert(scene.actors.get_node("2/Health").value == 300)
	mouse(MOUSE_BUTTON_LEFT, a.min(b) - Vector2.ONE * 3, true)
	mouse(MOUSE_BUTTON_LEFT, a.max(b) + Vector2.ONE * 3, false)
	camera.position = start + Vector3(108,0,0)
	click(MOUSE_BUTTON_RIGHT, camera.unproject_position(Vector3(107,0,-2)))
	scene.advance(55000000)
	# Red's Palace, founded by red itself (T102).
	var founded = scene.sim.snapshot().filter(func(row): return row[1] == "palace" and row[4] == 2)
	var palace = scene.actors.get_node(str(founded[0][0]))
	camera.position = start + Vector3(palace.position.x,0,palace.position.z)
	assert(palace.has_node("Health") and palace.get_node("Health").value == 500)
	click(MOUSE_BUTTON_RIGHT, camera.unproject_position(palace.position + Vector3.UP))
	# Red now defends a Palace it founded beside its mines: watch for the first hits.
	for i in 16:
		if palace.has_node("Damage"):
			break
		scene.advance(1000000)
	assert(palace.get_node("Health").value < 500 and palace.has_node("Damage"))
	assert(scene.selected.size() >= 1)
	quit()
